#!/usr/bin/env python3
# coding=utf-8

"""
Zestaw 9 - Milosz Tominski

Zadanie 9.3: testy logiki gry Snake w formacie pytest.
"""

import dataclasses
import random

import pytest

from snake import FPS, Config, Direction, Fruit, FruitKind, SnakeGame

GOOD, POISON = FruitKind.NUTRITIOUS, FruitKind.POISONOUS


@pytest.fixture
def config():
    return Config(width=5, height=4, time_limit=1000, fruit_life=500,
                  start_interval=1, min_interval=1, poison_chance=0)


def make(config, body, direction=Direction.RIGHT, fruit=None, **changes):
    """Zadanie 9.3: stan gry ustawiony recznie, waz rusza sie w tick()."""
    return SnakeGame(config, tuple(body), direction, direction, fruit,
                     next_move=1, **changes)


def run(game, frames, rng=None):
    """Zadanie 9.3: wykonuje podana liczbe klatek."""
    rng = rng or random.Random(0)
    for _ in range(frames):
        game = game.tick(rng)
    return game


@pytest.mark.parametrize("direction, opposite", [
    (Direction.UP, Direction.DOWN), (Direction.DOWN, Direction.UP),
    (Direction.LEFT, Direction.RIGHT), (Direction.RIGHT, Direction.LEFT),
])
def test_opposite(direction, opposite):
    assert direction.opposite is opposite


def test_new_game(config):
    game = SnakeGame.new(config, random.Random(1))
    assert game.body == ((2, 2),)
    assert game.direction is game.heading is Direction.RIGHT
    assert (game.score, game.frame, game.eaten, game.over) == (0, 0, 0, False)
    assert game.fruit.kind is GOOD
    assert game.fruit.cell != game.head
    assert game.fruit.expires == config.fruit_life


def test_same_seed_same_game(config):
    games = []
    for _ in range(2):
        rng = random.Random(5)
        game = SnakeGame.new(config, rng)
        games.append(run(game, 50, rng))
    assert games[0] == games[1]


@pytest.mark.parametrize("args, error", [
    ({"width": 0}, ValueError), ({"height": -3}, ValueError),
    ({"time_limit": 1.5}, TypeError), ({"fruit_life": "5"}, TypeError),
    ({"start_interval": True}, TypeError), ({"speedup_every": 0}, ValueError),
    ({"min_interval": 9, "start_interval": 8}, ValueError),
    ({"poison_chance": 1.5}, ValueError), ({"poison_chance": -1}, ValueError),
    ({"poison_chance": "0.3"}, TypeError), ({"poison_chance": []}, TypeError),
])
def test_config_errors(args, error):
    with pytest.raises(error):
        Config(**args)


@pytest.mark.parametrize("config, rng", [
    ((20, 20), random), (Config(), None), (Config(), [1, 2]),
])
def test_new_errors(config, rng):
    with pytest.raises(TypeError):
        SnakeGame.new(config, rng)


@pytest.mark.parametrize("direction, start, expected", [
    (Direction.RIGHT, (4, 1), (0, 1)), (Direction.LEFT, (0, 1), (4, 1)),
    (Direction.DOWN, (2, 3), (2, 0)), (Direction.UP, (2, 0), (2, 3)),
    (Direction.RIGHT, (1, 1), (2, 1)), (Direction.UP, (1, 1), (1, 0)),
])
def test_move_and_wrap(config, direction, start, expected):
    game = run(make(config, [start], direction), 1)
    assert game.head == expected
    assert not game.over


def test_moves_every_interval(config):
    config = dataclasses.replace(config, start_interval=3, min_interval=3)
    game = make(config, [(0, 0)])
    heads = [game.head]
    for _ in range(7):
        game = game.tick(random.Random(0))
        heads.append(game.head)
    assert heads == [(0, 0), (1, 0), (1, 0), (1, 0), (2, 0), (2, 0), (2, 0),
                     (3, 0)]


def test_turn(config):
    game = make(config, [(2, 2)])
    assert game.turn(Direction.RIGHT) == game
    turned = game.turn(Direction.UP)
    assert turned.direction is Direction.UP
    assert turned.heading is Direction.RIGHT
    assert run(turned, 1).head == (2, 1)
    assert game.direction is Direction.RIGHT


def test_reverse_ends_game(config):
    game = make(config, [(2, 2)]).turn(Direction.LEFT)
    assert game.over
    assert game.reason == "zawrocenie"


def test_two_quick_turns_cannot_reverse(config):
    game = make(config, [(2, 2), (1, 2)])
    game = game.turn(Direction.UP).turn(Direction.LEFT)
    assert game.reason == "zawrocenie"


def test_turn_after_move_is_allowed(config):
    game = run(make(config, [(2, 2)]).turn(Direction.UP), 1)
    game = game.turn(Direction.LEFT)
    assert not game.over
    assert run(game, 1).head == (1, 1)


@pytest.mark.parametrize("value", ["up", (0, 1), None, 1])
def test_turn_wrong_type(config, value):
    with pytest.raises(TypeError):
        make(config, [(2, 2)]).turn(value)


def test_eat_nutritious(config):
    fruit = Fruit((3, 2), GOOD, 100)
    game = run(make(config, [(2, 2), (1, 2)], fruit=fruit), 1)
    assert game.body == ((3, 2), (2, 2), (1, 2))
    assert (game.score, game.eaten) == (2, 1)
    assert game.fruit is not None and game.fruit != fruit
    assert game.fruit.cell not in game.body


def test_eat_poisonous(config):
    fruit = Fruit((3, 2), POISON, 100)
    game = run(make(config, [(2, 2), (1, 2), (0, 2)], fruit=fruit), 1)
    assert game.body == ((3, 2), (2, 2))
    assert (game.score, game.eaten, game.over) == (1, 0, False)


def test_poison_kills_short_snake(config):
    fruit = Fruit((3, 2), POISON, 100)
    game = run(make(config, [(2, 2)], fruit=fruit), 1)
    assert game.reason == "trucizna"
    assert game.body == ((3, 2),)
    assert game.score == 0


def test_bite_tail(config):
    body = [(2, 2), (2, 3), (1, 3), (1, 2), (1, 1)]
    game = run(make(config, body, Direction.LEFT), 1)
    assert game.reason == "ugryzienie ogona"


def test_follow_own_tail_is_allowed(config):
    body = [(2, 2), (2, 3), (1, 3), (1, 2)]
    game = run(make(config, body, Direction.LEFT), 1)
    assert not game.over
    assert game.body == ((1, 2), (2, 2), (2, 3), (1, 3))


def test_bite_stops_snake(config):
    body = [(2, 2), (2, 3), (1, 3), (1, 2), (1, 1)]
    game = make(config, body, Direction.LEFT)
    assert run(game, 1).body == game.body


def test_fruit_expires(config):
    config = dataclasses.replace(config, start_interval=50, min_interval=50)
    fruit = Fruit((4, 3), GOOD, 10)
    game = make(config, [(0, 0)], fruit=fruit)
    assert run(game, 9).fruit == fruit
    new_fruit = run(game, 10).fruit
    assert new_fruit != fruit
    assert new_fruit.expires == 10 + config.fruit_life


def test_at_most_one_fruit(config):
    rng = random.Random(3)
    game = SnakeGame.new(config, rng)
    for _ in range(300):
        game = game.tick(rng)
        assert str(game).count("+") + str(game).count("x") <= 1


@pytest.mark.parametrize("chance, kind", [(0, GOOD), (1, POISON)])
def test_poison_chance(config, chance, kind):
    config = dataclasses.replace(config, poison_chance=chance)
    rng = random.Random(4)
    kinds = {SnakeGame.new(config, rng).fruit.kind for _ in range(20)}
    assert kinds == {kind}


class FixedRng:
    """Zadanie 9.3: generator zwracajacy zawsze te sama liczbe."""

    def __init__(self, value):
        self.value = value

    def random(self):
        return self.value

    def choice(self, items):
        return items[-1]


@pytest.mark.parametrize("value, chance, kind", [
    (0.0, 0, GOOD), (0.29, 0.3, POISON), (0.3, 0.3, GOOD), (0.99, 1, POISON),
])
def test_poison_chance_boundary(config, value, chance, kind):
    config = dataclasses.replace(config, poison_chance=chance)
    assert SnakeGame.new(config, FixedRng(value)).fruit.kind is kind


def test_narrow_board_sideways_bites():
    config = Config(width=1, height=3, start_interval=1, min_interval=1)
    game = run(make(config, [(0, 0), (0, 1)]), 1)
    assert game.reason == "ugryzienie ogona"


def test_huge_board():
    config = Config(width=10 ** 9, height=10 ** 9)
    game = SnakeGame.new(config, random.Random(0))
    assert game.head == (5 * 10 ** 8, 5 * 10 ** 8)
    x, y = game.fruit.cell
    assert 0 <= x < 10 ** 9 and 0 <= y < 10 ** 9


def test_crowded_board_finds_last_cell():
    config = Config(width=3, height=1)
    game = make(config, [(0, 0), (2, 0)])
    for seed in range(20):
        assert game._spawn(FixedRng(0.5)).fruit.cell == (1, 0)
        assert game._spawn(random.Random(seed)).fruit.cell == (1, 0)


def test_crowded_board_uses_rng():
    game = make(Config(width=4, height=1), [(3, 0)])
    assert game._spawn(FixedRng(0.5)).fruit.cell == (2, 0)


def test_full_board_has_no_fruit():
    config = Config(width=2, height=1)
    game = make(config, [(0, 0), (1, 0)])._spawn(random.Random(0))
    assert game.fruit is None


def test_time_limit(config):
    config = dataclasses.replace(config, time_limit=2 * FPS)
    game = make(config, [(0, 0)])
    assert game.seconds_left == 2
    assert run(game, 1).seconds_left == 2
    almost = run(game, 2 * FPS - 1)
    assert not almost.over and almost.seconds_left == 1
    end = almost.tick()
    assert end.reason == "koniec czasu"
    assert end.seconds_left == 0


def test_game_over_freezes_state(config):
    game = make(config, [(2, 2)]).turn(Direction.LEFT)
    assert run(game, 10) == game
    assert game.turn(Direction.UP) is game


@pytest.mark.parametrize("eaten, interval", [
    (0, 8), (2, 8), (3, 7), (6, 6), (14, 4), (15, 3), (99, 3),
])
def test_speedup(eaten, interval):
    game = SnakeGame(Config(), ((0, 0),), eaten=eaten)
    assert game.interval == interval


def test_speedup_after_eating():
    config = Config(start_interval=5, min_interval=1, speedup_every=1,
                    poison_chance=0)
    fruit = Fruit((1, 0), GOOD, 100)
    game = run(make(config, [(0, 0)], fruit=fruit), 1)
    assert game.interval == 4
    assert game.next_move == game.frame + 4


def test_immutable(config):
    game = make(config, [(2, 2)])
    with pytest.raises(dataclasses.FrozenInstanceError):
        game.body = ((0, 0),)
    after = run(game, 3)
    assert after != game
    assert game.head == (2, 2) and game.frame == 0
    assert len({game, make(config, [(2, 2)]), after}) == 2


def test_str(config):
    body = [(2, 1), (1, 1), (1, 2)]
    game = make(config, body, fruit=Fruit((4, 3), POISON, 100))
    assert str(game) == "-----\n-#@--\n-#---\n----x"


@pytest.mark.parametrize("args, error", [
    (([3, 2], GOOD, 10), TypeError), (((3,), GOOD, 10), TypeError),
    (((3, 2.0), GOOD, 10), TypeError), (((True, 2), GOOD, 10), TypeError),
    (((3, 2), "trujacy", 10), TypeError), (((3, 2), 1, 10), TypeError),
    (((3, 2), GOOD, 1.5), TypeError), (((3, 2), GOOD, 0), ValueError),
])
def test_fruit_errors(args, error):
    with pytest.raises(error):
        Fruit(*args)


@pytest.mark.parametrize("changes, error", [
    ({"config": "abc"}, TypeError), ({"body": ()}, ValueError),
    ({"body": [(1, 1)]}, TypeError), ({"body": ((1, 1), [1, 2])}, TypeError),
    ({"body": ((5, 0),)}, ValueError), ({"body": ((0, -1),)}, ValueError),
    ({"body": ((1, 1), (1, 1))}, ValueError),
    ({"direction": "UP"}, TypeError), ({"heading": (0, 1)}, TypeError),
    ({"fruit": ((3, 3), GOOD, 9)}, TypeError),
    ({"fruit": Fruit((1, 1), GOOD, 9)}, ValueError),
    ({"fruit": Fruit((9, 9), GOOD, 9)}, ValueError),
    ({"frame": -1}, ValueError), ({"eaten": True}, TypeError),
    ({"next_move": None}, TypeError), ({"reason": "nuda"}, ValueError),
])
def test_state_errors(config, changes, error):
    game = make(config, [(1, 1), (0, 1)])
    with pytest.raises(error):
        dataclasses.replace(game, **changes)


@pytest.mark.parametrize("rng", [None, "abc", 42, random.Random])
def test_tick_wrong_rng(config, rng):
    with pytest.raises(TypeError, match="rng"):
        make(config, [(0, 0)]).tick(rng)


if __name__ == "__main__":
    pytest.main(["-v", __file__])
