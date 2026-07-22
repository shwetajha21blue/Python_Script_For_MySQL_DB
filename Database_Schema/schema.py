import time
from pathlib import Path
from create_db_structure import DB_Structure
from connection import Connection
from create_constraint import Constraint
from helper import Helper


db_structure = DB_Structure()
connection = Connection()
constraint = Constraint()
helper = Helper()


schema_path = input("Enter schema JSON file name: ").strip()
file_name = Path(f"config/{schema_path}.json")

if not file_name.exists():
    raise FileNotFoundError(
        f"{schema_path} does not exist."
    )

# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    t_start = time.perf_counter()

    # 1. Load schema
    print("Step 1: Load schema ──────────────────────────────────")
    db_Structure = helper.load_schema(file_name)
    db_name = db_Structure["database_name"]

    # 2. Connect
    print("Step 2: Connect to database ──────────────────────────")
    conn   = connection.get_connection(db_name)
    cursor = conn.cursor()


    # 3. Create all tables
    print("Step 3: Create tables ─────────────────────────────────")
    for table in db_Structure["tables"]:
        db_structure.create_table(cursor, db_name, table)
    conn.commit()


    # 4. Add foreign keys (If present)
    print("Step 4: Add foreign keys ────────────────────────────")
    fk = 0
    for table in db_Structure["tables"]:
        if constraint.add_foreign_keys(cursor, db_name, table):
            fk += 1
    conn.commit()
    if fk > 0:
        print(f"Foreign keys added to table")
    else:
        print(f"No foreign keys to table")

    total = time.perf_counter() - t_start
    print(f"Database connection complete in {total:.2f}s")
    


if __name__ == "__main__":
    main()