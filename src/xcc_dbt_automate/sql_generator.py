"""Generate SQL files for dbt models from source definitions."""
from pathlib import Path

from .config import Layers
from .parser import SourceYamlParser, Column
from .layers import STGHandler, SCD2Handler


class SqlGenerator:
    """Generates SQL files for dbt models based on source YAML."""

    def __init__(self, yaml_path: Path | str, output_dir: Path | str, layers: list[Layers] = None):
        """Initialize the SQL generator.
        
        Args:
            yaml_path: Path to source YAML file
            output_dir: Root directory for generated SQL files
            layers: List of Layers to generate (default: STAGING, SCD2)
        """
        self.yaml_path = Path(yaml_path)
        self.output_dir = Path(output_dir)
        self.layers = layers or [Layers.STAGING, Layers.SCD2]
        # Sort by precedence to ensure correct lineage
        self.layers.sort()
        self.sources = SourceYamlParser.parse(self.yaml_path)

    def _build_column_list(self, columns: list[Column]) -> str:
        if not columns:
            return "    *"
                
        col_names = [col.name for col in columns]
        col_str = ",\n    ".join(col_names)
        return f"    {col_str}"

    def _get_source_ref(self, source_name: str, table_name: str) -> str:
        return f"{{{{ source('{source_name}', '{table_name}') }}}}"

    def _get_ref(self, model_name: str) -> str:
        return f"{{{{ ref('{model_name}') }}}}"

    def generate(self) -> None:
        """Generate all SQL files based on source YAML."""
        for source in self.sources:
            for table in source.tables:
                has_pii = any(getattr(col, 'is_pii', False) for col in table.columns)
                has_scd2 = any(getattr(col, 'is_scd2_ts', False) for col in table.columns)
                scd2_ts_col = next((col.name for col in table.columns if getattr(col, 'is_scd2_ts', False)), None)
                parent_models = []
                for layer_idx, layer in enumerate(self.layers):

                    if layer_idx == 0: # first layer uses source directly
                        parent_models.append((f"{layer.layer_name}__{table.name}", has_pii)) # no pii model
                        if has_pii:
                            parent_models.append((f"{layer.layer_name}__{table.name}_pii", False)) # pii model, anonymisation = False 

                        source_ref = self._get_source_ref(source.name, table.name)
                        for model_name, anonymized in parent_models:
                            sql = STGHandler.generate_sql(table, source_ref, anonymized)
                            self._write_file(layer.layer_name, model_name, sql)

                    else: # downstream layers use other models 
                        prev_layer = self.layers[layer_idx - 1]
                        if has_scd2:
                            for model_name, _ in parent_models:
                                scd2_model_name = model_name.replace(f"{prev_layer.layer_name}__", f"{layer.layer_name}__")
                                sql = SCD2Handler.generate_sql(table, self._get_ref(model_name), scd2_ts_col)
                                self._write_file(layer.layer_name, scd2_model_name, sql)


    def _write_file(self, layer: str, model_name: str, sql: str) -> Path:
        """Write SQL file to disk.
        """
        layer_dir = self.output_dir / layer
        layer_dir.mkdir(parents=True, exist_ok=True)
        
        file_path = layer_dir / f"{model_name}.sql"
        file_path.write_text(sql)
        
        print(f"Generated: {file_path.relative_to(self.output_dir.parent)}")
        
        return file_path