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

        ox = (self.width - 7) // 2
        oy = (self.height - 5) // 2
        for row in range(5):
            for col, cell in enumerate(FOUR[row] + "." + TWO[row]):
                if cell == "X":
                    self.pattern.add((ox + col, oy + row))
        if self.entry in self.pattern or self.exit in self.pattern:
            self.pattern = set()
            self.pattern_fits = False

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
            self._add_loop()

    def _add_loop(self) -> None:
        """Open one extra passage so the generated maze is non-perfect."""
        candidates: list[tuple[int, int, int]] = []
        for y in range(self.height):
            for x in range(self.width):
                if (x, y) in self.pattern:
                    continue
                for direction in (E, S):
                    nx, ny = x + DX[direction], y + DY[direction]
                    if (
                        nx < self.width
                        and ny < self.height
                        and (nx, ny) not in self.pattern
                        and self.grid[y][x] & direction
                    ):
                        candidates.append((x, y, direction))
        if not candidates:
            raise ValueError(
                "cannot create a non-perfect maze with these dimensions"
            )
        self._carve(*self._rng.choice(candidates))
