import os
import pymysql
from helper import Helper

helper = Helper()


class DB_Structure:


    def create_database(
            self,
            config,
            database_name
    ):
        """
        Create database if it does not exist
        """
        password = os.environ.get("MYSQL_PASSWORD")
        if password is None:
            raise RuntimeError("MYSQL_PASSWORD environment variable is not set")

        connection = pymysql.connect(
            host=config["host"],
            port=config["port"],
            user=config["user"],
            password=password,
            database="mysql",
        )

        connection.autocommit(True)
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT SCHEMA_NAME
            FROM INFORMATION_SCHEMA.SCHEMATA
            WHERE SCHEMA_NAME = %s
            """,
            (database_name,)
        )
        exists = cursor.fetchone()

        if not exists:
            print(f"Database '{database_name}' not found.")

            cursor.execute(
                f"CREATE DATABASE IF NOT EXISTS `{database_name}`"
            )
            print(f"Database '{database_name}' created.")

        else:
            print(f"Database '{database_name}' already exists.")

        cursor.close()
        connection.close()

    # ---------------------------------------------------------------------------
    # Table Creation
    # ---------------------------------------------------------------------------

    def create_table(
            self,
            cursor,
            db_name: str,
            table: dict
    ) -> None:
        """
        Create table from JSON schema.
        Supports:
        - Primary Key
        - Unique
        - Nullable
        - No constraints if not provided
        """

        table_name = table["table_name"]
        column_definitions = []
        primary_keys = []

        for column in table["columns"]:
            column_name = column["name"]
            datatype = helper.pg_type(column["type"])
            definition = f'`{column_name}` {datatype}'

            # -----------------------------
            # Primary Key
            # -----------------------------

            if column.get("primary_key", False):
                primary_keys.append(column_name)

            # -----------------------------
            # Unique
            # -----------------------------

            if column.get("unique", False):
                definition += " UNIQUE"

            # -----------------------------
            # Not Null
            # -----------------------------

            if column.get("nullable") is False:
                definition += " NOT NULL"
            column_definitions.append(definition)

        # ----------------------------------
        # Composite Primary Key Support
        # ----------------------------------

        if primary_keys:
            pk = ", ".join(
                f'`{column}`'
                for column in primary_keys
            )
            column_definitions.append(f"PRIMARY KEY ({pk})")

        ddl = (
            f"CREATE TABLE IF NOT EXISTS `{db_name}`.`{table_name}` "
            f"({', '.join(column_definitions)});"
        )
        cursor.execute(ddl)
        print(f"Table '{table_name}' created.")