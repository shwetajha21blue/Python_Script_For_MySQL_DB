import logging
import os
from tqdm import tqdm

from json_stream import JSONStreamer
from csv_converter import CSVConverter
from validator import Validator
from helper import Helper


helper = Helper()

logger = logging.getLogger(__name__)

class BulkLoader:

    def __init__(
            self,
            connection,
            batch_size=10000
    ):
        self.connection = connection
        self.batch_size = batch_size


    # -------------------------------------------------
    # Temporary Table
    # -------------------------------------------------

    def create_temp_table(
            self,
            database_name,
            table_name
    ):
        cursor = self.connection.cursor()
        temp_table = f"{table_name}_temp"
        # MySQL: create temporary table with same structure using LIKE
        drop_query = f"DROP TABLE IF EXISTS `{temp_table}`;"
        create_query = (
            f"CREATE TEMPORARY TABLE `{temp_table}` LIKE `{database_name}`.`{table_name}`;"
        )

        cursor.execute(drop_query)
        cursor.execute(create_query)
        cursor.close()

        logger.info("Temporary table created : %s", temp_table)

        return temp_table

    # -------------------------------------------------
    # COPY Batch
    # -------------------------------------------------

    def copy_batch(
        self,
        database_name,
        table_name,
        temp_table,
        columns,
        csv_buffer
    ):
        """
        Bulk load a batch of rows into the temporary table
        using PostgreSQL COPY.

        Parameters
        ----------
        temp_table : str
            Temporary table name.

        columns : list
            List of table columns.

        csv_buffer : io.StringIO
            CSV buffer containing batch data.
            """

        cursor = self.connection.cursor()

        try:
            # get expected column data types from the target table
            cursor2 = self.connection.cursor()
            cursor2.execute(
                "SELECT COLUMN_NAME, DATA_TYPE, COLUMN_TYPE FROM information_schema.COLUMNS "
                "WHERE TABLE_SCHEMA=%s AND TABLE_NAME=%s ORDER BY ORDINAL_POSITION;",
                (database_name, table_name)
            )
            col_info = {row[0]: (row[1], row[2]) for row in cursor2.fetchall()}
            cursor2.close()

            csv_buffer.seek(0)
            reader = __import__("csv").reader(csv_buffer)

            def convert(v, colname):
                if v == "":
                    return None
                dtype, coltype = col_info.get(colname, (None, None))
                if dtype in ("tinyint", "smallint", "mediumint", "int", "bigint"):
                    lv = v.lower()
                    if lv in ("true", "false"):
                        return 1 if lv == "true" else 0
                    try:
                        return int(v)
                    except ValueError:
                        raise ValueError(
                            f"Cannot convert value '{v}' for integer column '{colname}' "
                            f"(actual type={dtype})."
                        )
                if dtype in ("decimal", "numeric", "float", "double"):
                    try:
                        return float(v)
                    except ValueError:
                        raise ValueError(
                            f"Cannot convert value '{v}' for numeric column '{colname}' "
                            f"(actual type={dtype})."
                        )
                # leave timestamps/dates/strings as-is
                return v

            rows = [
                tuple(convert(v, colname) for v, colname in zip(r, columns))
                for r in reader
            ]
            if not rows:
                logger.info("No rows to copy into '%s'.", temp_table)
                return

            cols_sql = ", ".join(f"`{c}`" for c in columns)
            placeholders = ", ".join(["%s"] * len(columns))
            insert_sql = f"INSERT INTO `{temp_table}` ({cols_sql}) VALUES ({placeholders})"

            cursor.executemany(insert_sql, rows)
            self.connection.commit()

            logger.info(
                "Copied %d rows into '%s'.",
                len(rows),
                temp_table
            )

        except Exception:
            self.connection.rollback()
            logger.exception(
                "COPY/INSERT failed for table '%s'. Column info: %s",
                temp_table,
                col_info
            )
            raise

        finally:
            cursor.close()

    # -------------------------------------------------
    # Read Columns
    # -------------------------------------------------

    def get_columns(
            self,
            database_name,
            table_name
    ):
        cursor = self.connection.cursor()

        try:
            cursor.execute(
                """
                SELECT column_name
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

            columns = [
                row[0]
                for row in cursor.fetchall()
            ]
            print(f"BulkLoader get columns: {columns}")
            if not columns:
                raise Exception(
                    f"Table '{table_name}' does not exist."
                )
            return columns

        except Exception:
            logger.exception("Unable to fetch columns.")
            raise

        finally:
            cursor.close()

    # -------------------------------------------------
    # Get Primary Key
    # -------------------------------------------------

    def get_primary_key(
            self,
            database_name,
            table_name
    ):
        """
        Return the primary key column(s) for a table.

        Parameters
        ----------
        database_name : str
            MySQL database name.

        table_name : str
            MySQL table name.

        Returns
        -------
        list

        Example
        -------
        Single PK:
            ["user_id"]

        Composite PK:
            ["user_id", "assessment_id"]
        """

        cursor = self.connection.cursor()

        try:
            cursor.execute(
                """
                SELECT
                    kcu.column_name
                FROM
                    information_schema.table_constraints tc
                JOIN
                    information_schema.key_column_usage kcu
                ON
                    tc.constraint_name = kcu.constraint_name
                AND
                    tc.table_schema = kcu.table_schema
                WHERE
                    tc.constraint_type = 'PRIMARY KEY'
                AND
                    tc.table_schema = %s
                AND
                    tc.table_name = %s
                ORDER BY
                    kcu.ordinal_position;
                """,
                (
                    database_name,
                    table_name
                )
            )

            rows = cursor.fetchall()
            if not rows:
                raise ValueError(
                    f"No primary key found for table '{database_name}.{table_name}'."
                )
            primary_keys = [
                row[0]
                for row in rows
            ]

            logger.info(
                "Primary key(s) for '%s': %s",
                table_name,
                ", ".join(primary_keys)
            )
            return primary_keys

        except Exception:
            logger.exception(
                "Failed to fetch primary key for table '%s'.",
                table_name
            )
            raise

        finally:
            cursor.close()

    # -------------------------------------------------
    # UPSERT
    # -------------------------------------------------

    def upsert(
            self,
            database_name,
            table_name,
            temp_table,
            columns
    ):
        """
        Merge data from temporary table into target table.
        If a record already exists, update it.
        Otherwise, insert it.

        Parameters
        ----------
        database_name : str
        table_name : str
        temp_table : str
        columns : list
            Ordered list of table columns.
        """

        try:
            primary_keys = self.get_primary_key(
                database_name,
                table_name
            )
        except ValueError:
            logger.warning(
                "No primary key found for '%s'. Using INSERT only.",
                table_name
            )
            primary_keys = []

        update_columns = [
            column
            for column in columns
            if column not in primary_keys
        ]

        cursor = self.connection.cursor()

        try:
            cols_sql = ", ".join(f"`{c}`" for c in columns)
            select_cols_sql = ", ".join(f"`{c}`" for c in columns)

            if not primary_keys:
                # Simple insert from temp table
                query = (
                    f"INSERT INTO `{database_name}`.`{table_name}` ({cols_sql})"
                    f" SELECT {select_cols_sql} FROM `{temp_table}`;"
                )
                cursor.execute(query)
                logger.info("Inserted data into '%s' (no primary key).", table_name)
                return

            if update_columns:
                update_clause = ", ".join(
                    f"`{col}` = VALUES(`{col}`)" for col in update_columns
                )
                query = (
                    f"INSERT INTO `{database_name}`.`{table_name}` ({cols_sql})"
                    f" SELECT {select_cols_sql} FROM `{temp_table}`"
                    f" ON DUPLICATE KEY UPDATE {update_clause};"
                )
            else:
                # DO NOTHING -> use INSERT IGNORE
                query = (
                    f"INSERT IGNORE INTO `{database_name}`.`{table_name}` ({cols_sql})"
                    f" SELECT {select_cols_sql} FROM `{temp_table}`;"
                )

            cursor.execute(query)
            logger.info("UPSERT completed successfully for '%s'.", table_name)

        except Exception:
            self.connection.rollback()
            logger.exception("UPSERT failed for table '%s'.", table_name)
            raise

        finally:
            cursor.close()

    # -------------------------------------------------
    # Drop Temporary Table
    # -------------------------------------------------

    def drop_temp_table(
            self,
            temp_table
    ):
        """
        Drop the temporary table after the load is completed.

        Parameters
        ----------
        temp_table : str
            Name of the temporary table.
        """
        cursor = self.connection.cursor()

        try:
            query = f"DROP TABLE IF EXISTS `{temp_table}`;"
            cursor.execute(query)
            logger.info("Temporary table '%s' dropped successfully.", temp_table)

        except Exception:
            self.connection.rollback()
            logger.exception("Failed to drop temporary table '%s'.", temp_table)
            raise

        finally:
            cursor.close()

    # -------------------------------------------------
    # Load Single JSON File
    # -------------------------------------------------

    def load_file(
            self,
            database_name,
            json_file
    ):
        """
        Load a single JSON file into PostgreSQL.

        Workflow
        --------
        1. Validate JSON file
        2. Read metadata
        3. Get table columns
        4. Create temporary table
        5. Stream JSON in batches
        6. Convert batch to CSV
        7. COPY into temporary table
        8. UPSERT into actual table
        9. Commit transaction
        10. Drop temporary table
        """


        streamer = JSONStreamer(batch_size=self.batch_size)
        converter = CSVConverter()
        validator = Validator(self.connection)

        temp_table = None
        try:

            # ---------------------------------------
            # Validate JSON file
            # ---------------------------------------
            validator.validate_file(
                database_name,
                json_file
            )

            # ---------------------------------------
            # Read Metadata
            # ---------------------------------------
            metadata = streamer.get_metadata(
                json_file
            )

            table_name = metadata["table_name"]
            logger.info(
                "Loading file : %s",
                json_file
            )
            logger.info(
                "Target table : %s",
                table_name
            )

            # ---------------------------------------
            # Get Columns
            # ---------------------------------------
            columns = self.get_columns(
                database_name,
                table_name
            )

            # ---------------------------------------
            # Create Temp Table
            # ---------------------------------------
            temp_table = self.create_temp_table(
                database_name,
                table_name
            )
            total_rows = 0

            # ---------------------------------------
            # Stream JSON Batch Wise
            # ---------------------------------------
            for batch in tqdm(
                    streamer.stream_batches(json_file),
                    desc=table_name,
                    unit="batch"
            ):
                if not batch:
                    continue

                csv_buffer = converter.create_buffer(
                    batch,
                    columns
                )
                self.copy_batch(
                    database_name,
                    table_name,
                    temp_table=temp_table,
                    columns=columns,
                    csv_buffer=csv_buffer
                )
                total_rows += len(batch)

                # ---------------------------------------
                # UPSERT
                # ---------------------------------------
                self.upsert(
                    database_name=database_name,
                    table_name=table_name,
                    temp_table=temp_table,
                    columns=columns
                )
                self.connection.commit()

                logger.info(
                    "%s loaded successfully.",
                    table_name
                )
                logger.info(
                    "Total Rows : %d",
                    total_rows
                )

        except Exception:
            self.connection.rollback()

            logger.exception(
                "Failed loading '%s'.",
                json_file
            )
            raise

        finally:
            if temp_table is not None:
                try:
                    self.drop_temp_table(
                        temp_table
                    )

                except Exception:
                    logger.warning(
                        "Unable to drop temp table '%s'.",
                        temp_table
                    )


    # -------------------------------------------------
    # Load All JSON Files
    # -------------------------------------------------

    def load_folder(
            self,
            database_name,
            folder_path,
            schema
    ):
        """
        Load all JSON files according to foreign-key dependency order.

        If a table fails to load, every table that depends on it
        (directly or indirectly) is skipped instead of being attempted
        and failing with a confusing FK-violation error. This keeps
        the failure summary focused on the actual root cause.
        """

        if not os.path.exists(folder_path):
            raise FileNotFoundError(
                f"Folder '{folder_path}' does not exist."
            )

        table_order   = helper.get_table_order(schema)
        table_parents = helper.get_table_parents(schema)

        logger.info(
            "%d tables found.",
            len(table_order)
        )

        success        = 0
        failed         = 0
        skipped        = 0
        failed_files   = []
        skipped_files  = []
        failed_tables  = set()   # tables that errored out
        loaded_tables  = set()   # tables that loaded successfully

        for table in table_order:

            file = f"{table}.json"
            file_path = os.path.join(
                folder_path,
                file
            )
            if not os.path.exists(file_path):
                logger.warning(
                    "File '%s' not found. Skipping.",
                    file
                )
                continue

            # ----------------------------------------------------
            # Skip this table if any ancestor already failed.
            # Prevents misleading FK-violation noise.
            # ----------------------------------------------------

            broken_parents = [
                p for p in table_parents.get(table, [])
                if p in failed_tables
            ]

            if broken_parents:
                skipped += 1
                skipped_files.append(file)

                logger.warning(
                    "Skipping '%s' — depends on failed table(s): %s",
                    file,
                    ", ".join(broken_parents)
                )
                # Mark as failed too, so its own children get skipped
                failed_tables.add(table)

                continue

            logger.info("=" * 60)
            logger.info(
                "Processing : %s",
                file
            )

            try:
                self.load_file(
                    database_name,
                    file_path
                )

                success += 1
                loaded_tables.add(table)

                logger.info(
                    "%s loaded successfully.",
                    file
                )

            except Exception:
                failed += 1
                failed_files.append(file)
                failed_tables.add(table)
                logger.exception(
                    "Failed loading '%s'.",
                    file
                )
                continue

        logger.info("=" * 60)
        logger.info("Loading Completed.")
        logger.info(
            "Total Tables : %d",
            len(table_order)
        )
        logger.info(
            "Successful : %d",
            success
        )
        logger.info(
            "Failed (root cause) : %d",
            failed
        )
        logger.info(
            "Skipped (dependent on failed table) : %d",
            skipped
        )

        if failed_files:
            logger.warning(
                "Root-cause failures (fix these first):"
            )
            for file in failed_files:
                logger.warning("  %s", file)

        if skipped_files:
            logger.warning("Skipped because a parent table failed:")
            for file in skipped_files:
                logger.warning("  %s", file)

        if failed == 0 and skipped == 0:
            logger.info("All data loaded successfully.")

        else:
            logger.error(
                "%d table(s) failed, %d table(s) skipped as a result.",
                failed,
                skipped
            )

        return {
            "total": len(table_order),
            "success": success,
            "failed": failed,
            "skipped": skipped,
            "failed_files": failed_files,
            "skipped_files": skipped_files,
        }