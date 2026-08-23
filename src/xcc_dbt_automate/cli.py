"""Typer CLI for SQL generation."""
import typer
from pathlib import Path
from typing import Optional

from . import SqlGenerator, Layers

app = typer.Typer()


@app.command()
def generate(
    yaml_path: str = typer.Option(
        "dbt_automate/models/sources/_postgres_sources.yml",
        "--yaml-path", "-y",
        help="Path to the source YAML file"
    ),
    output_dir: str = typer.Option(
        "dbt_automate/models/generated",
        "--output-dir", "-o",
        help="Output directory for generated SQL files"
    ),
    layers: Optional[list[str]] = typer.Option(
        None,
        "--layers", "-l",
        help="Layers to generate (staging, scd2, mart). Default: staging,scd2"
    )
):
    """Generate SQL files for dbt models from source YAML."""
    # Parse layers
    if layers:
        layer_enums = []
        for layer_name in layers:
            layer_name = layer_name.upper()
            if hasattr(Layers, layer_name):
                layer_enums.append(getattr(Layers, layer_name))
            else:
                typer.echo(f"❌ Unknown layer: {layer_name}", err=True)
                raise typer.Exit(1)
        layer_enums.sort()  # Sort by precedence
    else:
        layer_enums = [Layers.STAGING, Layers.SCD2]

    try:
        # Create generator
        generator = SqlGenerator(
            yaml_path=Path(yaml_path),
            output_dir=Path(output_dir),
            layers=layer_enums
        )

        # Generate SQL files
        generator.generate()

        typer.echo("✅ Generation complete!")
        typer.echo(f"Output directory: {output_dir}")
        typer.echo(f"Layers generated: {', '.join([l.layer_name for l in layer_enums])}")

    except FileNotFoundError as e:
        typer.echo(f"❌ File not found: {e}", err=True)
        raise typer.Exit(1)
    except Exception as e:
        typer.echo(f"❌ Error: {e}", err=True)
        raise typer.Exit(1)


@app.command()
def inspect(
    yaml_path: str = typer.Option(
        "dbt_automate/models/sources/_postgres_sources.yml",
        "--yaml-path", "-y",
        help="Path to the source YAML file"
    )
):
    """Inspect a source YAML file and show its structure."""
    from .parser import SourceYamlParser

    try:
        sources = SourceYamlParser.parse(Path(yaml_path))

        typer.echo("Source YAML Structure:")
        typer.echo("")

        for source in sources:
            typer.echo(f"Source: {source.name}")
            typer.echo(f"   Tables: {len(source.tables)}")

            for table in source.tables:
                pii_count = sum(1 for col in table.columns if col.is_pii)
                scd2_count = sum(1 for col in table.columns if col.is_scd2_ts)
                typer.echo(f"   ├── {table.name} ({len(table.columns)} columns, {pii_count} PII, {scd2_count} SCD2)")

                # Show PII columns
                for col in table.columns:
                    if col.is_pii:
                        indicator = "🔒" if col.is_pii else "  "
                        typer.echo(f"   │   {indicator} {col.name} ({col.pii_type or 'unknown'})")
                    elif col.is_scd2_ts:
                        indicator = "🔄" if col.is_scd2_ts else "  "
                        typer.echo(f"   │   {indicator} {col.name}")
                    elif col.is_pk:
                        indicator = "🔑" if col.is_pk else "  "
                        typer.echo(f"   │   {indicator} {col.name}")

            typer.echo("")

    except FileNotFoundError as e:
        typer.echo(f"❌ File not found: {e}", err=True)
        raise typer.Exit(1)
    except Exception as e:
        typer.echo(f"❌ Error: {e}", err=True)
        raise typer.Exit(1)


if __name__ == "__main__":
    app()
