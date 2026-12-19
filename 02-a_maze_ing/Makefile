PYTHON     := python3
MAIN       := a_maze_ing.py
CONFIG     := config.txt
MYPY_FLAGS := --warn-return-any --warn-unused-ignores \
              --ignore-missing-imports --disallow-untyped-defs \
              --check-untyped-defs

export PYTHONDONTWRITEBYTECODE := 1
export PIP_INDEX_URL := https://pypi.org/simple

.PHONY: install run debug clean lint lint-strict build

install:
	$(PYTHON) -m pip install --upgrade pip
	$(PYTHON) -m pip install flake8 mypy build setuptools wheel

run:
	$(PYTHON) $(MAIN) $(CONFIG)

debug:
	$(PYTHON) -m pdb $(MAIN) $(CONFIG)

clean:
	find . -type d -name __pycache__ -prune -exec rm -rf {} +
	find . -type d -name .mypy_cache -prune -exec rm -rf {} +
	rm -rf build dist *.egg-info

lint:
	flake8 . --exclude=.venv,.mypy_cache
	mypy . $(MYPY_FLAGS) --exclude '(\.venv|\.mypy_cache)'

lint-strict:
	flake8 . --exclude=.venv,.mypy_cache
	mypy . --strict --exclude '(\.venv|\.mypy_cache)'

build: clean
	$(PYTHON) -m build --no-isolation
	cp dist/* .
