# Python Module 09

A set of Python exercises focused on validating structured data with Pydantic and checking the code with mypy.

## Exercises

- `ex0/space_station.py` — validates a space station model with constraints on crew size, power, oxygen, and maintenance date.
- `ex1/alien_contact.py` — validates alien contact reports with enum-based contact types and cross-field validation rules.
- `ex2/space_crew.py` — validates crew members and nested mission data with safety rules for crew leadership and mission duration.

## Requirements

- Python 3.10+
- Pydantic 2
- mypy

## Setup

From the project root, create and activate a virtual environment:

```bash
python3 -m venv .venv
```
```bash
source .venv/bin/activate
```

### Install the required packages: *Pydantic & Mypy*

```bash
python3 -m pip install --index-url https://pypi.org/simple pydantic mypy
```

## Flake8 tests & Type checking

```bash
flake8
```

Run mypy from the active virtual environment:

```bash
python3 -m mypy ex0 ex1 ex2
```

This ensures mypy uses the same environment as the installed Pydantic package.

## Run the scripts

```bash
python ex0/space_station.py
```
```bash
python ex1/alien_contact.py
```
```bash
python ex2/space_crew.py
```

Each script demonstrates:
- a valid example
- one intentionally invalid example
- a readable validation error output



## Deactivate the virtual environment

```bash
deactivate
```