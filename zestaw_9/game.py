#!/usr/bin/env python3
# coding=utf-8

"""
Zestaw 9 - Milosz Tominski

Zadanie 9.3: gra Snake w pygame. Strzalki skrecaja, R zaczyna od nowa,
Q lub Esc konczy program. Logika gry jest w module snake.
"""

import random

import pygame

from snake import FPS, Config, Direction, FruitKind, SnakeGame

__all__ = ["Game"]

CELL = 25
PANEL = 40
KEYS = {
    pygame.K_UP: Direction.UP,
    pygame.K_DOWN: Direction.DOWN,
    pygame.K_LEFT: Direction.LEFT,
    pygame.K_RIGHT: Direction.RIGHT,
}
FRUIT_COLORS = {
    FruitKind.NUTRITIOUS: "green",
    FruitKind.POISONOUS: "purple",
}


class Game:
    """Zadanie 9.3: okno gry, klawisze i rysowanie stanu SnakeGame."""

    def __init__(self, config=Config(), rng=random):
        """Zadanie 9.3: sprawdza argumenty, potem otwiera okno gry."""
        self.config = config
        self.rng = rng
        self.create_items()
        pygame.init()
        size = (config.width * CELL, config.height * CELL + PANEL)
        if not any(size[0] <= width and size[1] <= height
                   for width, height in pygame.display.get_desktop_sizes()):
            pygame.quit()
            raise ValueError("plansza nie miesci sie na ekranie")
        self.screen = pygame.display.set_mode(size)
        pygame.display.set_caption("Snake")
        self.font = pygame.font.Font(None, 30)
        self.FPS = FPS
        self.clock = pygame.time.Clock()

    def create_items(self):
        """Zadanie 9.3: zaczyna nowa gre."""
        self.state = SnakeGame.new(self.config, self.rng)

    def handle_events(self):
        """Zadanie 9.3: obsluga zdarzen, False gdy konczymy program."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_q, pygame.K_ESCAPE):
                    return False
                if event.key == pygame.K_r:
                    self.create_items()
                elif event.key in KEYS:
                    self.state = self.state.turn(KEYS[event.key])
        return True

    def update(self):
        """Zadanie 9.3: przechodzi do kolejnej klatki gry."""
        self.state = self.state.tick(self.rng)

    def cell_rect(self, cell):
        """Zadanie 9.3: prostokat na ekranie dla pola planszy."""
        x, y = cell
        return pygame.Rect(x * CELL, PANEL + y * CELL, CELL, CELL)

    def write(self, text, **position):
        """Zadanie 9.3: wypisuje tekst, polozenie jak w get_rect()."""
        surface = self.font.render(text, True, "white")
        self.screen.blit(surface, surface.get_rect(**position))

    def draw(self):
        """Zadanie 9.3: rysuje panel z wynikiem, owoc i weza."""
        self.screen.fill("black")
        width = self.screen.get_width()
        pygame.draw.line(self.screen, "gray", (0, PANEL - 1),
                         (width, PANEL - 1))
        state = self.state
        self.write(f"wynik: {state.score}", midleft=(10, PANEL // 2))
        self.write(f"czas: {state.seconds_left} s",
                   midright=(width - 10, PANEL // 2))
        if state.fruit is not None:
            pygame.draw.circle(self.screen, FRUIT_COLORS[state.fruit.kind],
                               self.cell_rect(state.fruit.cell).center,
                               CELL // 2 - 2)
        for index, cell in enumerate(state.body):
            color = "yellow" if index == 0 else "dodgerblue"
            pygame.draw.rect(self.screen, color,
                             self.cell_rect(cell).inflate(-2, -2),
                             border_radius=4)
        if state.over:
            center = self.screen.get_rect().center
            self.write(f"koniec gry: {state.reason}", midbottom=center)
            self.write("R - od nowa, Q - wyjscie", midtop=center)
        pygame.display.flip()

    def play(self):
        """Zadanie 9.3: glowna petla gry."""
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(self.FPS)
        pygame.quit()


if __name__ == "__main__":
    game = Game()
    game.play()
