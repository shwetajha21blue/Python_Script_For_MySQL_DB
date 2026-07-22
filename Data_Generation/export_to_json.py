import json
from pathlib import Path


def export_generated_to_json(
    generated_data: dict[str, list[dict]],
    output_folder: str | Path,
    database_name: str,
    verbose: bool = True,
) -> None:
    """
    Write each table's rows directly from the in-memory generated_data dict,
    wrapped with database_name / table_name metadata.

    Parameters
    ----------
    generated_data : { table_name: [row_dict, ...] }
    output_folder  : directory to write <table_name>.json files into
    database_name  : value written into each file's "database_name" key
    """
    folder = Path(output_folder)
    folder.mkdir(parents=True, exist_ok=True)

    for table_name, rows in generated_data.items():
        payload = {
            "database_name": database_name,
            "table_name": table_name,
            "data": rows,
        }

        path = folder / f"{table_name}.json"
        with open(path, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, default=str)

        if verbose:
            print(f"Exported {table_name:<45} → {path}  ({len(rows)} rows)")