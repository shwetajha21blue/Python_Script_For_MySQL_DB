import re
import json
import sys
import os

sys.path.append(
    os.path.abspath(
        os.path.join(os.path.dirname(__file__), "..")
    )
)

def parse_sql(sql_text):
    result = {
        "database_name": None,
        "tables": []
    }

    # ----------------------------
    # Database
    # ----------------------------
    db_match = re.search(
        r'CREATE\s+DATABASE\s+("?)(\w+)\1',
        sql_text,
        re.IGNORECASE
    )

    if db_match:
        result["database_name"] = db_match.group(2).lower()
    else: 
        db_name = input("Enter database name: ")
        result["database_name"] = db_name

    # ----------------------------
    # CREATE TABLE
    # ----------------------------
    table_pattern = re.compile(
        r'CREATE\s+TABLE\s+"?(\w+)"?\s*\((.*?)\);',
        re.DOTALL | re.IGNORECASE
    )

    tables = {}

    for table_match in table_pattern.finditer(sql_text):

        table_name = table_match.group(1).lower()
        body = table_match.group(2).lower()

        table = {
            "table_name": table_name,
            "columns": []
            # NOTE: "foreign_keys" is intentionally NOT added here.
            # It only gets added later, and only if this table actually
            # has at least one FK found by fk_pattern below.
        }
        lines = []
        current = ""
        bracket = 0

        for ch in body:
            if ch == "(":
                bracket += 1
            elif ch == ")":
                bracket -= 1

            if ch == "," and bracket == 0:
                lines.append(current.strip())
                current = ""
            else:
                current += ch

        if current.strip():
            lines.append(current.strip())

        for line in lines:
            line = line.rstrip(",")
            if line.upper().startswith("PRIMARY KEY"):
                continue
            if line.upper().startswith("FOREIGN KEY"):
                continue

            m = re.match(r'"([^"]+)"\s+([^\s,]+(?:\([^)]+\))?)\s*(.*)', line)

            if not m:
                continue

            col_name = m.group(1).lower()
            data_type = m.group(2).lower()
            constraints = m.group(3).upper()

            column = {
                "name": col_name,
                "type": data_type,
                "nullable": "NOT NULL" not in constraints
            }

            # Only add "primary_key" if the SQL actually declares it on this column.
            if "PRIMARY KEY" in constraints:
                column["primary_key"] = True

            # Only add "unique" if the SQL actually declares it on this column.
            if "UNIQUE" in constraints:
                column["unique"] = True

            table["columns"].append(column)

        tables[table_name] = table

    # ----------------------------
    # ALTER TABLE FOREIGN KEY
    # ----------------------------

    fk_pattern = re.compile(
        r'ALTER\s+TABLE\s+"?(\w+)"?\s+ADD\s+FOREIGN\s+KEY\s*\("([^"]+)"\)\s+REFERENCES\s+"?(\w+)"?\s*\("([^"]+)"\)',
        re.IGNORECASE
    )

    for fk in fk_pattern.finditer(sql_text):
        table_name = fk.group(1).lower()
        if table_name in tables:
            # Only now do we add "foreign_keys" - and only to this table,
            # since it's only added the first time an FK is actually found for it.
            tables[table_name].setdefault("foreign_keys", []).append({
                "column": fk.group(2).lower(),
                "references_table": fk.group(3).lower(),
                "references_column": fk.group(4).lower()
            })

    # Also catch inline "FOREIGN KEY (...) REFERENCES ..." declared inside CREATE TABLE,
    # in case some tables define FKs inline rather than via a separate ALTER TABLE.
    inline_fk_pattern = re.compile(
        r'FOREIGN\s+KEY\s*\("([^"]+)"\)\s+REFERENCES\s+"?(\w+)"?\s*\("([^"]+)"\)',
        re.IGNORECASE
    )

    for table_match in table_pattern.finditer(sql_text):
        table_name = table_match.group(1).lower()
        body = table_match.group(2)
        for fk in inline_fk_pattern.finditer(body):
            if table_name in tables:
                tables[table_name].setdefault("foreign_keys", []).append({
                    "column": fk.group(1).lower(),
                    "references_table": fk.group(2).lower(),
                    "references_column": fk.group(3).lower()
                })
    result["tables"] = list(tables.values())

    return result


if __name__ == "__main__":
    # sql_file = "config/try_2.sql"
    input_file = input("Enter SQL file path: ").strip()
    sql_file = f"config/{input_file}.sql"

    # ----------------------------
    # Read SQL File
    # ----------------------------

    with open(sql_file, "r", encoding="utf-8") as f:
        sql_text = f.read()

    result = parse_sql(sql_text)
    print(result)

    output_file = f"config/{input_file}.json"

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=4)

    print("JSON generated successfully.")