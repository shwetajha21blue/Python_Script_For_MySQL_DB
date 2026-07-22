# Pytest & Pytest-Cov Quick Reference

## 1. Install

```bash
python -m pip install pytest
python -m pip install pytest-cov
```

Verify:

```bash
pytest --version
python -m pip show pytest-cov
```

---

## 2. Project Structure

```text
project/
│
├── app/
│   ├── calculator.py
│   └── utils.py
│
├── tests/
│   ├── test_calculator.py
│   └── test_utils.py
│
├── pytest.ini
└── requirements.txt
```

---

## 3. Running Tests

Run all tests:

```bash
python -m pytest
```

Verbose output:

```bash
python -m pytest -v
```

Show print statements:

```bash
python -m pytest -s
```

Stop after first failure:

```bash
python -m pytest -x
```

Run only failed tests from the previous run:

```bash
python -m pytest --lf
```

Run with detailed summary:

```bash
python -m pytest -ra
```

---

## 4. Running Specific Tests

Run one file:

```bash
python -m pytest tests/test_file.py
```

Run one class:

```bash
python -m pytest tests/test_file.py::TestClass
```

Run one function:

```bash
python -m pytest tests/test_file.py::test_function
```

Run tests matching a keyword:

```bash
python -m pytest -k "login"
```

Run tests by marker:

```bash
python -m pytest -m smoke
```

---

## 5. Coverage (pytest-cov)

Install:

```bash
python -m pip install pytest-cov
```

Run coverage:

```bash
python -m pytest --cov=.
```

Cover a specific package:

```bash
python -m pytest --cov=app
```

Terminal report with missing lines:

```bash
python -m pytest --cov=app --cov-report=term-missing
```

Generate HTML report:

```bash
python -m pytest --cov=app --cov-report=html
```

Open:

```text
htmlcov/index.html
```

Generate XML report:

```bash
python -m pytest --cov=app --cov-report=xml
```

Multiple reports:

```bash
python -m pytest --cov=app --cov-report=html --cov-report=term-missing
```

> Do **not** run:
>
> ```bash
> python -m pytest-cov
> ```
>
> `pytest-cov` is a plugin, not a standalone module.

---

## 6. Common Assertions

```python
assert a == b
assert a != b
assert value is None
assert value is not None
assert item in items
assert item not in items
assert isinstance(obj, int)
```

---

## 7. Useful Pytest Features

### Exception testing

```python
import pytest

with pytest.raises(ValueError):
    divide(10, 0)
```

### Fixtures

```python
import pytest

@pytest.fixture
def sample():
    return {"name": "Shweta"}

def test_sample(sample):
    assert sample["name"] == "Shweta"
```

### Parameterized tests

```python
import pytest

@pytest.mark.parametrize(
    "a,b,result",
    [
        (1,2,3),
        (5,5,10),
        (10,-2,8),
    ]
)
def test_add(a,b,result):
    assert a+b == result
```

### Monkeypatch

```python
def test_env(monkeypatch):
    monkeypatch.setenv("USER", "admin")
```

### Mocking

```python
from unittest.mock import patch

@patch("module.requests.get")
def test_api(mock_get):
    mock_get.return_value.status_code = 200
```

### Temporary files

```python
def test_file(tmp_path):
    file = tmp_path / "demo.txt"
    file.write_text("Hello")
```

### Capture print output

```python
def test_output(capsys):
    print("Hello")
    captured = capsys.readouterr()
    assert captured.out == "Hello\n"
```

### Capture logs

```python
def test_logs(caplog):
    assert "Started" in caplog.text
```

---

## 8. pytest.ini Example

```ini
[pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts = -v
```

---

## 9. Common Errors

### No module named pytest

```bash
python -m pip install pytest
```

### No module named pytest-cov

```bash
python -m pip install pytest-cov
```

### No tests collected

- Ensure files start with `test_`.
- Ensure test functions start with `test_`.

### Import errors

Run pytest from the project root and verify imports.

---

## 10. Recommended Commands

```bash
python -m pytest
python -m pytest -v
python -m pytest -s         ==> To print all print statement in console
python -m pytest -x
python -m pytest --lf
python -m pytest tests/test_file.py
python -m pytest tests/test_file.py::test_function
python -m pytest -k keyword
python -m pytest --cov=.
python -m pytest --cov=app --cov-report=term-missing
python -m pytest --cov=app --cov-report=html
python -m pytest -o log_cli=true --log-cli-level=INFO    ==> To print logs
```

---

## 11. Best Practices

- Keep tests inside a `tests/` directory.
- Name test files `test_*.py`.
- Test normal cases, edge cases, and exceptions.
- Use fixtures for reusable setup.
- Mock external APIs and databases where appropriate.
- Aim for meaningful coverage, not just a high percentage.
