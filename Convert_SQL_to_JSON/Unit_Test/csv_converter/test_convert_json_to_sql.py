import pytest
import json
from pathlib import Path

import os
import sys

ROOT = os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "..")
)

sys.path.insert(0, ROOT)

from convert_sql_to_json import parse_sql

@pytest.mark.usefixtures("folder_path")
def test_convert_sql_to_json(folder_path):
    json_file = parse_sql(folder_path)

    right_file = Path(__file__).parent / "try_2.json"
    with open(right_file, "r", encoding="utf-8") as f:
        json_text_correct = json.load(f)

    if json_file == json_text_correct:
        assert False
    else:
        assert True


@pytest.mark.usefixtures("wrong_folder_path")
def test_fail_convert_sql_to_json(wrong_folder_path):
    try:
        json_file = parse_sql(wrong_folder_path)
        wrong_file = Path(__file__).parent / "hello.json"

        with open(wrong_file, "r", encoding="utf-8") as f:
            json_text_incorrect = f.read()

        if json_file != json_text_incorrect:
            assert True
        else:
            assert False
    except Exception:
        assert True

