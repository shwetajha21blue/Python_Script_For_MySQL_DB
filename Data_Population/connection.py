import json
import os
import pymysql
from psycopg2 import OperationalError
from dotenv import load_dotenv

load_dotenv()


class Connection:
    def load_config(self):
        """
        Load PostgreSQL server configuration
        """
        with open(
            "config/config.json",
            "r"
        ) as file:
            return json.load(file)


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
            raise ValueError("MYSQL_PASSWORD not found in .env file")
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
                f'database "{database_name}" does not exist'
                in str(error)
            ):
                print("Database does not exist")
            raise


