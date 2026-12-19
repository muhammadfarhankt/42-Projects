# A-Maze-ing

A-Maze-ing is a Python terminal application that generates perfect 2D mazes,
displays them, and finds the shortest path between the configured entry and
exit. On grids at least 9 cells wide and 7 cells high, it also displays a
centered, enclosed “42” pattern when the entry and exit do not overlap it.

## Requirements and setup

The project requires Python 3.10 or later. To install the build and linting
tools in a local virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
make install
```

## Run

```bash
make run
# or:
python3 a_maze_ing.py config.txt
```

While the application is running:

- `1`: Generate and save another maze.
- `2`: Show or hide the shortest path.
- `3`: Quit.

## Configuration

The configuration file contains one `KEY=VALUE` pair per line. Blank lines and
lines beginning with `#` are ignored. Keys and values may have surrounding
whitespace.

| Key | Requirement | Format |
| --- | --- | --- |
| `WIDTH` | Required | Positive integer number of cells |
| `HEIGHT` | Required | Positive integer number of cells |
| `ENTRY` | Required | `x,y` coordinates inside the maze |
| `EXIT` | Required | `x,y` coordinates inside the maze, distinct from `ENTRY` |
| `OUTPUT_FILE` | Required | Destination file for the generated maze |
| `PERFECT` | Required | `True` for a unique path between cells; `False` to add a loop |
| `SEED` | Optional | String used for repeatable generation; empty or omitted selects a random seed |

Example:

```ini
WIDTH=15
HEIGHT=20
ENTRY=0,0
EXIT=14,19
OUTPUT_FILE=maze.txt
SEED=
PERFECT=True
```

## Output format

The output file contains one hexadecimal digit per cell, one row per line.
Each digit encodes the cell's closed walls:

- Bit 0 (`1`): North
- Bit 1 (`2`): East
- Bit 2 (`4`): South
- Bit 3 (`8`): West

After the grid, the file contains a blank line, the entry coordinates, the exit
coordinates, and the shortest path as a sequence of `N`, `E`, `S`, and `W`
directions.

## Implementation

The generator uses iterative depth-first search with an explicit stack. With
`PERFECT=True`, every non-pattern cell is reachable and there is exactly one
path between any two reachable cells. With `PERFECT=False`, one additional
passage creates a loop and multiple possible paths. Pattern cells are enclosed
and excluded from the maze. A breadth-first search finds the shortest path
from entry to exit. The `mazegen` module contains the generator, while
`parsing` handles configuration and `maze_render` handles terminal display.

## Build the reusable package

The reusable `mazegen` module can be built as a wheel and source archive:

```bash
make build
```

This creates `mazegen-1.0.0-py3-none-any.whl` and `mazegen-1.0.0.tar.gz` in
the project root.

## Development

```bash
make lint
make lint-strict
make clean
```
