import json
from pathlib import Path


# ---------------------------------------------------------------------------
# MySQL type mapping
# ---------------------------------------------------------------------------

MYSQL_TYPE_MAP = {
    "string": "VARCHAR(255)",
    "varchar": "VARCHAR(255)",
    "text": "TEXT",
    "boolean": "BOOLEAN",
    "int": "INT",
    "integer": "INT",
    "bigint": "BIGINT",
    "tinyint": "TINYINT",
    "decimal": "DECIMAL(10,2)",
    "numeric": "DECIMAL(10,2)",
    "float": "FLOAT",
    "double": "DOUBLE",
    "date": "DATE",
    "timestamp": "TIMESTAMP",
    "datetime": "DATETIME",
    "json": "JSON"
}

class Helper:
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


    def pg_type(self, col_type: str) -> str|None:
        """
        Map a schema JSON type to a real PostgreSQL type.
        """
        try:
            col_type = col_type.strip()
        
            if "(" in col_type:
                base, _, rest = col_type.partition("(")
                base = base.strip().lower()
                param = rest.rstrip(")").strip()
            else:
                base = col_type.lower()
                param = None
        
            if base not in MYSQL_TYPE_MAP:
                if base.endswith("_enum"):
                    return "VARCHAR(255)"
                raise ValueError(
                    f"Unsupported column type '{col_type}'. "
                    f"Known base types: {sorted(MYSQL_TYPE_MAP)}"
                )
            sql_base = MYSQL_TYPE_MAP[base]

            if param is not None:
                if "(" in sql_base:
                    sql_base = sql_base.split("(")[0]
                return f"{sql_base}({param})"
            return sql_base
        
        except Exception as e:
            print(e)
            raise