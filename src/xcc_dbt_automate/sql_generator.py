"""Generate SQL files for dbt models from source definitions."""
from pathlib import Path

from .config import Layers
from .parser import SourceYamlParser, Column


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

    def _build_sql(self, columns: list[Column], source_ref: str) -> str:
        col_list = self._build_column_list(columns)
        return f"SELECT\n{col_list}\nFROM {source_ref}"
    
    def _build_pii_sql(self, columns: list[Column], source_ref: str) -> str:
        select_cols = []
        for col in columns:
            if col.is_pii:
                if col.pii_type == "name" or col.pii_type is None:
                    select_cols.append(f"    encode(digest(COALESCE({col.name}::text, ''), 'sha256'), 'hex') AS {col.name}")
                elif col.pii_type == "email":
                    select_cols.append(f"    CONCAT(LEFT(SUBSTRING({col.name}, 1, POSITION('@' IN {col.name}) - 1), 1),'***@',SUBSTRING({col.name}, POSITION('@' IN {col.name}) + 1)) AS {col.name}")
            else:
                select_cols.append(f"    {col.name}")
        return f"SELECT\n{',\n'.join(select_cols)}\nFROM {source_ref}"

    def _get_source_ref(self, source_name: str, table_name: str) -> str:
        return f"{{{{ source('{source_name}', '{table_name}') }}}}"

    def _get_ref(self, model_name: str) -> str:
        return f"{{{{ ref('{model_name}') }}}}"

    def generate(self) -> None:
        """Generate all SQL files based on source YAML."""
        for source in self.sources:
            for table in source.tables:
                # Generate for each layer
                for layer_idx, layer in enumerate(self.layers):
                    # Determine source reference
                    if layer_idx == 0:
                        # First layer: reference raw source
                        source_ref = self._get_source_ref(source.name, table.name)
                    else:
                        # Downstream layers: reference previous layer
                        prev_layer = self.layers[layer_idx - 1]
                        prev_model_name = f"{prev_layer.layer_name}__{table.name}"
                        source_ref = self._get_ref(prev_model_name)
                    
                    # Generate standard variant
                    sql = self._build_sql(table.columns, source_ref)
                    model_name = f"{layer.layer_name}__{table.name}"
                    self._write_file(layer.layer_name, model_name, sql)
                    
                    # Generate PII variant
                    sql_pii = self._build_pii_sql(table.columns, source_ref)
                    model_name_pii = f"{layer.layer_name}__{table.name}_pii"
                    self._write_file(layer.layer_name, model_name_pii, sql_pii)

    def _write_file(self, layer: str, model_name: str, sql: str) -> Path:
        """Write SQL file to disk.
        
        Args:
            layer: Layer name
            model_name: Model name (without .sql)
            sql: SQL content
            
        Returns:
            Path to written file
        """
        layer_dir = self.output_dir / layer
        layer_dir.mkdir(parents=True, exist_ok=True)
        
        file_path = layer_dir / f"{model_name}.sql"
        file_path.write_text(sql)
        
        print(f"Generated: {file_path.relative_to(self.output_dir.parent)}")
        
        return file_path