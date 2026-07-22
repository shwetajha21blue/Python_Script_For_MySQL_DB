import pytest 
import sys
import os
from pathlib import Path

ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

sys.path.insert(0, ROOT)

@pytest.fixture() # pyright: ignore[reportAttributeAccessIssue]
def folder_path():
    folder_path = f"Convert_SQL_to_JSON/Unit_Test/csv_converter/try_2.sql"
    return folder_path

@pytest.fixture() # pyright: ignore[reportAttributeAccessIssue]
def wrong_folder_path():
    folder_path = f"Convert_SQL_to_JSON/Unit_Test/csv_converter/hello.sql"
    return folder_path

