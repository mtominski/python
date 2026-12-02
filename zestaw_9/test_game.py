#!/usr/bin/env python3
# coding=utf-8

"""
Zestaw 9 - Milosz Tominski

Zadanie 9.3: testy okna gry w pytest, bez prawdziwego ekranu.
"""

import random

import pygame
import pytest

from game import PANEL, Game
from snake import Config, Direction


@pytest.fixture(autouse=True)
def no_screen(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    yield
    pygame.quit()


@pytest.fixture
def game():
    return Game(Config(width=10, height=8), random.Random(0))


@pytest.mark.parametrize("args, error", [
    (("abc",), TypeError), ((Config(), None), TypeError),
    ((Config(), random.Random), TypeError),
])
def test_wrong_args_open_no_window(args, error):
    with pytest.raises(error):
        Game(*args)
    assert not pygame.display.get_init()


def test_board_too_big_for_screen():
    with pytest.raises(ValueError, match="ekranie"):
        Game(Config(width=500, height=500))
    assert not pygame.display.get_init()


def press(key):
    pygame.event.post(pygame.event.Event(pygame.KEYDOWN, key=key))


def test_window_size(game):
    assert game.screen.get_size() == (10 * 25, 8 * 25 + PANEL)


def test_arrow_turns_snake(game):
    press(pygame.K_UP)
    assert game.handle_events()
    assert game.state.direction is Direction.UP


def test_restart(game):
    press(pygame.K_LEFT)
    game.handle_events()
    assert game.state.over
    press(pygame.K_r)
    game.handle_events()
    assert not game.state.over


@pytest.mark.parametrize("event", [
    pygame.event.Event(pygame.QUIT),
    pygame.event.Event(pygame.KEYDOWN, key=pygame.K_q),
    pygame.event.Event(pygame.KEYDOWN, key=pygame.K_ESCAPE),
])
def test_quit(game, event):
    pygame.event.post(event)
    assert not game.handle_events()


def test_update_and_draw(game):
    for _ in range(100):
        game.update()
        game.draw()
    assert game.state.frame == 100
    head = game.cell_rect(game.state.head).center
    assert game.screen.get_at(head) == pygame.Color("yellow")


def test_draw_game_over(game):
    press(pygame.K_LEFT)
    game.handle_events()
    game.draw()
    assert game.state.reason == "zawrocenie"


if __name__ == "__main__":
    pytest.main(["-v", __file__])
