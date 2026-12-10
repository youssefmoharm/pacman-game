"""Game rules and ghost AI, with no pygame dependency so they can be unit tested.

``main.py`` handles drawing and input; everything that decides what happens
on a tick lives here.
"""

from __future__ import annotations

import heapq
import random
from collections import deque
from dataclasses import dataclass, field

LAYOUT: tuple[str, ...] = (
    "############################",
    "#............##............#",
    "#.####.#####.##.#####.####.#",
    "#o####.#####.##.#####.####o#",
    "#.####.#####.##.#####.####.#",
    "#..........................#",
    "#.####.##.########.##.####.#",
    "#.####.##.########.##.####.#",
    "#......##....##....##......#",
    "######.##### ## #####.######",
    "######.##### ## #####.######",
    "######.##          ##.######",
    "######.## ###--### ##.######",
    "######.## #      # ##.######",
    "#      ## #      # ##      #",
    "######.## #      # ##.######",
    "######.## ######## ##.######",
    "######.##          ##.######",
    "######.## ######## ##.######",
    "######.## ######## ##.######",
    "#............##............#",
    "#.####.#####.##.#####.####.#",
    "#.####.#####.##.#####.####.#",
    "#o..##................##..o#",
    "###.##.##.########.##.##.###",
    "###.##.##.########.##.##.###",
    "#......##....##....##......#",
    "#.##########.##.##########.#",
    "#.##########.##.##########.#",
    "#..........................#",
    "############################",
)

WALL = "#"
PELLET = "."
POWER_PELLET = "o"
PELLET_POINTS = {PELLET: 10, POWER_PELLET: 50}

DIRECTIONS: dict[str, tuple[int, int]] = {
    "LEFT": (-1, 0),
    "RIGHT": (1, 0),
    "UP": (0, -1),
    "DOWN": (0, 1),
}

PACMAN_START = (13, 23)
# Two chasers start in the corridor above the ghost house, three wanderers inside it.
GHOST_STARTS = [(12, 11), (15, 11), (12, 13), (14, 13), (16, 13)]
CHASERS = {0, 1}

Cell = tuple[int, int]


def heuristic(a: Cell, b: Cell) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def is_open(board: list[str], cell: Cell) -> bool:
    x, y = cell
    return 0 <= y < len(board) and 0 <= x < len(board[y]) and board[y][x] != WALL


def a_star_search(board: list[str], start: Cell, goal: Cell) -> dict[Cell, Cell | None]:
    frontier: list[tuple[int, Cell]] = [(0, start)]
    came_from: dict[Cell, Cell | None] = {start: None}
    cost_so_far = {start: 0}

    while frontier:
        _, current = heapq.heappop(frontier)
        if current == goal:
            break
        x, y = current
        for dx, dy in DIRECTIONS.values():
            nxt = (x + dx, y + dy)
            if not is_open(board, nxt):
                continue
            new_cost = cost_so_far[current] + 1
            if nxt not in cost_so_far or new_cost < cost_so_far[nxt]:
                cost_so_far[nxt] = new_cost
                heapq.heappush(frontier, (new_cost + heuristic(goal, nxt), nxt))
                came_from[nxt] = current
    return came_from


def reconstruct_path(came_from: dict[Cell, Cell | None], start: Cell, goal: Cell) -> list[Cell]:
    """Path from start (exclusive) to goal (inclusive); empty if unreachable."""
    if goal not in came_from:
        return []
    path = []
    current: Cell | None = goal
    while current is not None and current != start:
        path.append(current)
        current = came_from[current]
    path.reverse()
    return path


def find_path(board: list[str], start: Cell, goal: Cell) -> list[Cell]:
    return reconstruct_path(a_star_search(board, start, goal), start, goal)


def reachable_cells(board: list[str], start: Cell) -> set[Cell]:
    seen = {start}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for dx, dy in DIRECTIONS.values():
            nxt = (x + dx, y + dy)
            if nxt not in seen and is_open(board, nxt):
                seen.add(nxt)
                queue.append(nxt)
    return seen


@dataclass
class Game:
    rng: random.Random = field(default_factory=random.Random)
    board: list[str] = field(init=False)
    pacman: Cell = field(init=False)
    direction: str = field(init=False)
    next_direction: str | None = field(init=False)
    ghosts: list[Cell] = field(init=False)
    ghost_paths: list[list[Cell]] = field(init=False)
    score: int = field(init=False)
    state: str = field(init=False)  # "playing" | "lost" | "won"

    def __post_init__(self) -> None:
        self.reset()

    def reset(self) -> None:
        self.board = list(LAYOUT)
        self.pacman = PACMAN_START
        self.direction = "LEFT"
        self.next_direction = None
        self.ghosts = list(GHOST_STARTS)
        self.ghost_paths = [[] for _ in self.ghosts]
        self.score = 0
        self.state = "playing"
        self._open = sorted(reachable_cells(self.board, PACMAN_START))

    # -- input -------------------------------------------------------------
    def turn(self, direction: str) -> None:
        """Queue a turn; it is applied as soon as that way is open."""
        if direction not in DIRECTIONS:
            raise ValueError(f"Unknown direction: {direction}")
        self.next_direction = direction

    # -- rules ---------------------------------------------------------------
    def pellets_left(self) -> int:
        return sum(row.count(PELLET) + row.count(POWER_PELLET) for row in self.board)

    def _step_from(self, cell: Cell, direction: str) -> Cell:
        dx, dy = DIRECTIONS[direction]
        return (cell[0] + dx, cell[1] + dy)

    def _move_pacman(self) -> None:
        if self.next_direction and is_open(self.board, self._step_from(self.pacman, self.next_direction)):
            self.direction, self.next_direction = self.next_direction, None
        target = self._step_from(self.pacman, self.direction)
        if is_open(self.board, target):
            self.pacman = target
        x, y = self.pacman
        cell = self.board[y][x]
        if cell in PELLET_POINTS:
            self.score += PELLET_POINTS[cell]
            self.board[y] = self.board[y][:x] + " " + self.board[y][x + 1 :]

    def _move_ghosts(self) -> None:
        for i, ghost in enumerate(self.ghosts):
            if i in CHASERS:
                path = find_path(self.board, ghost, self.pacman)
                if path:
                    self.ghosts[i] = path[0]
                continue
            if not self.ghost_paths[i]:
                self.ghost_paths[i] = self._wander_path(ghost)
            if self.ghost_paths[i]:
                self.ghosts[i] = self.ghost_paths[i].pop(0)

    def _wander_path(self, ghost: Cell) -> list[Cell]:
        nearby = [c for c in self._open if 0 < heuristic(c, ghost) <= 6]
        if not nearby:
            return []
        return find_path(self.board, ghost, self.rng.choice(nearby))

    def step(self) -> str:
        """Advance one tick and return the game state."""
        if self.state != "playing":
            return self.state
        before_pacman = self.pacman
        before_ghosts = list(self.ghosts)

        self._move_pacman()
        if self.pacman in self.ghosts:
            self.state = "lost"
            return self.state

        self._move_ghosts()
        for old, new in zip(before_ghosts, self.ghosts):
            # Same cell, or Pac-Man and a ghost swapped cells (passed through each other).
            if new == self.pacman or (new == before_pacman and old == self.pacman):
                self.state = "lost"
                return self.state

        if self.pellets_left() == 0:
            self.state = "won"
        return self.state
