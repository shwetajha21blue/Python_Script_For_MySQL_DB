import json
from pathlib import Path
from collections import defaultdict, deque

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

    def get_table_parents(self, schema):
        """
        Return a map of table_name -> list of direct parent table names,
        based on foreign keys. Used to skip children when a parent
        fails to load, instead of letting them fail with confusing
        FK-violation errors.
        """

        parents = defaultdict(list)

        for table in schema["tables"]:
            child = table["table_name"]

            for fk in table.get("foreign_keys", []):
                if "references" in fk:
                    parent = fk["references"]["table"]
                elif "references_table" in fk:
                    parent = fk["references_table"]
                else:
                    continue
                parents[child].append(parent)

        return parents


    def get_table_order(self, schema):
        """
        Return tables in dependency order using
        topological sorting.
        """

        graph = defaultdict(list)
        indegree = defaultdict(int)
        tables = set()

        # ---------------------------------------
        # Register all tables
        # ---------------------------------------

        for table in schema["tables"]:
            table_name = table["table_name"]
            tables.add(table_name)
            indegree[table_name] = 0

        # ---------------------------------------
        # Build Dependency Graph
        # parent ----> child
        # ---------------------------------------

        for table in schema["tables"]:
            child = table["table_name"]
            for fk in table.get("foreign_keys", []):
                if "references" in fk:
                    parent = fk["references"]["table"]
                elif "references_table" in fk:
                    parent = fk["references_table"]
                else:
                    raise ValueError(
                        f"Invalid foreign key definition in table "
                        f"'{child}': {fk}"
                    )

                # Ignore invalid references
                if parent not in tables:
                    raise ValueError(
                        f"Referenced table '{parent}' "
                        f"not found in schema."
                    )

                graph[parent].append(child)
                indegree[child] += 1

        # ---------------------------------------
        # Topological Sort
        # ---------------------------------------

        queue = deque()

        for table in tables:
            if indegree[table] == 0:
                queue.append(table)

        order = []

        while queue:
            current = queue.popleft()
            order.append(current)
            for child in graph[current]:
                indegree[child] -= 1

                if indegree[child] == 0:
                    queue.append(child)

        # ---------------------------------------
        # Cycle Detection
        # ---------------------------------------

        if len(order) != len(tables):
            remaining = [
                table
                for table in tables
                if indegree[table] > 0

            ]

            raise Exception(
                "Circular dependency detected.\n"
                f"Remaining tables: {remaining}"
            )

        return order

