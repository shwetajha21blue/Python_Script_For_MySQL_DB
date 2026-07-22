class Constraint:

    # ---------------------------------------------------------------------------
    # Check Constraint Exists
    # ---------------------------------------------------------------------------
    def constraint_exists(
            self,
            cursor,
            db_name,
            table_name,
            constraint_name
    ):

        cursor.execute(
            """
            SELECT EXISTS (
                SELECT 1
                FROM information_schema.table_constraints
                WHERE table_schema = %s
                AND table_name = %s
                AND constraint_name = %s
            )
            """,
            (
                db_name,
                table_name,
                constraint_name
            )
        )

        return cursor.fetchone()[0]


    # ---------------------------------------------------------------------------
    # Foreign key creation
    # ---------------------------------------------------------------------------
    def add_foreign_keys(
            self,
            cursor,
            db_name,
            table
    ):
        """
        Create foreign keys only if they exist in schema.json.
        """
        table_name = table["table_name"]
        foreign_keys = table.get("foreign_keys",[])

        # No foreign keys
        if not foreign_keys:
            return

        for fk in foreign_keys:
            column = fk["column"]
            reference_table = fk["references_table"]
            reference_column = fk["references_column"]
            constraint_name = (f"fk_{table_name}_{column}")

            if self.constraint_exists(
                    cursor,
                    db_name,
                    table_name,
                    constraint_name
            ):
                print(f"{constraint_name} already exists.")
                continue

            query = (
                f"ALTER TABLE `{db_name}`.`{table_name}` "
                f"ADD CONSTRAINT `{constraint_name}` "
                f"FOREIGN KEY (`{column}`) "
                f"REFERENCES `{db_name}`.`{reference_table}` (`{reference_column}`) "
                f"ON DELETE NO ACTION "
                f"ON UPDATE NO ACTION;"
            )
            cursor.execute(query.strip())

            print(f"{constraint_name} created.")
        return f"Foreign Key is Present."