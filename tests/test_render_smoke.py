import os
import sys
from pathlib import Path

import pytest

pygame = pytest.importorskip("pygame")
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import main  # noqa: E402
from game_logic import Game  # noqa: E402


def test_draws_frames_and_loads_sprites():
    pygame.init()
    screen = pygame.display.set_mode((main.SCREEN_WIDTH, main.SCREEN_HEIGHT))
    font = pygame.font.SysFont("Arial", 22)
    sprites = (
        main.load_sprite("pacman_PNG.webp", main.YELLOW),
        [main.load_sprite(f, (255, 0, 0)) for f in main.GHOST_FILES],
    )
    assert sprites[0].get_size() == (main.CELL_SIZE, main.CELL_SIZE)
    game = Game()
    for _ in range(10):
        game.step()
        main.draw(screen, font, game, sprites)
    pygame.quit()


def test_missing_sprite_falls_back_to_circle():
    pygame.init()
    surf = main.load_sprite("does-not-exist.png", (1, 2, 3))
    assert surf.get_size() == (main.CELL_SIZE, main.CELL_SIZE)
    pygame.quit()
