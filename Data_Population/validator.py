import json
import logging
from constraint_creator import CheckConstraintExists
from connection import Connection

connection = Connection()

constraint_exists = CheckConstraintExists()

logger = logging.getLogger(__name__)

class Validator:
    def __init__(self, connection):
        self.connection = connection

    # -------------------------------------------------
    # Database Columns
    # -------------------------------------------------

    def get_columns(
            self,
            database_name,
            table_name
    ):

        cursor = self.connection.cursor()
        cursor.execute(
            """
            SELECT
                column_name,
                is_nullable
            FROM information_schema.columns
            WHERE table_schema=%s
            AND table_name=%s
            ORDER BY ordinal_position
            """,
            (
                database_name,
                table_name
            )
        )
        columns = {}
        for column, nullable in cursor.fetchall():
            columns[column] = {
                "nullable": nullable == "YES"
            }
        print(f"validator get column: {columns}")
        cursor.close()
        return columns

    # -------------------------------------------------
    # Primary Key
    # -------------------------------------------------

    def get_primary_key(
            self,
            database_name,
            table_name
    ):
        cursor = self.connection.cursor()
        # Use SHOW KEYS which is unambiguous for MySQL
        query = f"SHOW KEYS FROM `{database_name}`.`{table_name}` WHERE Key_name = 'PRIMARY'"
        try:
            cursor.execute(query)
        except Exception:
            cursor.close()
            raise ValueError(f"No primary key found for table '{database_name}.{table_name}'.")

        rows = cursor.fetchall()
        cursor.close()

        # rows columns: Table, Non_unique, Key_name, Seq_in_index, Column_name, ...
        if not rows:
            raise ValueError(
                f"No primary key found for table '{database_name}.{table_name}'."
            )

        primary_keys = [r[4] for r in rows]
        logger.info("Primary keys for %s.%s: %s", database_name, table_name, primary_keys)
        return primary_keys

    # -------------------------------------------------
    # Validate One Record
    # -------------------------------------------------

    def validate_row(
            self,
            row,
            db_columns,
            primary_key,
            row_number
    ):

        # Unknown columns
        for column in row:
            if column not in db_columns:
                raise ValueError(
                    f"Row {row_number}: Unknown column '{column}'"
                )

        # Missing columns
        for column in db_columns:
            if column not in row:
                raise ValueError(
                    f"Row {row_number}: Missing column '{column}'"
                )
            
        # Skip PK validation if schema has no primary key
        if primary_key:
            # primary_key is a list of column names
            for pk in primary_key:
                if pk not in row:
                    raise ValueError(
                        f"Row {row_number}: Primary Key '{pk}' missing"
                    )

        # NOT NULL
        for column, info in db_columns.items():
            if not info["nullable"]:
                if row[column] is None:
                    raise ValueError(f"Row {row_number}: '{column}' cannot be NULL")

    # -------------------------------------------------
    # Validate File
    # -------------------------------------------------

    def validate_file(
            self,
            database_name,
            json_file
    ):
        logger.info(
            "Validating %s",
            json_file
        )

        with open(
                json_file,
                "r",
                encoding="utf8"
        ) as f:
            data = json.load(f)

        if "table_name" not in data:
            raise Exception("table_name missing.")

        if "data" not in data:
            raise Exception("data key missing.")

        table_name = data["table_name"]
        logger.debug("validate_file: database=%s table=%s file=%s", database_name, table_name, json_file)
        if not constraint_exists.table_exists(
                self.connection,
                database_name,
                table_name
        ):
            raise Exception(f"Table '{table_name}' does not exist.")

        db_columns = self.get_columns(
            database_name,
            table_name
        )

        try:
            primary_key = self.get_primary_key(
                database_name,
                table_name
            )
        except ValueError:
            logger.warning(
                "No primary key found for '%s'. Using INSERT only.",
                table_name
            )
            primary_key = []

        total = 0
        for row in data["data"]:
            total += 1
            self.validate_row(
                row,
                db_columns,
                primary_key,
                total
            )

        logger.info(
            "%s validated successfully (%d rows)",
            table_name,
            total
        )

        return table_name