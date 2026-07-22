import logging
import sys
from pathlib import Path
from schema_creator import SchemaCreator
from constraint_creator import ConstraintCreator
from bulk_loader import BulkLoader
from helper import Helper
from connection import Connection

pg_connection = Connection()
schemaCreator = SchemaCreator()
constraintCreator = ConstraintCreator()
helper = Helper()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s"
)

logger = logging.getLogger(__name__)


file_name = input("Enter schema JSON file name: ").strip()
file_path = Path(f"config/{file_name}.json")

output_folder = file_name

if not file_path.exists():
    raise FileNotFoundError(
        f"{file_path} does not exist."
    )


def main():
    connection = None

    try:
        print("-------- PostgreSQL JSON Loader ----------")

        # ----------------------------
        # Read Schema
        # ----------------------------
        schema = helper.load_schema(file_path)
        database_name = schema["database_name"]

        # ----------------------------
        # Database Connection
        # ----------------------------
        connection = pg_connection.get_connection(database_name)
        logger.info("Connected to database.")

        # ----------------------------
        # Create Schema & Tables
        # ----------------------------
        schemaCreator.create_schema_from_json(
            connection,
            schema
        )
        logger.info("Tables created.")

        # ----------------------------
        # Foreign Keys
        # ----------------------------
        constraintCreator.create_constraints(
            connection,
            schema
        )
        logger.info("Constraints created.")

        # ----------------------------
        # Bulk Loader
        # ----------------------------
        loader = BulkLoader(
            connection,
            batch_size=10000
        )

        result = loader.load_folder(
            database_name,
            output_folder,
            schema=schema
        )

        if result["failed"] == 0 and result["skipped"] == 0:
            logger.info("All data loaded successfully.")
            print("\nFinished Successfully.")
        else:
            logger.error(
                "Loader finished with errors: %d failed, %d skipped.",
                result["failed"],
                result["skipped"]
            )
            print(
                f"\nFinished with errors: "
                f"{result['failed']} failed, {result['skipped']} skipped. "
                f"Check the log above for root-cause failures."
            )
            sys.exit(1)

    except Exception:
        logger.exception("ETL Failed.")

        if connection:
            connection.rollback()
        sys.exit(1)

    finally:
        if connection:
            connection.close()
            logger.info("Connection Closed.")

if __name__ == "__main__":
    main()