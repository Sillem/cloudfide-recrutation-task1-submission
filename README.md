# Cloudfide task 1 submission
Author: Adam Dohojda

This project was developed using [uv](https://docs.astral.sh/uv/) package manager, but it is possible to use it with bare python with `pandas==3.0.1` and `pytest` package.
## Usage
To run tasks predefined in the task:
- with uv
```
uv run pytest test_virtual_column.py
```
- without uv
```
python -m pytest test_virtual_column.py
```
## Repository structure
```
├── solution.py # file containing solution, namely add_virtual_column function
├── test_virtual_column.py # basic tests attached to the test
├── deeper_tests.py # my custom tests written for testing operator precedence
├── README.md # current file
├── task.pdf # task file
├── pyproject.toml # uv-specific project settings
├── .python-version # uv-specific python version
└── uv.lock # uv-specific python package lock files
```
