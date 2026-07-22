import logging

logger = logging.getLogger(__name__)

# ---------------------------------------------------------
# MySQL Data Type Mapping
# ---------------------------------------------------------


TYPE_MAPPING = {
    "string": "TEXT",
    "text": "TEXT",
    "varchar": "VARCHAR(255)",
    "varchar(10)": "VARCHAR(10)",
    "varchar(255)": "VARCHAR(255)",
    "char": "CHAR",
    "integer": "INT",
    "int": "INT",
    "bigint": "BIGINT",
    "smallint": "SMALLINT",
    "decimal": "DECIMAL(10,2)",
    "numeric": "DECIMAL(10,2)",
    "float": "FLOAT",
    "double": "DOUBLE",
    "boolean": "BOOLEAN",
    "date": "DATE",
    "timestamp": "TIMESTAMP",
    "datetime": "DATETIME",
    "json": "JSON",
    "uuid": "CHAR(36)"
}


class SchemaCreator:

    # ---------------------------------------------------------
    # Create One Table
    # ---------------------------------------------------------

    def create_table(
            self,
            connection,
            database_name,
            table
    ):
        table_name = table["table_name"]
        column_defs = []
        primary_keys = []
        unique_columns = []

        for column in table["columns"]:
            column_name = column["name"]
            col_type_raw = column["type"]
            data_type = TYPE_MAPPING.get(
                col_type_raw.lower(),
                None
            )

            # Fallback: map enum-like types to VARCHAR(255) for MySQL
            if data_type is None:
                if isinstance(col_type_raw, str) and col_type_raw.lower().endswith("_enum"):
                    data_type = "VARCHAR(255)"
                else:
                    data_type = col_type_raw

            definition = f'`{column_name}` {data_type}'

            # Default: nullable=True
            if not column.get("nullable", True):
                definition += " NOT NULL"
            column_defs.append(definition)
            print(f"Nullable: {column_defs}")

            # Optional PK
            if column.get("primary_key", False):
                primary_keys.append(column_name)

            # Optional UNIQUE
            if column.get("unique", False):
                unique_columns.append(column_name)

        if primary_keys:
            column_defs.append(
                "PRIMARY KEY ({})".format(
                    ", ".join(
                        f'`{pk}`'
                        for pk in primary_keys
                    )
                )
            )
            print(f"Primary Keys: {column_defs}")

        for column in unique_columns:
            column_defs.append(
                f'UNIQUE (`{column}`)'
            )
        print(f"Unique Keys: {column_defs}")

        query = f'''
        CREATE TABLE IF NOT EXISTS `{database_name}`.`{table_name}`
        (
            {", ".join(column_defs)}
        );
        '''
        cursor = connection.cursor()

        try:
            cursor.execute(query)
            connection.commit()
            logger.info(
                "Table '%s' created.",
                table_name
            )

        except Exception:
            connection.rollback()
            logger.exception(
                "Failed creating table '%s'.",
                table_name
            )
            raise

        finally:
            cursor.close()


    # ---------------------------------------------------------
    # Create All Tables
    # ---------------------------------------------------------

    def create_schema_from_json(
            self,
            connection,
            schema_json
    ):
        """
        Create PostgreSQL schema and all tables.
        Parameters
        ----------
        connection
        schema_json
        """

        logger.info(
            "Creating tables..."
        )

        database_name = schema_json["database_name"]
        for table in schema_json["tables"]:
            self.create_table(
                connection,
                database_name,
                table
            )

        logger.info(
            "Table creation completed."
        )