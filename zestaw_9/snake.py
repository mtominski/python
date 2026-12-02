#!/usr/bin/env python3
# coding=utf-8

"""
Zestaw 9 - Milosz Tominski

Zadanie 9.3: logika gry Snake, bez pygame. Czas liczony jest w klatkach,
stan gry jest niezmienny, kazda klatka i kazdy skret zwraca nowy stan.

>>> game = SnakeGame.new(Config(width=5, height=3, poison_chance=0),
...                      random.Random(2))
>>> print(game)
+----
--@--
-----
>>> game = game.turn(Direction.DOWN)
>>> for _ in range(game.interval):
...     game = game.tick()
>>> print(game)
+----
-----
--@--
>>> game.turn(Direction.UP).reason
'zawrocenie'
"""

from dataclasses import dataclass, fields, replace
from enum import Enum
import doctest
import itertools
import math
import random

__all__ = ["FPS", "REASONS", "Direction", "FruitKind", "Fruit", "Config",
           "SnakeGame"]

FPS = 60
SPAWN_TRIES = 100
REASONS = ("zawrocenie", "koniec czasu", "ugryzienie ogona", "trucizna")


class Direction(Enum):
    """Zadanie 9.3: kierunki ruchu (dx, dy), os y rosnie w dol jak w pygame."""

    UP = (0, -1)
    DOWN = (0, 1)
    LEFT = (-1, 0)
    RIGHT = (1, 0)

    @property
    def opposite(self):
        """Zadanie 9.3: kierunek przeciwny."""
        dx, dy = self.value
        return Direction((-dx, -dy))


class FruitKind(Enum):
    """Zadanie 9.3: rodzaje owocow, wartosc to zmiana dlugosci weza."""

    NUTRITIOUS = 1
    POISONOUS = -1


SYMBOLS = {FruitKind.NUTRITIOUS: "+", FruitKind.POISONOUS: "x"}


def _is_int(value):
    """Zadanie 9.3: czy wartosc jest liczba calkowita (bez bool)."""
    return isinstance(value, int) and not isinstance(value, bool)


def _check_count(name, value, low=1):
    """Zadanie 9.3: sprawdza, czy parametr jest liczba calkowita >= low."""
    if not _is_int(value):
        raise TypeError(f"{name} musi byc liczba calkowita")
    if value < low:
        raise ValueError(f"{name} musi byc co najmniej {low}")


def _check_cell(cell):
    """Zadanie 9.3: sprawdza, czy pole jest krotka (x, y) liczb calkowitych."""
    if not (isinstance(cell, tuple) and len(cell) == 2
            and all(map(_is_int, cell))):
        raise TypeError("pole musi byc krotka (x, y) liczb calkowitych")


def _check_type(name, value, kind):
    """Zadanie 9.3: sprawdza, czy wartosc jest podanego typu."""
    if not isinstance(value, kind):
        raise TypeError(f"{name} musi byc obiektem {kind.__name__}")


def _check_rng(rng):
    """Zadanie 9.3: sprawdza, czy rng ma metody random i choice."""
    methods = (getattr(rng, name, None) for name in ("random", "choice"))
    if isinstance(rng, type) or not all(map(callable, methods)):
        raise TypeError("rng musi miec metody random i choice, "
                        "np. random.Random()")


@dataclass(frozen=True)
class Fruit:
    """Zadanie 9.3: owoc na polu cell, znika w klatce expires."""

    cell: tuple
    kind: FruitKind
    expires: int

    def __post_init__(self):
        """Zadanie 9.3: sprawdza pole, rodzaj i czas zycia owocu."""
        _check_cell(self.cell)
        _check_type("kind", self.kind, FruitKind)
        _check_count("expires", self.expires)


@dataclass(frozen=True)
class Config:
    """Zadanie 9.3: parametry gry, czasy w klatkach (FPS klatek = 1 s)."""

    width: int = 20
    height: int = 20
    time_limit: int = 90 * FPS
    fruit_life: int = 5 * FPS
    start_interval: int = 8
    min_interval: int = 3
    speedup_every: int = 3
    poison_chance: float = 0.3

    def __post_init__(self):
        """Zadanie 9.3: sprawdza parametry, calkowite maja byc dodatnie."""
        for item in fields(self):
            if item.type is int:
                _check_count(item.name, getattr(self, item.name))
        if self.min_interval > self.start_interval:
            raise ValueError("min_interval nie moze byc wiekszy "
                             "od start_interval")
        chance = self.poison_chance
        if not isinstance(chance, (int, float)) or isinstance(chance, bool):
            raise TypeError("poison_chance musi byc liczba")
        if not 0 <= chance <= 1:
            raise ValueError("poison_chance musi byc z przedzialu [0, 1]")


@dataclass(frozen=True)
class SnakeGame:
    """Zadanie 9.3: stan gry, glowa weza to body[0].

    direction to kierunek wybrany przez gracza, heading to kierunek
    ostatniego ruchu. Zawrocenie sprawdzamy wzgledem heading, wiec dwa
    szybkie skrety miedzy ruchami nie pozwola zawrocic weza w miejscu.
    """

    config: Config
    body: tuple
    direction: Direction = Direction.RIGHT
    heading: Direction = Direction.RIGHT
    fruit: Fruit | None = None
    frame: int = 0
    next_move: int = 0
    eaten: int = 0
    reason: str | None = None

    def __post_init__(self):
        """Zadanie 9.3: sprawdza, czy stan gry jest poprawny."""
        _check_type("config", self.config, Config)
        _check_type("body", self.body, tuple)
        if not self.body:
            raise ValueError("waz musi miec co najmniej jedno pole")
        for cell in self.body:
            _check_cell(cell)
            self._check_on_board(cell)
        if len(set(self.body)) != len(self.body):
            raise ValueError("waz nie moze zajmowac pola dwa razy")
        _check_type("direction", self.direction, Direction)
        _check_type("heading", self.heading, Direction)
        if self.fruit is not None:
            _check_type("fruit", self.fruit, Fruit)
            self._check_on_board(self.fruit.cell)
            if self.fruit.cell in self.body:
                raise ValueError("owoc nie moze lezec na wezu")
        for name in ("frame", "next_move", "eaten"):
            _check_count(name, getattr(self, name), low=0)
        if self.reason is not None and self.reason not in REASONS:
            raise ValueError(f"powod konca gry musi byc jednym z {REASONS}")

    def _check_on_board(self, cell):
        """Zadanie 9.3: sprawdza, czy pole lezy na planszy."""
        x, y = cell
        if not (0 <= x < self.config.width and 0 <= y < self.config.height):
            raise ValueError(f"pole {cell} lezy poza plansza")

    @classmethod
    def new(cls, config=Config(), rng=random):
        """Zadanie 9.3: nowa gra, waz na srodku planszy jedzie w prawo."""
        _check_type("config", config, Config)
        _check_rng(rng)
        start = (config.width // 2, config.height // 2)
        game = cls(config, (start,), next_move=config.start_interval)
        return game._spawn(rng)

    def __str__(self):
        """Zadanie 9.3: plansza jako tekst, @ glowa, # cialo, + x owoce."""
        symbols = dict.fromkeys(self.body[1:], "#")
        if self.fruit is not None:
            symbols[self.fruit.cell] = SYMBOLS[self.fruit.kind]
        symbols[self.head] = "@"
        return "\n".join(
            "".join(symbols.get((x, y), "-")
                    for x in range(self.config.width))
            for y in range(self.config.height))

    @property
    def head(self):
        """Zadanie 9.3: pole, na ktorym jest glowa weza."""
        return self.body[0]

    @property
    def score(self):
        """Zadanie 9.3: wynik, odzywcze owoce minus trujace."""
        return len(self.body) - 1

    @property
    def over(self):
        """Zadanie 9.3: czy gra sie skonczyla."""
        return self.reason is not None

    @property
    def interval(self):
        """Zadanie 9.3: liczba klatek miedzy ruchami, maleje z owocami."""
        return self._interval(self.eaten)

    def _interval(self, eaten):
        """Zadanie 9.3: liczba klatek miedzy ruchami po eaten owocach."""
        speedup = eaten // self.config.speedup_every
        return max(self.config.min_interval,
                   self.config.start_interval - speedup)

    @property
    def seconds_left(self):
        """Zadanie 9.3: pozostaly czas gry w pelnych sekundach."""
        return max(0, math.ceil((self.config.time_limit - self.frame) / FPS))

    def turn(self, direction):
        """Zadanie 9.3: skret w podanym kierunku, zawrocenie konczy gre."""
        _check_type("kierunek", direction, Direction)
        if self.over:
            return self
        if direction is self.heading.opposite:
            return replace(self, reason="zawrocenie")
        return replace(self, direction=direction)

    def tick(self, rng=random):
        """Zadanie 9.3: jedna klatka gry, waz rusza sie co interval klatek."""
        _check_rng(rng)
        if self.over:
            return self
        frame = self.frame + 1
        if frame >= self.config.time_limit:
            return replace(self, frame=frame, reason="koniec czasu")
        fruit = self.fruit
        if fruit is not None and frame >= fruit.expires:
            fruit = None
        game = replace(self, frame=frame, fruit=fruit)
        if frame >= game.next_move:
            game = game._move()
        if game.over or game.fruit is not None:
            return game
        return game._spawn(rng)

    def _move(self):
        """Zadanie 9.3: przesuwa weza o pole, brzegi planszy sie zawijaja."""
        (x, y), (dx, dy) = self.head, self.direction.value
        head = ((x + dx) % self.config.width, (y + dy) % self.config.height)
        fruit, growth = self.fruit, 0
        if fruit is not None and fruit.cell == head:
            fruit, growth = None, fruit.kind.value
        body = ((head,) + self.body)[:len(self.body) + growth]
        if not body:
            return replace(self, body=(head,), fruit=None, reason="trucizna")
        if head in body[1:]:
            return replace(self, reason="ugryzienie ogona")
        eaten = self.eaten + (growth > 0)
        return replace(self, body=body, heading=self.direction, fruit=fruit,
                       eaten=eaten,
                       next_move=self.frame + self._interval(eaten))

    def _free_cell(self, rng):
        """Zadanie 9.3: losowe wolne pole, None gdy plansza jest pelna.

        Najpierw losujemy pola i sprawdzamy, czy sa wolne, to dziala tez
        na ogromnej planszy. Liste wolnych pol budujemy dopiero wtedy,
        gdy waz zajmuje prawie cala plansze.
        """
        width, height = self.config.width, self.config.height
        taken = set(self.body)
        for _ in range(SPAWN_TRIES):
            cell = (rng.choice(range(width)), rng.choice(range(height)))
            if cell not in taken:
                return cell
        free = [cell for cell in itertools.product(range(width),
                                                   range(height))
                if cell not in taken]
        return rng.choice(free) if free else None

    def _spawn(self, rng):
        """Zadanie 9.3: kladzie nowy owoc na losowym wolnym polu."""
        cell = self._free_cell(rng)
        if cell is None:
            return self
        if rng.random() < self.config.poison_chance:
            kind = FruitKind.POISONOUS
        else:
            kind = FruitKind.NUTRITIOUS
        fruit = Fruit(cell, kind, self.frame + self.config.fruit_life)
        return replace(self, fruit=fruit)


if __name__ == "__main__":
    # przyklady z docstringow, pelne testy sa w pliku test_snake.py
    print(doctest.testmod())
