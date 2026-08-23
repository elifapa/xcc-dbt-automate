"""Parser for dbt source YAML files."""
from pathlib import Path
from dataclasses import dataclass

import yaml


@dataclass
class Column:
    """Represents a column in a dbt source table."""
    name: str
    is_pii: bool
    pii_type: str
    is_scd2_ts: bool
    is_pk: bool

@dataclass
class Table:
    """Represents a table in a dbt source."""
    name: str
    columns: list[Column]

@dataclass
class Source:
    """Represents a dbt source."""
    name: str
    tables: list[Table]

class SourceYamlParser:
    """Parses dbt source YAML files."""

    @staticmethod
    def parse(yaml_path: Path | str) -> list[Source]:
        """Parse source YAML and return list of Source objects.
        
        Args:
            yaml_path: Path to source YAML file
            
        Returns:
            List of Source objects with tables and columns
        """
        with open(yaml_path) as f:
            data = yaml.safe_load(f)
        
        sources = []
        for source_data in data.get("sources", []):
            source_name = source_data.get("name")
            tables = []
            
            for table_data in source_data.get("tables", []):
                table_name = table_data.get("name")
                columns = []
                
                for column_data in table_data.get("columns", []):
                    column_name = column_data.get("name")
                    
                    # Check for PII information in config.meta
                    config = column_data.get("config", {})
                    meta = config.get("meta", {})
                    is_pii = bool(meta.get("is_pii", False))
                    pii_type = meta.get("pii_type", None)
                    is_scd2_ts = bool(meta.get("is_scd2_ts", False))
                    is_pk = bool(meta.get("is_pk", False))
                    columns.append(Column(
                        name=column_name,
                        is_pii=is_pii,
                        pii_type=pii_type,
                        is_scd2_ts=is_scd2_ts,
                        is_pk=is_pk
                    ))
                
                tables.append(Table(name=table_name, columns=columns))
            
            sources.append(Source(name=source_name, tables=tables))

        return sources
