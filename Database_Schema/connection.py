import json
import os
import pymysql
from pymysql.err import OperationalError
from dotenv import load_dotenv
from create_db_structure import DB_Structure

load_dotenv()

db_structure = DB_Structure()

class Connection:
    def load_config(self):
        """
        Load PostgreSQL server configuration
        """
        with open(
            "config/config.json",
            "r"
        ) as file:
            config = json.load(file)

        return config

    def get_connection(
            self,
            database_name
    ):
        """
        Connect to target database.
        Create database automatically if it does not exist.
        """
        config = self.load_config()
        password = os.getenv("MYSQL_PASSWORD")

        if not password:
            raise ValueError("DB_PASSWORD not found in .env file")

        try:
            connection = pymysql.connect(
                host=config["host"],
                port=config["port"],
                database=database_name,
                user=config["user"],
                password=password
            )

            print(f"Connected to '{database_name}'")
            return connection

        except OperationalError as error:
            print("Connection failed.")
            print(error)

            if (
                f"Unknown database '{database_name}'"
                in str(error)
            ):

                print("Creating database...")
                db_structure.create_database(
                    config,
                    database_name
                )
                connection = pymysql.connect(
                    host=config["host"],
                    port=config["port"],
                    database=database_name,
                    user=config["user"],
                    password=password
                )
                print(f"Connected to '{database_name}'")
                return connection
            raise


