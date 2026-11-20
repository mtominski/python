#!/usr/bin/env python3
# coding=utf-8

"""
Zestaw 7 - Milosz Tominski

Zadanie 7.6: iteratory nieskonczone, kazdy w trzech wersjach:
klasa z protokolem iteratora, funkcja generatora oraz itertools lub iter().

>>> from itertools import islice
>>> list(islice(zero_one_generator(), 6))
[0, 1, 0, 1, 0, 1]
>>> list(islice(WeekDayIterator(), 10))
[0, 1, 2, 3, 4, 5, 6, 0, 1, 2]
>>> walk = direction_iter(random.Random(7))
>>> set(islice(walk, 100)) == set(DIRECTIONS)
True
"""

import doctest
import itertools
import random

__all__ = ["DIRECTIONS", "DAYS_IN_WEEK",
           "ZeroOneIterator", "zero_one_generator", "zero_one_itertools",
           "DirectionIterator", "direction_generator", "direction_iter",
           "WeekDayIterator", "week_day_generator", "week_day_itertools"]

DIRECTIONS = ("N", "E", "S", "W")
DAYS_IN_WEEK = 7


def _check_rng(rng):
    """Zadanie 7.6: sprawdza, czy rng ma metode choice, jak modul random."""
    if not callable(getattr(rng, "choice", None)):
        raise TypeError("rng musi miec metode choice, np. random.Random()")


class ZeroOneIterator:
    """Zadanie 7.6a: zwraca 0, 1, 0, 1, ... (klasa)."""

    def __init__(self):
        """Zadanie 7.6a: ustawia stan tak, aby pierwsza wartoscia bylo 0."""
        self.value = 1

    def __iter__(self):
        """Zadanie 7.6a: iterator zwraca samego siebie."""
        return self

    def __next__(self):
        """Zadanie 7.6a: zwraca kolejna wartosc 0 albo 1."""
        self.value = 1 - self.value
        return self.value


def zero_one_generator():
    """Zadanie 7.6a: zwraca 0, 1, 0, 1, ... (generator)."""
    while True:
        yield 0
        yield 1


def zero_one_itertools():
    """Zadanie 7.6a: zwraca 0, 1, 0, 1, ... (itertools.cycle)."""
    return itertools.cycle((0, 1))


class DirectionIterator:
    """Zadanie 7.6b: zwraca losowo N, E, S albo W (klasa)."""

    def __init__(self, rng=random):
        """Zadanie 7.6b: rng to modul random lub obiekt random.Random."""
        _check_rng(rng)
        self.rng = rng

    def __iter__(self):
        """Zadanie 7.6b: iterator zwraca samego siebie."""
        return self

    def __next__(self):
        """Zadanie 7.6b: zwraca losowy kierunek."""
        return self.rng.choice(DIRECTIONS)


def _random_directions(rng):
    """Zadanie 7.6b: funkcja generatora losujaca kolejne kierunki."""
    while True:
        yield rng.choice(DIRECTIONS)


def direction_generator(rng=random):
    """Zadanie 7.6b: zwraca losowo N, E, S albo W (generator)."""
    _check_rng(rng)
    return _random_directions(rng)


def direction_iter(rng=random):
    """Zadanie 7.6b: zwraca losowo N, E, S albo W (iter ze straznikiem)."""
    _check_rng(rng)
    return iter(lambda: rng.choice(DIRECTIONS), None)


class WeekDayIterator:
    """Zadanie 7.6c: zwraca 0, 1, ..., 6, 0, 1, ... (klasa)."""

    def __init__(self):
        """Zadanie 7.6c: ustawia stan tak, aby pierwszym dniem bylo 0."""
        self.day = -1

    def __iter__(self):
        """Zadanie 7.6c: iterator zwraca samego siebie."""
        return self

    def __next__(self):
        """Zadanie 7.6c: zwraca numer kolejnego dnia tygodnia."""
        self.day = (self.day + 1) % DAYS_IN_WEEK
        return self.day


def week_day_generator():
    """Zadanie 7.6c: zwraca 0, 1, ..., 6, 0, 1, ... (generator)."""
    while True:
        yield from range(DAYS_IN_WEEK)


def week_day_itertools():
    """Zadanie 7.6c: zwraca 0, 1, ..., 6, 0, 1, ... (itertools.cycle)."""
    return itertools.cycle(range(DAYS_IN_WEEK))


if __name__ == "__main__":
    # przyklady z docstringow, pelne testy sa w pliku test_iterators.py
    print(doctest.testmod())
