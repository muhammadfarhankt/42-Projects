*This project has been created as part of the 42 curriculum by fcholakk, mfarhan.*

# A-Maze-ing

## Description

A-Maze-ing is a Python application that generates and displays 2D mazes,
calculates the shortest route between an entry and an exit, and writes the
maze and route to a file. The configuration selects a perfect maze or a
connected Pac-Man-style board. On grids at least 9 cells wide and 7 cells high,
a centered "42" pattern is drawn while keeping the entry, exit, and non-perfect
maze centre traversable.

## Project structure

```text
.
├── LICENSE.md
├── Makefile
├── README.md
├── a_maze_ing.py
├── config.txt
├── maze_render/
│   ├── __init__.py
│   └── renderer.py
├── mazegen/
│   ├── __init__.py
│   └── generator.py
├── mazegen-1.0.0-py3-none-any.whl
├── mazegen-1.0.0.tar.gz
├── parsing/
│   ├── __init__.py
│   └── parser.py
└── pyproject.toml
```

## Instructions

### Requirements and installation

The project requires Python 3.10 or later. Set up a virtual environment and
install the build and linting tools:

```bash
python3 -m venv .venv
source .venv/bin/activate
make install
```

### Run the application

```bash
make run
# or:
python3 a_maze_ing.py config.txt
```

The terminal menu provides these controls:

- `1`: Generate and save another maze.
- `2`: Show or hide the shortest path.
- `3`: Cycle through the available maze wall colours.
- `4`: Quit.

The terminal display distinguishes the walls, entry, exit, solution path, and
centered "42" pattern.

### Build the reusable package

Build the `mazegen` package as a wheel and source archive:

```bash
make build
```

The files `mazegen-1.0.0-py3-none-any.whl` and `mazegen-1.0.0.tar.gz` are
created in the project root. The needed package metadata and build
configuration are in `pyproject.toml`.

### Lint and cleanup

```bash
make lint
make lint-strict
make clean
```

## Configuration file format

The configuration is a text file with one uppercase `KEY=VALUE` pair per
line. Blank lines and lines beginning with `#` are ignored. Whitespace around
keys and values is ignored.

This section documents the complete structure and format of your config file.

| Key | Requirement | Format and meaning |
| --- | --- | --- |
| `WIDTH` | Required | Positive integer maze width in cells |
| `HEIGHT` | Required | Positive integer maze height in cells |
| `ENTRY` | Required | `x,y` coordinates inside the maze |
| `EXIT` | Required | `x,y` coordinates inside the maze, distinct from `ENTRY` |
| `OUTPUT_FILE` | Required | Destination file for the maze and solution |
| `PERFECT` | Required | Boolean: `True` makes a perfect maze; `False` makes a connected board with at least two independent loops and few dead ends. Values are case-insensitive. |
| `SEED` | Optional | String seed for repeatable generation; omitted or empty selects a random seed |

For `PERFECT=False`, the dimensions must allow at least two independent loops.
The default configuration selects this mode. Example of the complete
configuration format:

```ini
# Maze dimensions in cells
WIDTH=15
HEIGHT=20

# Entry and exit coordinates (x,y)
ENTRY=0,0
EXIT=14,19

# Output file
OUTPUT_FILE=maze.txt

# Optional random-generation seed
SEED=

# True: unique paths; False: connected board with multiple routes
PERFECT=False
```

## Output file format

The output file contains one hexadecimal digit (`0`-`F`) per cell, one row per
line. Each bit indicates a closed wall:

- Bit 0 (`1`): North wall
- Bit 1 (`2`): East wall
- Bit 2 (`4`): South wall
- Bit 3 (`8`): West wall

After the grid, the file contains a blank line, the entry coordinates, the
exit coordinates, and the shortest path as a sequence of `N`, `E`, `S`, and
`W` directions.

## Maze generation algorithm

The maze generation algorithm you chose is iterative depth-first search (DFS)
with an explicit stack to carve a spanning tree. With `PERFECT=True`, the
resulting maze has one unique path between every pair of traversable cells.
With `PERFECT=False`, braiding opens dead ends and adds passages until there
are at least two independent loops. Candidate passages are rejected if they
would create a 3x3 open area; a small number of dead ends may remain. The
four corners and the centre remain traversable. The enclosed "42" cells are
excluded from the traversable maze.

A breadth-first search (BFS) calculates the shortest route between the entry
and exit.

### Why you chose this algorithm

Iterative DFS produces a connected maze with a unique route while avoiding
Python recursion-depth limits on large grids. Opening an extra passage is a
simple starting point for the non-perfect mode; braiding then reduces dead
ends and guarantees multiple independent routes. The 3x3 check preserves
narrow corridors. BFS explores cells in increasing distance from the entry,
so the first route it finds to the exit is shortest.

## Reusable code

This section explains what part of your code is reusable, and how. The
`mazegen` Python package contains the maze-generation and solving class,
separate from configuration parsing and terminal rendering. It can be
installed from the generated wheel. The project is released under the MIT
License; see `LICENSE.md`:

```bash
python3 -m pip install mazegen-1.0.0-py3-none-any.whl
```

Example:

```python
from mazegen import MazeGenerator

generator = MazeGenerator(
    width=15,
    height=20,
    entry=(0, 0),
    exit_=(14, 19),
    seed="example",
    perfect=True,
)
generator.generate()

print("Maze dimensions:", len(generator.grid[0]), "x", len(generator.grid))
print("Cell wall bitmask:", hex(generator.grid[0][0]))
print("Shortest path:", generator.solve())
```

`generator.grid` is a 2D list of integer wall bitmasks, and `generator.solve()`
returns the shortest route as direction letters.

## Team and project management

### Roles of each team member

- **fcholakk**: Configuration parsing and validation, command-line entry
  point, output-file writing, package setup, and Makefile.
- **mfarhan**: Maze generation, perfect and braided board modes, the centered
  "42" pattern, shortest-path solver, and terminal rendering.

### Anticipated planning and how it evolved

- **Phase 1**: Configuration format, validation, and hexadecimal wall encoding.
- **Phase 2**: Iterative DFS generation, BFS solving, and centered "42" pattern.
- **Phase 3**: `PERFECT` configuration, dead-end braiding, and multiple loops
  for the non-perfect board.
- **Phase 4**: Terminal rendering and reusable `mazegen` package build.

The non-perfect mode builds on the same connected DFS maze, then opens valid
passages to reduce dead ends and guarantee at least two loops without creating
3x3 open areas.

### What worked well and what could be improved

Separating `mazegen`, `parsing`, and `maze_render` keeps the reusable
generation code independent of the command-line interface. A future
improvement would be an automated test suite covering config errors, edge
dimensions, seed reproducibility, and path/loop properties.

### Tools

Git, Python 3.10+, `build`, `setuptools`, `wheel`, `flake8`, and `mypy`.

## Resources

- Jamis Buck, *Mazes for Programmers* (maze-generation algorithms).
- Python documentation for `random`, `collections.deque`, and type hints.
- Python Packaging User Guide and setuptools documentation.
- PEP 257 (docstrings) and PEP 484 (type hints).
- **AI usage**: AI was used as a technical sounding board for maze-generation
  and shortest-path approaches, reviewing configuration and documentation
  changes, and suggesting focused checks for perfect/non-perfect maze
  behavior. The generated changes were reviewed against the project
  requirements and tested by the team.
