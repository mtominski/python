#!/usr/bin/env python3
# coding=utf-8

"""
Zestaw 8 - Milosz Tominski

Zadanie 8.1: modul rectangles, klasa Rectangle reprezentujaca prostokaty.
"""

from dataclasses import dataclass
import doctest
import math

from points import Point, check_coordinate

__all__ = ["Rectangle"]


def _middle(a, b):
    """Zadanie 8.1: srodek odcinka [a, b], int gdy sie da, bez przepelnienia.

    >>> _middle(0, 4), _middle(0, 3), _middle(1e308, 1.7e308)
    (2, 1.5, 1.35e+308)
    """
    if isinstance(a, int) and isinstance(b, int):
        total = a + b
        return total // 2 if total % 2 == 0 else total / 2
    return a / 2 + b / 2


@dataclass(frozen=True)
class Rectangle:
    """Klasa reprezentujaca prostokaty na plaszczyznie.

    >>> rect = Rectangle(0, 0, 4, 2)
    >>> print(rect, repr(rect))
    [(0, 0), (4, 2)] Rectangle(0, 0, 4, 2)
    >>> rect.left, rect.bottom, rect.right, rect.top, rect.width, rect.height
    (0, 0, 4, 2, 4, 2)
    >>> rect.topleft, rect.bottomright, rect.center, rect.area()
    (Point(0, 2), Point(4, 0), Point(2, 1), 8)
    >>> Rectangle.from_points((Point(0, 0), Point(4, 2))) == rect
    True
    >>> rect.move(1, 1), rect.cover(Rectangle(5, 5, 6, 6))
    (Rectangle(1, 1, 5, 3), Rectangle(0, 0, 6, 6))
    >>> rect.intersection(Rectangle(3, 1, 9, 9))
    Rectangle(3, 1, 4, 2)
    >>> Rectangle(2, 0, 1, 1)
    Traceback (most recent call last):
        ...
    ValueError: prostokat wymaga x1 < x2 i y1 < y2
    """

    x1: float
    y1: float
    x2: float
    y2: float

    def __post_init__(self):
        """Zadanie 8.1: sprawdza wspolrzedne, chcemy x1 < x2, y1 < y2."""
        for value in (self.x1, self.y1, self.x2, self.y2):
            check_coordinate(value)
        if not (self.x1 < self.x2 and self.y1 < self.y2):
            raise ValueError("prostokat wymaga x1 < x2 i y1 < y2")
        for low, high in ((self.x1, self.x2), (self.y1, self.y2)):
            try:
                size = high - low
            except OverflowError:
                raise ValueError("prostokat jest za duzy") from None
            if isinstance(size, float) and not math.isfinite(size):
                raise ValueError("prostokat jest za duzy")

    @classmethod
    def from_points(cls, points):
        """Zadanie 8.1: tworzy prostokat z punktow lewy dolny, prawy gorny."""
        if not isinstance(points, (list, tuple)):
            raise TypeError("from_points wymaga listy lub krotki punktow")
        if len(points) != 2:
            raise ValueError("from_points wymaga dokladnie dwoch punktow")
        if not all(isinstance(point, Point) for point in points):
            raise TypeError("elementy musza byc punktami Point")
        (x1, y1), (x2, y2) = points
        return cls(x1, y1, x2, y2)

    def __str__(self):  # "[(x1, y1), (x2, y2)]"
        """Zadanie 8.1: zwraca napis "[(x1, y1), (x2, y2)]"."""
        return f"[{self.pt1}, {self.pt2}]"

    def __repr__(self):  # "Rectangle(x1, y1, x2, y2)"
        """Zadanie 8.1: zwraca napis "Rectangle(x1, y1, x2, y2)"."""
        return f"Rectangle({self.x1!r}, {self.y1!r}, {self.x2!r}, {self.y2!r})"

    @property
    def pt1(self):
        """Zadanie 8.1: lewy dolny wierzcholek (Point)."""
        return Point(self.x1, self.y1)

    @property
    def pt2(self):
        """Zadanie 8.1: prawy gorny wierzcholek (Point)."""
        return Point(self.x2, self.y2)

    @property
    def left(self):
        """Zadanie 8.1: najmniejsza wspolrzedna x."""
        return self.x1

    @property
    def right(self):
        """Zadanie 8.1: najwieksza wspolrzedna x."""
        return self.x2

    @property
    def bottom(self):
        """Zadanie 8.1: najmniejsza wspolrzedna y."""
        return self.y1

    @property
    def top(self):
        """Zadanie 8.1: najwieksza wspolrzedna y."""
        return self.y2

    @property
    def width(self):
        """Zadanie 8.1: szerokosc prostokata."""
        return self.x2 - self.x1

    @property
    def height(self):
        """Zadanie 8.1: wysokosc prostokata."""
        return self.y2 - self.y1

    @property
    def topleft(self):
        """Zadanie 8.1: lewy gorny wierzcholek (Point)."""
        return Point(self.x1, self.y2)

    @property
    def bottomleft(self):
        """Zadanie 8.1: lewy dolny wierzcholek (Point)."""
        return Point(self.x1, self.y1)

    @property
    def topright(self):
        """Zadanie 8.1: prawy gorny wierzcholek (Point)."""
        return Point(self.x2, self.y2)

    @property
    def bottomright(self):
        """Zadanie 8.1: prawy dolny wierzcholek (Point)."""
        return Point(self.x2, self.y1)

    @property
    def center(self):  # zwraca srodek prostokata
        """Zadanie 8.1: srodek prostokata (Point), atrybut zamiast metody."""
        return Point(_middle(self.x1, self.x2), _middle(self.y1, self.y2))

    def area(self):  # pole powierzchni
        """Zadanie 8.1: zwraca pole powierzchni prostokata."""
        return self.width * self.height

    def move(self, x, y):  # przesuniecie o (x, y)
        """Zadanie 8.1: zwraca nowy prostokat przesuniety o (x, y)."""
        shift = Point(x, y)
        return Rectangle(self.x1 + shift.x, self.y1 + shift.y,
                         self.x2 + shift.x, self.y2 + shift.y)

    def intersection(self, other):  # czesc wspolna prostokatow
        """Zadanie 8.1: zwraca czesc wspolna, ValueError gdy jej nie ma."""
        if not isinstance(other, Rectangle):
            raise TypeError("czesc wspolna wymaga drugiego prostokata")
        left, right = max(self.x1, other.x1), min(self.x2, other.x2)
        bottom, top = max(self.y1, other.y1), min(self.y2, other.y2)
        if left >= right or bottom >= top:
            raise ValueError("prostokaty nie maja wspolnego wnetrza")
        return Rectangle(left, bottom, right, top)

    def cover(self, other):  # prostokat nakrywajacy oba
        """Zadanie 8.1: zwraca najmniejszy prostokat nakrywajacy oba."""
        if not isinstance(other, Rectangle):
            raise TypeError("nakrycie wymaga drugiego prostokata")
        return Rectangle(min(self.x1, other.x1), min(self.y1, other.y1),
                         max(self.x2, other.x2), max(self.y2, other.y2))

    def make4(self):  # zwraca krotke czterech mniejszych
        """Zadanie 8.1: dzieli prostokat na 4 czesci w kolejnosci A, B, C, D.

        A-------B   po podziale  A---+---B
        |       |                |   |   |
        |       |                +---+---+
        |       |                |   |   |
        D-------C                D---+---C
        """
        cx, cy = self.center
        return (Rectangle(self.x1, cy, cx, self.y2),
                Rectangle(cx, cy, self.x2, self.y2),
                Rectangle(cx, self.y1, self.x2, cy),
                Rectangle(self.x1, self.y1, cx, cy))


if __name__ == "__main__":
    # przyklady z docstringow, pelne testy sa w pliku test_rectangles.py
    print(doctest.testmod())
