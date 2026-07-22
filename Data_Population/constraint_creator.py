import logging
from psycopg2 import sql

logger = logging.getLogger(__name__)


class CheckConstraintExists:

    # ----------------------------------------------------------
    # Check Constraint Exists
    # ----------------------------------------------------------
    def constraint_exists(
            self,
            connection,
            database_name,
            constraint_name
    ):
        """
        Check whether constraint already exists.
        """
        query = """
        SELECT EXISTS
        (
            SELECT 1
            FROM information_schema.table_constraints
            WHERE table_schema=%s
            AND constraint_name=%s
        )
        """

        cursor = connection.cursor()
        cursor.execute(
            query,
            (
                database_name,
                constraint_name
            )
        )

        exists = cursor.fetchone()[0]
        cursor.close()
        return exists


    # ----------------------------------------------------------
    # Check Table Exists
    # ----------------------------------------------------------

    def table_exists(
            self,
            connection,
            database_name,
            table_name
    ):
        """
        Verify referenced table exists.
        """
        query = """
        SELECT EXISTS
        (
            SELECT 1
            FROM information_schema.tables
            WHERE table_schema=%s
            AND table_name=%s
        )
        """
        cursor = connection.cursor()
        cursor.execute(
            query,
            (
                database_name,
                table_name
            )
        )

        exists = cursor.fetchone()[0]
        cursor.close()
        return exists


    # ----------------------------------------------------------
    # Check Column Exists
    # ----------------------------------------------------------

    def column_exists(
            self,
            connection,
            database_name,
            table_name,
            column_name
    ):
        """
        Verify referenced column exists.
        """
        query = """
        SELECT EXISTS
        (
            SELECT 1
            FROM information_schema.columns
            WHERE table_schema=%s
            AND table_name=%s
            AND column_name=%s
        )
        """
        cursor = connection.cursor()
        cursor.execute(
            query,
            (
                database_name,
                table_name,
                column_name
            )
        )
        exists = cursor.fetchone()[0]
        cursor.close()
        return exists

constraint_exists = CheckConstraintExists()

class ConstraintCreator:

    # ----------------------------------------------------------
    # Create Single Foreign Key
    # ----------------------------------------------------------
    def create_foreign_key(
            self,
            connection,
            database_name,
            table_name,
            foreign_key
    ):
        """
        Create one foreign key.
        """
        column = foreign_key["column"]
        ref_table = foreign_key["references_table"]
        ref_column = foreign_key["references_column"]
        constraint_name = f"fk_{table_name}_{column}"

        print(f"""Column: {column}\n 
            Reference Table: {ref_table}\n 
            Reference Column: {ref_table}
                Constraint Name: {constraint_name}
            """)

        if constraint_exists.constraint_exists(
                connection,
                database_name,
                constraint_name
        ):
            logger.info(
                "Constraint %s already exists.",
                constraint_name
            )
            return

        if not constraint_exists.table_exists(
                connection,
                database_name,
                ref_table
        ):
            raise Exception(
                f"Referenced table '{ref_table}' does not exist."
            )

        if not constraint_exists.column_exists(
                connection,
                database_name,
                ref_table,
                ref_column
        ):
            raise Exception(
                f"Referenced column '{ref_column}' does not exist."
            )
        cursor = connection.cursor()

        try:
            query = sql.SQL(
                """
                ALTER TABLE {}.{}
                ADD CONSTRAINT {}
                FOREIGN KEY ({})
                REFERENCES {}.{}({})
                ON UPDATE CASCADE
                ON DELETE RESTRICT
                """
            ).format(
                sql.Identifier(database_name),
                sql.Identifier(table_name),
                sql.Identifier(constraint_name),
                sql.Identifier(column),
                sql.Identifier(database_name),
                sql.Identifier(ref_table),
                sql.Identifier(ref_column)
            )

            cursor.execute(query)
            logger.info(
                "Created FK : %s",
                constraint_name
            )

        except Exception:
            connection.rollback()
            logger.exception(
                "Failed creating FK : %s",
                constraint_name
            )
            raise

        finally:
            cursor.close()


    # ----------------------------------------------------------
    # Create All Constraints
    # ----------------------------------------------------------
    def create_constraints(
            self,
            connection,
            schema_json
    ):
        """
        Create all foreign keys.
        Parameters
        ----------
        connection
        schema_json
        """

        database_name = schema_json["database_name"]

        logger.info(
            "Creating Foreign Keys..."
        )

        try:

            for table in schema_json["tables"]:
                table_name = table["table_name"]

                # Get foreign keys if present; otherwise use an empty list
                foreign_keys = table.get(
                    "foreign_keys",
                    []
                )

                # Skip this table if no foreign keys exist
                if not foreign_keys:
                    logger.info(
                        "No foreign keys found for table '%s'. Skipping.",
                        table_name
                    )
                    continue

                for fk in foreign_keys:
                    self.create_foreign_key(
                        connection=connection,
                        database_name=database_name,
                        table_name=table_name,
                        foreign_key=fk
                    )

            connection.commit()
            logger.info("All Foreign Keys Created Successfully.")

        except Exception:
            connection.rollback()
            logger.exception("Foreign Key Creation Failed.")
            raise