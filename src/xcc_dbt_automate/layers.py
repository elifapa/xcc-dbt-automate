from typing import List, Protocol
from .parser import Column
from .parser import Table

class LayerBase(Protocol):

    @staticmethod
    def generate_sql(table: Table, source_ref: str, anonymized: bool = False) -> str:
        ...


class STGHandler:

    @staticmethod
    def generate_sql(table:Table, source_ref: str, anonymized: bool = False) -> str:
        """
        Generate SQL for STG model.
        If anonymized=True, apply PII transformations.
        """
        select_cols = []
        for col in table.columns:
            quoted_col = f'"{col.name}"'
            if anonymized and bool(getattr(col, 'is_pii', False)):
                pii_type = getattr(col, 'pii_type', None)
                if pii_type == "email":
                    select_cols.append(
                        f"    CONCAT(LEFT(SUBSTRING({quoted_col}, 1, POSITION('@' IN {quoted_col}) - 1), 1),'***@',SUBSTRING({quoted_col}, POSITION('@' IN {quoted_col}) + 1)) AS {quoted_col}"
                    )
                else:
                    select_cols.append(
                        f"    encode(digest(COALESCE({quoted_col}::text, '')::bytea, 'sha256'), 'hex') AS {quoted_col}"
                    )
            else:
                select_cols.append(f"    {quoted_col}")
        select_clause = ",\n".join(select_cols)
        return f"SELECT\n{select_clause}\nFROM {source_ref}"


class SCD2Handler:

    @staticmethod
    def generate_sql(table, stg_ref: str, scd2_ts_col: str) -> str:
        """
        Generate SQL for SCD2 model.
        Adds start_datetime, end_datetime, is_active columns using window functions.
        Assumes columns are already anonymized in the referenced STG model if needed.
        """
        pk_cols = [f'"{col.name}"' for col in table.columns if getattr(col, 'is_pk', False)]
        partition_by = ', '.join(pk_cols) if pk_cols else '"id"'

        select_cols = [f"    \"{col.name}\"" for col in table.columns]

        # Add SCD2 columns (quoted)
        quoted_scd2_ts_col = f'"{scd2_ts_col}"'
        select_cols.append(f"    {quoted_scd2_ts_col} AS start_datetime")
        select_cols.append(f"    LEAD({quoted_scd2_ts_col}) OVER (PARTITION BY {partition_by} ORDER BY {quoted_scd2_ts_col}) AS end_datetime")
        select_cols.append(f"    CASE WHEN LEAD({quoted_scd2_ts_col}) OVER (PARTITION BY {partition_by} ORDER BY {quoted_scd2_ts_col}) IS NULL THEN TRUE ELSE FALSE END AS is_active")

        select_clause = ",\n".join(select_cols)
        return f"SELECT\n{select_clause}\nFROM {stg_ref}"
