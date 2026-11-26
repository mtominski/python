#!/usr/bin/env python3
# coding=utf-8

"""
Zestaw 8 - Milosz Tominski

Modul points, klasa Point reprezentujaca punkty na plaszczyznie
(wersja z zestawu 6 przepisana na @dataclass(frozen=True)).
"""

from dataclasses import dataclass
import doctest
import math

__all__ = ["Point", "check_coordinate"]


def check_coordinate(value):
    """Zadanie 8.1: sprawdza, czy wspolrzedna jest skonczona liczba."""
    if not isinstance(value, (int, float)) or isinstance(value, bool):
        raise TypeError("wspolrzedne punktu musza byc liczbami")
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError("wspolrzedne punktu musza byc skonczone")


@dataclass(frozen=True)
class Point:
    """Klasa reprezentujaca punkty na plaszczyznie.

    >>> p, q = Point(1, 2), Point(3, 4)
    >>> print(p, repr(q))
    (1, 2) Point(3, 4)
    >>> p + q, p - q, -p, p == Point(1.0, 2.0), p != q
    (Point(4, 6), Point(-2, -2), Point(-1, -2), True, True)
    >>> p * q, p.cross(q), q.length(), abs(q)
    (11, -2, 5.0, 5.0)
    >>> x, y = p
    >>> x, y, len({p, Point(1, 2), q})
    (1, 2, 2)
    """

    x: float
    y: float

    def __post_init__(self):
        """Zadanie 8.1: sprawdza wspolrzedne, to maja byc liczby skonczone."""
        check_coordinate(self.x)
        check_coordinate(self.y)

    def __str__(self):  # zwraca string "(x, y)"
        """Zadanie 8.1: zwraca napis "(x, y)"."""
        return f"({self.x}, {self.y})"

    def __repr__(self):  # zwraca string "Point(x, y)"
        """Zadanie 8.1: zwraca napis "Point(x, y)"."""
        return f"Point({self.x!r}, {self.y!r})"

    # Punkty jako wektory 2D.
    def __add__(self, other):  # v1 + v2
        """Zadanie 8.1: zwraca sume wektorow."""
        if not isinstance(other, Point):
            return NotImplemented
        return Point(self.x + other.x, self.y + other.y)

    def __sub__(self, other):  # v1 - v2
        """Zadanie 8.1: zwraca roznice wektorow."""
        if not isinstance(other, Point):
            return NotImplemented
        return Point(self.x - other.x, self.y - other.y)

    def __mul__(self, other):  # v1 * v2, iloczyn skalarny, zwraca liczbe
        """Zadanie 8.1: zwraca iloczyn skalarny wektorow."""
        if not isinstance(other, Point):
            return NotImplemented
        return self.x * other.x + self.y * other.y

    def cross(self, other):  # v1 x v2, iloczyn wektorowy 2D, zwraca liczbe
        """Zadanie 8.1: zwraca iloczyn wektorowy 2D."""
        if not isinstance(other, Point):
            raise TypeError("iloczyn wektorowy wymaga drugiego punktu")
        return self.x * other.y - self.y * other.x

    def length(self):  # dlugosc wektora
        """Zadanie 8.1: zwraca dlugosc wektora."""
        return math.hypot(self.x, self.y)

    def __neg__(self):  # -v
        """Zadanie 8.1: zwraca wektor przeciwny."""
        return Point(-self.x, -self.y)

    def __abs__(self):  # abs(v), to samo co length()
        """Zadanie 8.1: zwraca dlugosc wektora."""
        return self.length()

    def __iter__(self):  # x, y = v
        """Zadanie 8.1: pozwala rozpakowac punkt na wspolrzedne."""
        return iter((self.x, self.y))


if __name__ == "__main__":
    # przyklady z docstringow, pelne testy sa w plikach test_*.py
    print(doctest.testmod())
