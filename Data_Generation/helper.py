import json
from pathlib import Path


class Helper:
    # ---------------------------------------------------------------------------
    # Load Schema (Database Structure)
    # ---------------------------------------------------------------------------
    def load_schema(self, path: Path) -> dict:
        """
        Load db_Structure.json and normalize object names.
        Do not modify or add constraint fields.
        """

        with open(path, "r", encoding="utf-8") as file:
            db_Structure = json.load(file)

        if ("database_name" not in db_Structure or not db_Structure["database_name"].strip()
            or "tables" not in db_Structure or not type(db_Structure["tables"])==list):
            raise ValueError(
                "JSON database structure is not as accepted.\n" 
                "Please follow the real JSON structure."
            )
        
        db_Structure["database_name"] = db_Structure["database_name"].lower()

        for tables in db_Structure.get("tables", []):
            if ("table_name" not in tables or not tables["table_name"].strip()
                or "columns" not in tables or not type(tables["columns"]) == list):
                raise ValueError(
                    "JSON table structure is not as accepted.\n" 
                    "Please follow the real JSON structure."
                )
            tables["table_name"] = tables["table_name"].lower()

            for column in tables.get("columns", []):
                print(f"Columns {column}")
                if ("name" not in column or not column["name"].strip()
                    or "type" not in column or not column["type"].strip()):
                    raise ValueError(
                        "JSON column structure is not as accepted.\n"
                        "Please follow the real JSON structure."
                    )
                column["name"] = column["name"].lower()
                column["type"] = column["type"].lower()

            if ("foreign_keys" in tables and not type(tables["foreign_keys"])==list):
                raise ValueError(
                    "Foreign Key value should be in list."
                )
            for fk in tables.get("foreign_keys", []):
                if (("column" not in fk or not fk["column"].strip())
                    or ("references_table" not in fk or not fk["references_table"].strip())
                    or ("references_column" not in fk or not fk["references_column"].strip())):
                    raise ValueError(
                        "JSON foreign key structure is not as accepted.\n"
                        "Please follow the real JSON structure."
                    )
                fk["column"] = fk["column"].lower()
                fk["references_table"] = fk["references_table"].lower()
                fk["references_column"] = fk["references_column"].lower()

        return db_Structure


    # ---------------------------------------------------------------------------
    # Schema analysis helpers  (all pure — no table-name knowledge)
    # ---------------------------------------------------------------------------

    def build_fk_map(self, schema: dict) -> dict[str, dict]:
        """
        Build a full FK lookup:
            { table_name: { col_name: { references_table, references_column } } }
        """
        fk_map: dict[str, dict] = {}
        for table in schema["tables"]:
            tname = table["table_name"]
            fk_map[tname] = {}
            for fk in table.get("foreign_keys", []):
                fk_map[tname][fk["column"]] = {
                    "references_table":  fk["references_table"],
                    "references_column": fk["references_column"],
                }
        return fk_map


    def get_unique_cols(self, table: dict) -> set[str]:
        """Column names marked unique=True (PKs excluded — they're always unique)."""
        return {
            col["name"]
            for col in table["columns"]
            if col.get("unique") and not col.get("primary_key")
        }

    def get_null_cols(self, table: dict) -> set[str]:
        """Column names marked nullable=True"""
        return {
            col["name"]
            for col in table["columns"]
            if col.get("nullable")
        }


    def get_pk_col(self, table: dict) -> str | None:
        for col in table["columns"]:
            if col.get("primary_key"):
                return col["name"]
        return None


    def find_root_tables(self, fk_map: dict) -> set[str]:
        """
        Root tables = tables with NO foreign keys pointing to other tables.
        These are the 'anchor' entities (like 'users', 'products', 'customers').
        Row count for root tables comes from the caller (root_row_count).
        """
        return {
            name
            for name, fks in fk_map.items()
            if not fks  # zero outgoing FK references
        }


    def ancestors_include_root(
        self,
        table_name: str,
        fk_map: dict,
        root_tables: set[str],
        visited: set[str] | None = None,
    ) -> bool:
        """
        Walk the FK graph upward. Return True if any ancestor is a root table.
        This tells us the table's row count should scale with root_row_count.
        """
        if visited is None:
            visited = set()
        if table_name in visited:
            return False
        visited.add(table_name)

        for fk_info in fk_map.get(table_name, {}).values():
            parent = fk_info["references_table"]
            if parent in root_tables:
                return True
            if self.ancestors_include_root(parent, fk_map, root_tables, visited):
                return True
        return False


    def is_lookup_table(self, table_name: str, fk_map: dict) -> bool:
        """
        A lookup / config table has no FKs at all — it's purely referenced by others.
        Row count: small fixed number (configurable via lookup_size).
        """
        return not fk_map.get(table_name)
