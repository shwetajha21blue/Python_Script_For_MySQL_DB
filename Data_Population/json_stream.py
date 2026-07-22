import ijson
import logging

logger = logging.getLogger(__name__)

class JSONStreamer:
    def __init__(
            self,
            batch_size=10000
    ):
        self.batch_size = batch_size

    # ---------------------------------------------
    # Read Metadata
    # ---------------------------------------------
    def get_metadata(
            self,
            json_file
    ):
        metadata = {}

        with open(json_file, "rb") as file:
            parser = ijson.parse(file)
            for prefix, event, value in parser:
                if prefix == "database_name":
                    metadata["database_name"] = value
                elif prefix == "table_name":
                    metadata["table_name"] = value
                if len(metadata) == 3:
                    break
        return metadata

    # ---------------------------------------------
    # Stream Batches
    # ---------------------------------------------
    def stream_batches(
            self,
            json_file
    ):
        batch = []
        with open(json_file, "rb") as file:
            objects = ijson.items(
                file,
                "data.item"
            )
            for row in objects:
                batch.append(row)
                if len(batch) >= self.batch_size:
                    yield batch
                    batch = []
            if batch:
                yield batch


    # ---------------------------------------------
    # First Row
    # ---------------------------------------------
    def first_row(
            self,
            json_file
    ):

        with open(json_file, "rb") as file:
            objects = ijson.items(
                file,
                "data.item"
            )
            return next(objects, None)