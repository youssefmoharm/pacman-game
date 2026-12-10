"""Pygame front end: drawing, keyboard input and the main loop.

Game rules and ghost AI live in game_logic.py.
"""

import sys
from pathlib import Path

import pygame

from game_logic import POWER_PELLET, PELLET, WALL, Game, LAYOUT

CELL_SIZE = 20
HUD_HEIGHT = 30
SCREEN_WIDTH = len(LAYOUT[0]) * CELL_SIZE
SCREEN_HEIGHT = len(LAYOUT) * CELL_SIZE + HUD_HEIGHT
FPS = 6

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
BLUE = (33, 33, 222)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)

ASSETS = Path(__file__).resolve().parent
GHOST_FILES = ["ghost_red.webp", "ghost_green.webp", "ghost_Cyan.jpg", "ghost_blue.jpg", "ghost_PInko.jpg"]

KEYS = {
    pygame.K_LEFT: "LEFT", pygame.K_a: "LEFT",
    pygame.K_RIGHT: "RIGHT", pygame.K_d: "RIGHT",
    pygame.K_UP: "UP", pygame.K_w: "UP",
    pygame.K_DOWN: "DOWN", pygame.K_s: "DOWN",
}


def load_sprite(name: str, fallback_colour) -> pygame.Surface:
    """Load an image scaled to one cell; draw a coloured circle if it is missing."""
    try:
        img = pygame.image.load(str(ASSETS / name))
        return pygame.transform.scale(img, (CELL_SIZE, CELL_SIZE))
    except (pygame.error, FileNotFoundError):
        surf = pygame.Surface((CELL_SIZE, CELL_SIZE), pygame.SRCALPHA)
        pygame.draw.circle(surf, fallback_colour, (CELL_SIZE // 2, CELL_SIZE // 2), CELL_SIZE // 2)
        return surf


def draw(screen, font, game: Game, sprites) -> None:
    pacman_img, ghost_imgs = sprites
    screen.fill(BLACK)
    for y, row in enumerate(game.board):
        for x, cell in enumerate(row):
            px, py = x * CELL_SIZE, y * CELL_SIZE + HUD_HEIGHT
            centre = (px + CELL_SIZE // 2, py + CELL_SIZE // 2)
            if cell == WALL:
                pygame.draw.rect(screen, BLUE, (px, py, CELL_SIZE, CELL_SIZE))
            elif cell == PELLET:
                pygame.draw.circle(screen, WHITE, centre, 3)
            elif cell == POWER_PELLET:
                pygame.draw.circle(screen, WHITE, centre, 7)
    x, y = game.pacman
    screen.blit(pacman_img, (x * CELL_SIZE, y * CELL_SIZE + HUD_HEIGHT))
    for img, (gx, gy) in zip(ghost_imgs, game.ghosts):
        screen.blit(img, (gx * CELL_SIZE, gy * CELL_SIZE + HUD_HEIGHT))
    hud = font.render(f"Score: {game.score}    Pellets left: {game.pellets_left()}", True, GREEN)
    screen.blit(hud, (10, 4))


def end_screen(screen, font, game: Game) -> bool:
    """Show win/lose message. Returns True to restart, exits on Q."""
    title = "You win!" if game.state == "won" else "Game over!"
    lines = [title, f"Score: {game.score}", "Press R to restart or Q to quit"]
    clock = pygame.time.Clock()
    while True:
        screen.fill(BLACK)
        for i, text in enumerate(lines):
            surf = font.render(text, True, YELLOW if i == 0 else WHITE)
            screen.blit(surf, surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 3 + i * 36)))
        pygame.display.flip()
        for event in pygame.event.get():
            if event.type == pygame.QUIT or (event.type == pygame.KEYDOWN and event.key == pygame.K_q):
                return False
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                return True
        clock.tick(30)


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Pac-Man (A* ghosts)")
    font = pygame.font.SysFont("Arial", 22)
    sprites = (
        load_sprite("pacman_PNG.webp", YELLOW),
        [load_sprite(f, (255, 80, 80)) for f in GHOST_FILES],
    )
    game = Game()
    clock = pygame.time.Clock()

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key in KEYS:
                game.turn(KEYS[event.key])

        if game.step() != "playing":
            draw(screen, font, game, sprites)
            pygame.display.flip()
            pygame.time.wait(600)
            if end_screen(screen, font, game):
                game.reset()
                continue
            running = False

        draw(screen, font, game, sprites)
        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
