"""Entry point for Neon Escape 2.0."""

import pygame

from game import Game
from settings import FPS, HEIGHT, MAX_DT, TITLE, WIDTH


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    game = Game()
    running = True

    while running:
        dt = min(MAX_DT, clock.tick(FPS) / 1000.0)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            else:
                game.handle_event(event)

        if game.should_quit:
            running = False
            continue

        game.update(dt)
        game.draw(screen)
        pygame.display.flip()

    pygame.quit()


if __name__ == "__main__":
    main()
