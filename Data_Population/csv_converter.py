import csv
import io
import logging
from datetime import datetime, date
from decimal import Decimal

logger = logging.getLogger(__name__)


class CSVConverter:
    """
    Utility class to convert JSON data into an in-memory CSV
    buffer compatible with PostgreSQL COPY.
    """

    def __init__(
            self,
            delimiter=",",
            null_value=""
    ):

        self.delimiter = delimiter
        self.null_value = null_value

    # --------------------------------------------------
    # Convert Python value
    # --------------------------------------------------

    def convert_value(
            self,
            value
    ):
        """
        Convert Python values to PostgreSQL compatible strings.
        """

        if value is None:
            return self.null_value

        if isinstance(value, bool):
            return "true" if value else "false"

        if isinstance(value, datetime):
            return value.strftime("%Y-%m-%d %H:%M:%S")

        if isinstance(value, date):
            return value.strftime("%Y-%m-%d")

        if isinstance(value, Decimal):
            return str(value)

        if isinstance(value, list):
            return ",".join(map(str, value))

        if isinstance(value, dict):
            return str(value)

        return str(value)

    # --------------------------------------------------
    # JSON -> CSV Buffer
    # --------------------------------------------------
    def create_buffer(
            self,
            rows,
            columns
    ):
        """
        Convert a batch of dictionaries to CSV buffer.
        """

        output = io.StringIO()

        writer = csv.writer(
            output,
            delimiter=self.delimiter,
            quoting=csv.QUOTE_MINIMAL,
            lineterminator="\n"
        )
        for row in rows:
            writer.writerow(
                [
                    self.convert_value(
                        row.get(column)
                    )
                    for column in columns
                ]
            )

        output.seek(0)

        return output

    # --------------------------------------------------
    # Validate Columns
    # --------------------------------------------------

    def validate_columns(
            self,
            rows,
            columns
    ):
        """
        Ensure every row contains all required columns.
        """

        for index, row in enumerate(rows, start=1):

            missing = [

                col

                for col in columns

                if col not in row

            ]

            if missing:

                raise ValueError(

                    f"Row {index} missing columns : {missing}"

                )

        return True