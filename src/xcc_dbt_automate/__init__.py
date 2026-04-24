"""XCC dbt Automate - SQL generation for dbt projects."""
from .config import Layers
from .parser import SourceYamlParser
from .sql_generator import SqlGenerator

__all__ = [
    "SqlGenerator",
    "SourceYamlParser",
    "Layers",
]


def main() -> None:
    """Entry point for the package."""
    print("Hello from xcc-dbt-automate!")
    
