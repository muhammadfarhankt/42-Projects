*This project has been created as part of the 42 curriculum by fcholakk, mfarhan.*

## Description

**A-Maze-ing** is a Python application designed to generate, analyze, solve, and visually render 2D mazes in the terminal. The project supports two primary generation modes:

1. **Perfect Maze (`PERFECT=True`)**: Generates a standard labyrinth with a unique path between any two points (spanning tree, zero loops).
2. **Pac-Man Style Board (`PERFECT=False`)**: A fully connected, playable board featuring multiple independent loops (`edges - vertices + 1 >= 2`) and braided corridors that eliminate dead-ends.

The generator embeds a solid `"42"` pattern formed by fully enclosed cells in the center of the grid whenever the maze dimensions allow it (at least `9x7`) and neither `ENTRY` nor `EXIT` overlaps the pattern.

---

## Project Structure

```text
.
├── .gitignore
├── Makefile
├── pyproject.toml
├── README.md
├── LICENSE.md
├── config.txt
├── a_maze_ing.py
├── mazegen-1.0.0-py3-none-any.whl
├── mazegen-1.0.0.tar.gz
├── mazegen/
│   ├── __init__.py
│   └── generator.py
├── parsing/
│   ├── __init__.py
│   └── parser.py
└── maze_render/
    ├── __init__.py
    └── renderer.py
```

---

## Instructions

### Dependencies & Virtual Environment Setup

The project requires **Python 3.10+** and uses a local virtual environment (`.venv`) to install dependencies (`pydantic`, `mypy`, `flake8`, `build`, `setuptools`, `wheel`) directly from PyPI.

From the project root, create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the required packages (`pydantic`, `mypy`, and build/linting tools):

```bash
python3 -m pip install --index-url https://pypi.org/simple pydantic mypy flake8 build setuptools wheel
# or via Makefile (inside activated .venv):
make install
```

### Running the Program

Execute the main script with a configuration file:

```bash
make run
# or directly:
python3 a_maze_ing.py config.txt
```

### Interactive Controls

Once launched, the terminal renders the maze and provides an interactive menu:

- `1`: Re-generate a new maze with the current settings.
- `2`: Toggle show/hide for the shortest solution path (with step-by-step animation).
- `3`: Rotate wall colors (ANSI 256-color palette).
- `4`: Rotate path colors (ANSI 256-color palette).
- `5`: Quit the application.

### Verification, Linting & Cleanup

```bash
make lint         # Runs flake8 and mandatory mypy checks (excluding .venv and .mypy_cache)
make lint-strict  # Runs flake8 and mypy --strict (excluding .venv and .mypy_cache)
make clean        # Removes build artifacts, dist/, and Python caches
```

### Building the Reusable Package

```bash
make build        # Builds wheel/sdist without isolation and copies mazegen-*.whl / .tar.gz to project root
```

---

## Configuration File Format

Below is the **complete structure and format of your config file** (`config.txt`):

### Syntax & Structure Rules

- **Format:** Plain-text file containing one `KEY=VALUE` pair per line.
- **Comments:** Lines starting with `#` are treated as comments and are ignored.
- **Whitespace:** Empty lines and leading/trailing whitespace around keys and values are ignored.
- **Key Casing & Order:** Keys must be uppercase (`WIDTH`, `HEIGHT`, `ENTRY`, `EXIT`, `OUTPUT_FILE`, `PERFECT`, `SEED`). Keys may appear in any order, though duplicate keys are rejected.
- **Validation:** Missing mandatory keys, unknown keys, malformed lines without `=`, non-integer dimensions, out-of-bounds coordinates, or `ENTRY == EXIT` raise a validation error and exit cleanly with a clear error message.

### Configuration Keys (Mandatory & Optional)

| Key | Requirement | Type / Format | Description & Constraints | Example |
| :--- | :--- | :--- | :--- | :--- |
| `WIDTH` | **Mandatory** | Positive Integer (`int > 0`) | Maze width in number of cells | `WIDTH=20` |
| `HEIGHT` | **Mandatory** | Positive Integer (`int > 0`) | Maze height in number of cells | `HEIGHT=15` |
| `ENTRY` | **Mandatory** | `x,y` (`0 <= x < WIDTH`, `0 <= y < HEIGHT`) | Entry cell coordinates inside maze bounds | `ENTRY=0,0` |
| `EXIT` | **Mandatory** | `x,y` (`0 <= x < WIDTH`, `0 <= y < HEIGHT`) | Exit cell coordinates inside maze bounds (`EXIT != ENTRY`) | `EXIT=19,14` |
| `OUTPUT_FILE` | **Mandatory** | String (file path) | Destination filename where the hexadecimal maze grid and shortest path are saved | `OUTPUT_FILE=maze.txt` |
| `PERFECT` | **Mandatory** | Boolean (`True` / `False`) | `True` creates a perfect maze (single unique path, no loops); `False` creates a Pac-Man style board with loops and no dead-ends | `PERFECT=True` |
| `SEED` | **Optional** | String or empty | Seed for reproducible random generation; if omitted or empty (`SEED=`), a random seed is generated automatically | `SEED=42` |

### Complete `config.txt` Structure Example

```ini
# Maze dimensions (number of cells)
WIDTH=15
HEIGHT=20

# Entry and Exit coordinates (x,y)
ENTRY=0,0
EXIT=14,19

# Output filename
OUTPUT_FILE=maze.txt

# Optional RNG seed (leave empty for a random seed)
SEED=

# Is the maze perfect? (True = single path, False = Pac-Man style with loops)
PERFECT=False
```

---

## Output File Format

The generated maze is exported to `OUTPUT_FILE` using one hexadecimal digit per cell (`0`–`F`), where each bit encodes a closed wall (`1` = closed, `0` = open):

- **Bit 0 (`1`)**: North wall
- **Bit 1 (`2`)**: East wall
- **Bit 2 (`4`)**: South wall
- **Bit 3 (`8`)**: West wall

Cells are written row by row (one row per line), followed by an empty line and three metadata lines:

1. Entry coordinates (`x,y`)
2. Exit coordinates (`x,y`)
3. Shortest valid path from entry to exit encoded with `N`, `E`, `S`, `W`

---

## Generation Algorithm & Technical Choices

### The Maze Generation Algorithm You Chose

We implemented an **Iterative Recursive Backtracker (Depth-First Search / DFS)** using an explicit stack for base maze generation, paired with a dead-end braiding post-processor (`_braid()`) when `PERFECT=False` and a **Breadth-First Search (BFS)** solver (`MazeGenerator.solve()`) for shortest-path calculation.

### Why You Chose This Algorithm

- **Long, winding corridors:** Iterative DFS produces organic passages with a low branching factor that look and play like classic labyrinths.
- **No recursion limit issues:** Using an explicit stack instead of call-stack recursion prevents Python `RecursionError` crashes on large grids.
- **Controlled braiding (`PERFECT=False`):** After generating the spanning tree, `_braid()` opens dead-ends (cells with 3 closed walls) to create at least two independent loops (`_loops() >= 2`) while `_would_make_3x3()` ensures no `3x3` open area is ever formed.
- **Guaranteed shortest path:** BFS explores uniformly by distance, guaranteeing a valid shortest path between `ENTRY` and `EXIT`.

---

## Code Reusability: `mazegen` Module

### What Part of Your Code Is Reusable, and How

The entire core maze generation and solving engine is isolated inside the standalone `mazegen` package (`mazegen/generator.py` and `mazegen/__init__.py`), completely decoupled from CLI parsing (`parsing/`) and terminal rendering (`maze_render/`). It is packaged via `pyproject.toml` into `mazegen-1.0.0-py3-none-any.whl` and `mazegen-1.0.0.tar.gz` at the repository root so any external Python project can install it with `pip` and import `MazeGenerator` directly.

### Installation

```bash
pip install mazegen-1.0.0-py3-none-any.whl
```

### Usage Example

```python
from mazegen import MazeGenerator

# 1. Instantiate generator (width, height, entry, exit_, perfect, seed)
gen = MazeGenerator(
    width=20,
    height=15,
    entry=(0, 0),
    exit_=(19, 14),
    perfect=False,
    seed="my_custom_seed",
)

# 2. Generate the maze (optional on_step callback supported)
gen.generate()

# 3. Access generated structure
# gen.grid is a 2D list of bitmasked integers (North=1, East=2, South=4, West=8)
print("Grid dimensions:", len(gen.grid[0]), "x", len(gen.grid))
print("Top-left cell wall bitmask:", hex(gen.grid[0][0]))
print("42 pattern cells:", gen.pattern)

# 4. Access shortest solution
path_letters = gen.solve()  # e.g., "EESSEEN..."
print("Solution path:", path_letters)
```

---

## Team & Project Management

### Roles of Each Team Member

- **fcholakk**: Configuration file parser and validation (`parsing/parser.py`), CLI entry point and output export (`a_maze_ing.py`), packaging setup (`pyproject.toml`, wheel/sdist build), and `Makefile`.
- **mfarhan**: Core maze generator module (`mazegen/generator.py`), iterative DFS, `"42"` pattern placement, `3x3` open-space safeguard, dead-end braiding, BFS solver, and terminal rendering/animations (`maze_render/renderer.py`).

### Anticipated Planning and How It Evolved

- **Phase 1**: Configuration parser, parameter validation, and hexadecimal bitmask representation.
- **Phase 2**: Iterative DFS maze generation, BFS shortest-path solver, and `"42"` center pattern embedding.
- **Phase 3**: Pac-Man mode braiding (`PERFECT=False`) with cycle verification and `3x3` open-room prevention.
- **Phase 4**: ANSI terminal renderer, real-time generation/path animations, color rotation, and standalone `mazegen` packaging.
- **Evolution**: Initial braiding occasionally produced `3x3` open rooms, which led to adding the `_would_make_3x3()` geometric validator before opening any wall, as well as step-hook callbacks (`on_step`) to decouple animation from the reusable `mazegen` package.

### What Worked Well and What Could Be Improved

- **What worked well**: Separating `parsing`, `mazegen`, and `maze_render` allowed clean packaging of `mazegen` without terminal-rendering dependencies and straightforward verification using `maze_analyzer.py`.
- **What could be improved**: Adding an automated `pytest` test suite covering edge-case grid sizes, seed reproducibility, and malformed configuration files.
- **Tools used**: `Git`, `Python 3.10+`, `pydantic`, `flake8`, `mypy`, `build`.

---

## Resources & AI Usage

- **References**:
  - *Jamis Buck — "Mazes for Programmers"* (DFS recursive backtracker, braid mazes, and cycle properties).
  - Python Documentation: `random`, `collections.deque`, `typing`, `pyproject.toml` / `setuptools` packaging guides.
  - Pydantic Documentation (`pydantic.BaseModel`, field validation).
  - PEP 257 (Docstring Conventions) and PEP 484 (Type Hints).
- **AI Usage**:
  - Used as a technical sounding board to discuss dead-end braiding strategies without forming `3x3` open blocks and to structure the `on_step` hook pattern.
  - Assisted in selecting ANSI 256-color palette codes and reviewing PEP 257 docstring and type-hint consistency across modules. All code was written, reviewed, and verified against `maze_analyzer.py` by the team.