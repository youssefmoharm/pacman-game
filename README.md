# Pac-Man with A* ghosts

[![CI](https://github.com/youssefmoharm/pacman-game/actions/workflows/ci.yml/badge.svg)](https://github.com/youssefmoharm/pacman-game/actions/workflows/ci.yml)

A Python/pygame maze game built to practise search algorithms. Two ghosts chase the player with **A\* search** (Manhattan heuristic), recomputed every tick. The other three wander to random nearby cells, also by A\*.

![Screenshot](docs/screenshot.png)

## Run it

```bash
pip install -r requirements.txt
python main.py
```

Arrow keys or WASD to move. Turns are buffered, so you can press a direction just before a corner. Eat every pellet to win (small = 10 points, large = 50). **R** restarts and **Q** quits on the end screen.

## How it is organised

| File | What it does |
|---|---|
| `game_logic.py` | Board, movement, scoring, collisions and ghost AI (A*, BFS reachability). No pygame, so it is unit tested. |
| `main.py` | pygame drawing, keyboard input and the main loop. |
| `tests/` | 17 pytest tests: pathfinding, walls, scoring, collisions, win/reset, long random games, headless rendering. |

```bash
pip install -r requirements-dev.txt
pytest -q
```

## Algorithm notes

- `a_star_search` expands cells in order of `g + h`, where `g` is steps so far and `h` is Manhattan distance. On a 4-connected grid with unit costs Manhattan distance never overestimates, so the path is shortest.
- `reconstruct_path` walks `came_from` back from the goal and returns an empty list when the goal was never reached (the original version raised `KeyError`).
- `reachable_cells` is a breadth-first flood fill used to pick wander targets the ghost can actually reach.

## Fixes in this version

- Three of the five ghosts started inside walls. All now start in the ghost house or the corridor above it.
- Row 14 was one character wider than the rest of the board.
- Pac-Man and a ghost could pass through each other when they swapped cells. That now counts as a collision.
- Restarting kept the ghosts where they were, which could end the new game instantly. Reset now restores everything.
- Winning only printed to the terminal. There is now an end screen for both outcomes.
- Images load relative to the script, so `python path/to/main.py` works from any folder, with a fallback if an image is missing.
