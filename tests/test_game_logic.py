import random
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from game_logic import (  # noqa: E402
    GHOST_STARTS, LAYOUT, PACMAN_START, Game, find_path, is_open, reachable_cells,
)


def test_board_is_rectangular():
    assert len({len(r) for r in LAYOUT}) == 1


def test_start_positions_are_open_and_connected():
    reach = reachable_cells(list(LAYOUT), PACMAN_START)
    assert is_open(list(LAYOUT), PACMAN_START)
    for g in GHOST_STARTS:
        assert is_open(list(LAYOUT), g), f"ghost starts inside a wall at {g}"
        assert g in reach


def test_every_pellet_is_reachable():
    reach = reachable_cells(list(LAYOUT), PACMAN_START)
    for y, row in enumerate(LAYOUT):
        for x, c in enumerate(row):
            if c in ".o":
                assert (x, y) in reach


def test_find_path_is_shortest_and_avoids_walls():
    board = list(LAYOUT)
    path = find_path(board, (1, 1), (6, 1))
    assert path == [(2, 1), (3, 1), (4, 1), (5, 1), (6, 1)]
    long = find_path(board, (1, 1), (26, 29))
    assert all(is_open(board, c) for c in long)
    assert len(long) == abs(26 - 1) + abs(29 - 1)  # open corridors -> Manhattan distance


def test_unreachable_goal_returns_empty_instead_of_crashing():
    assert find_path(list(LAYOUT), (1, 1), (0, 0)) == []
    assert find_path(list(LAYOUT), (1, 1), (1, 1)) == []


def _no_ghosts(game):
    game.ghosts = [(1, 29)] * 0
    game.ghost_paths = []


def test_eating_pellets_scores_and_clears_cell():
    g = Game(rng=random.Random(0))
    _no_ghosts(g)
    before = g.pellets_left()
    g.step()  # moves left from (13,23) onto a pellet
    assert g.pacman == (12, 23)
    assert g.score == 10
    assert g.pellets_left() == before - 1
    assert g.board[23][12] == " "


def test_walls_block_movement():
    g = Game()
    _no_ghosts(g)
    g.pacman, g.direction = (1, 1), "UP"
    g.step()
    assert g.pacman == (1, 1)


def test_queued_turn_applies_when_opening_appears():
    g = Game()
    _no_ghosts(g)
    g.pacman, g.direction = (2, 5), "LEFT"
    g.turn("UP")
    g.step()  # (2,4) is a wall, so keep going left
    assert g.pacman == (1, 5)
    g.step()  # now UP is open
    assert g.pacman == (1, 4) and g.direction == "UP"


def test_invalid_direction():
    with pytest.raises(ValueError):
        Game().turn("SIDEWAYS")


def test_power_pellet_worth_50():
    g = Game()
    _no_ghosts(g)
    g.pacman, g.direction = (1, 2), "DOWN"
    g.step()
    assert g.pacman == (1, 3) and g.score == 50


def test_collision_when_ghost_moves_onto_pacman():
    g = Game()
    g.ghosts, g.ghost_paths = [(4, 1)], [[]]
    g.pacman, g.direction = (1, 1), "UP"  # pacman stuck against wall
    states = [g.step() for _ in range(5)]
    assert states[-1] == "lost"


def test_swap_through_each_other_counts_as_collision():
    g = Game()
    g.pacman, g.direction = (5, 1), "RIGHT"
    g.ghosts, g.ghost_paths = [(6, 1)], [[]]
    g.step()
    assert g.state == "lost"


def test_win_when_last_pellet_eaten():
    g = Game()
    _no_ghosts(g)
    g.board = [row.replace(".", " ").replace("o", " ") for row in g.board]
    g.board[1] = g.board[1][:2] + "." + g.board[1][3:]
    g.pacman, g.direction = (1, 1), "RIGHT"
    assert g.step() == "won"


def test_reset_restores_everything():
    g = Game()
    for _ in range(30):
        g.step()
    g.reset()
    assert g.pacman == PACMAN_START and g.score == 0 and g.state == "playing"
    assert g.ghosts == GHOST_STARTS and g.board == list(LAYOUT)


def test_long_random_games_never_crash():
    for seed in range(5):
        g = Game(rng=random.Random(seed))
        rnd = random.Random(seed)
        for _ in range(400):
            if rnd.random() < 0.2:
                g.turn(rnd.choice(["LEFT", "RIGHT", "UP", "DOWN"]))
            if g.step() != "playing":
                g.reset()
            assert all(is_open(g.board, c) for c in [g.pacman, *g.ghosts])
