"""Maze generation module providing the reusable MazeGenerator class."""

import random
from collections import deque
from typing import Optional

Cell = tuple[int, int]  # (x, y)

N, E, S, W = 1, 2, 4, 8
DX = {N: 0, E: 1, S: 0, W: -1}
DY = {N: -1, E: 0, S: 1, W: 0}
OPPOSITE = {N: S, E: W, S: N, W: E}
LETTER = {N: "N", E: "E", S: "S", W: "W"}

# The centered "42" pattern uses X for enclosed cells.
FOUR = [
    "X.X",
    "X.X",
    "XXX",
    "..X",
    "..X",
]
TWO = [
    "XXX",
    "..X",
    "XXX",
    "X..",
    "XXX",
]


class MazeGenerator:
    """Generates perfect or non-perfect mazes with customizable parameters."""

    def __init__(
        self,
        width: int,
        height: int,
        entry: Cell,
        exit_: Cell,
        seed: Optional[str] = None,
        perfect: bool = True,
    ) -> None:
        """Initialize the maze generator.

        Args:
            width: Maze width in cells.
            height: Maze height in cells.
            entry: (x, y) coordinates of the entrance.
            exit_: (x, y) coordinates of the exit.
            seed: Optional random generator seed for reproducibility.
            perfect: Whether each pair of cells should have a unique path.
        """
        self.width = width
        self.height = height
        self.entry = entry
        self.exit = exit_
        self.perfect = perfect
        self.seed: str = (
            seed if seed is not None else "".join(random.choices("NESW", k=16))
        )
        self._rng = random.Random(self.seed)
        self.grid: list[list[int]] = []
        self.pattern: set[Cell] = set()
        self.pattern_fits = True
        self._visited: set[Cell] = set()
        if width <= 0 or height <= 0:
            raise ValueError("width and height must be positive integers")
        if not perfect and (width - 1) * (height - 1) < 2:
            raise ValueError(
                "maze dimensions must allow at least two independent loops"
            )
        if not (0 <= entry[0] < width and 0 <= entry[1] < height):
            raise ValueError("entry is outside maze bounds")
        if not (0 <= exit_[0] < width and 0 <= exit_[1] < height):
            raise ValueError("exit is outside maze bounds")
        if entry == exit_:
            raise ValueError("entry and exit must be distinct")
        if not perfect and (width < 2 or height < 2):
            raise ValueError(
                "width and height must both be at least 2 "
                "for a non-perfect maze"
            )

    def solve(self) -> str:
        """Find the shortest path from entry to exit using BFS.

        Returns:
            A string containing directions ('N', 'E', 'S', 'W'),
            or an empty string if no valid path exists.
        """
        came_from: dict[Cell, tuple[Cell, str]] = {}
        seen: set[Cell] = {self.entry}
        queue: deque[Cell] = deque([self.entry])

        while queue:
            x, y = queue.popleft()
            if (x, y) == self.exit:
                break
            for d in (N, E, S, W):
                if self.grid[y][x] & d:
                    continue
                nxt = (x + DX[d], y + DY[d])
                if nxt in seen:
                    continue
                seen.add(nxt)
                came_from[nxt] = ((x, y), LETTER[d])
                queue.append(nxt)

        if self.exit not in seen:
            return ""

        moves: list[str] = []
        cell = self.exit
        while cell != self.entry:
            cell, letter = came_from[cell]
            moves.append(letter)
        return "".join(reversed(moves))

    def _unvisited_neighbours(
        self, x: int, y: int
    ) -> list[tuple[int, Cell]]:
        """Find all orthogonally adjacent cells not yet visited during DFS.

        Args:
            x: Current cell X coordinate.
            y: Current cell Y coordinate.

        Returns:
            A list of tuples with direction flag and neighbor coordinate.
        """
        found: list[tuple[int, Cell]] = []
        for d in (N, E, S, W):
            nx, ny = x + DX[d], y + DY[d]
            if (
                0 <= nx < self.width
                and 0 <= ny < self.height
                and (nx, ny) not in self._visited
            ):
                found.append((d, (nx, ny)))
        return found

    def _carve(self, x: int, y: int, d: int) -> None:
        """Carve an open passage between (x, y) \
        and its neighbour in direction d.

        Args:
            x: Cell X coordinate.
            y: Cell Y coordinate.
            d: Direction bit (N, E, S, or W).
        """
        nx, ny = x + DX[d], y + DY[d]
        self.grid[y][x] &= ~d
        self.grid[ny][nx] &= ~OPPOSITE[d]

    def _place_pattern(self) -> None:
        """Place the fully enclosed '42' pattern in the maze center."""
        self.pattern = set()
        self.pattern_fits = True
        if self.width < 9 or self.height < 7:
            self.pattern_fits = False
            return
        shape = {
            (col, row)
            for row in range(5)
            for col, cell in enumerate(FOUR[row] + "." + TWO[row])
            if cell == "X"
        }
        reserved = {self.entry, self.exit}
        if not self.perfect:
            reserved.add((self.width // 2, self.height // 2))
        target = ((self.width - 7) // 2, (self.height - 5) // 2)
        origins = (
            (ox, oy)
            for oy in range(self.height - 4)
            for ox in range(self.width - 6)
        )
        ox, oy = min(
            origins,
            key=lambda origin: (
                sum(
                    (origin[0] + dx, origin[1] + dy) in reserved
                    for dx, dy in shape
                ),
                (origin[0] - target[0]) ** 2
                + (origin[1] - target[1]) ** 2,
                origin,
            ),
        )
        self.pattern = {
            (ox + dx, oy + dy)
            for dx, dy in shape
            if (ox + dx, oy + dy) not in reserved
        }

    def generate(self) -> None:
        """Generate a maze using iterative depth-first search."""
        self.grid = [[0xF] * self.width for _ in range(self.height)]
        self._place_pattern()
        self._visited = set(self.pattern)
        self._visited.add(self.entry)
        stack: list[Cell] = [self.entry]
        while stack:
            x, y = stack[-1]
            options = self._unvisited_neighbours(x, y)
            if options:
                d, (nx, ny) = self._rng.choice(options)
                self._carve(x, y, d)
                self._visited.add((nx, ny))
                stack.append((nx, ny))
            else:
                stack.pop()
        if not self.perfect:
            self._braid()

    def _is_dead_end(self, x: int, y: int) -> bool:
        if (x, y) in self.pattern:
            return False
        return sum(bool(self.grid[y][x] & d) for d in (N, E, S, W)) == 3

    def _block_is_open(self, ox: int, oy: int) -> bool:
        for dy in range(3):
            for dx in range(3):
                cell = self.grid[oy + dy][ox + dx]
                if dx < 2 and cell & E:
                    return False
                if dy < 2 and cell & S:
                    return False
        return True

    def _would_make_3x3(self, x: int, y: int) -> bool:
        for oy in range(max(0, y - 2), min(y, self.height - 3) + 1):
            for ox in range(max(0, x - 2), min(x, self.width - 3) + 1):
                if self._block_is_open(ox, oy):
                    return True
        return False

    def _can_open(self, x: int, y: int, direction: int) -> bool:
        nx, ny = x + DX[direction], y + DY[direction]
        if not (0 <= nx < self.width and 0 <= ny < self.height):
            return False
        if (x, y) in self.pattern or (nx, ny) in self.pattern:
            return False
        if not self.grid[y][x] & direction:
            return False
        self._carve(x, y, direction)
        creates_open_area = (
            self._would_make_3x3(x, y) or self._would_make_3x3(nx, ny)
        )
        self.grid[y][x] |= direction
        self.grid[ny][nx] |= OPPOSITE[direction]
        return not creates_open_area

    def _open_wall(self, x: int, y: int) -> bool:
        options = [
            d for d in (N, E, S, W) if self._can_open(x, y, d)
        ]
        if not options:
            return False
        dead_end_twins = [
            d
            for d in options
            if self._is_dead_end(x + DX[d], y + DY[d])
        ]
        direction = self._rng.choice(dead_end_twins or options)
        self._carve(x, y, direction)
        return True

    def _loops(self) -> int:
        cells = self.width * self.height - len(self.pattern)
        edges = 0
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in self.pattern:
                    continue
                if (
                    x + 1 < self.width
                    and (x + 1, y) not in self.pattern
                    and not self.grid[y][x] & E
                ):
                    edges += 1
                if (
                    y + 1 < self.height
                    and (x, y + 1) not in self.pattern
                    and not self.grid[y][x] & S
                ):
                    edges += 1
        return edges - cells + 1

    def _braid(self) -> None:
        cells = [
            (x, y)
            for y in range(self.height)
            for x in range(self.width)
            if (x, y) not in self.pattern
        ]
        self._rng.shuffle(cells)
        for x, y in cells:
            if self._is_dead_end(x, y):
                self._open_wall(x, y)

        while self._loops() < 2:
            options = [
                (x, y, d)
                for y in range(self.height)
                for x in range(self.width)
                for d in (E, S)
                if self._can_open(x, y, d)
            ]
            if not options:
                raise ValueError(
                    "cannot create two independent loops with this maze layout"
                )
            self._carve(*self._rng.choice(options))
