import time
from pathlib import Path
from helper import Helper
from generate_data_in_json import Generator
from export_to_json import export_generated_to_json

file_name = input("Enter schema JSON file name: ").strip()
file_path = Path(f"config/{file_name}.json")

if not file_path.exists():
    raise FileNotFoundError(
        f"{file_name} does not exist."
    )

ROOT_ROW_COUNT = int(input("Number of root-table rows (e.g. users): "))
ROWS_PER_ROOT = int(input("Child rows per root row (e.g. sessions per user): "))
LOOKUP_SIZE = int(input("Rows for config/lookup tables (no FKs): "))

# ROOT_ROW_COUNT = 10  # number of root-table rows (e.g. users)
# ROWS_PER_ROOT = 5    # child rows per root row (e.g. sessions per user)
# LOOKUP_SIZE = 10  # rows for config/lookup tables (no FKs)

helper = Helper()
generator = Generator()

def main():
    t_start = time.perf_counter()

    # 1. Load schema
    print("Step 1: Load schema ──────────────────────────────────")
    db_structure = helper.load_schema(file_path)
    db_name = db_structure["database_name"]
    output_folder = Path(file_name) 

    # 2. Generate fake data in memory
    print(f"Step 2: Generate fake data ({ROOT_ROW_COUNT} root rows) ──────────────")
    generated = generator.generate_all_tables(
        db_structure=db_structure,
        root_row_count=ROOT_ROW_COUNT,
        rows_per_root=ROWS_PER_ROOT,
        lookup_size=LOOKUP_SIZE,
    )

    # 3. Export to JSON files
    print(f"Step 3: Export to JSON → {output_folder}/ ─────────────────")
    export_generated_to_json(
        generated,
        output_folder,
        database_name=db_name,
    )

    total = time.perf_counter() - t_start
    print(f"Fake data generate in json files complete in {total:.2f}s")

if __name__ == "__main__":
    main()