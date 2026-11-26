#!/usr/bin/env python3
# coding=utf-8

"""
Zestaw 8 - Milosz Tominski

Zadanie 8.1: testy klasy Rectangle w formacie pytest.
"""

import copy
import dataclasses
import math

import pytest

from points import Point
from rectangles import Rectangle


@pytest.fixture
def rect():
    return Rectangle(0, 0, 4, 2)


def test_str_repr(rect):
    assert str(rect) == "[(0, 0), (4, 2)]"
    assert repr(rect) == "Rectangle(0, 0, 4, 2)"
    assert str(Rectangle(-1.5, 0, 0, 0.5)) == "[(-1.5, 0), (0, 0.5)]"
    for item in (rect, Rectangle(-1.5, 0, 0.1, 0.5)):
        assert eval(repr(item), {"Rectangle": Rectangle}) == item


@pytest.mark.parametrize("args", [
    (1, 0, 1, 2), (2, 0, 1, 1), (0, 2, 4, 2), (0, 3, 4, 2), (0, 0, 0, 0),
])
def test_init_wrong_order(args):
    with pytest.raises(ValueError, match="x1 < x2 i y1 < y2"):
        Rectangle(*args)


@pytest.mark.parametrize("args", [
    ("0", 0, 1, 1), (0, None, 1, 1), (True, 0, 1, 1), (0, 0, [1], 1),
])
def test_init_wrong_types(args):
    with pytest.raises(TypeError, match="liczbami"):
        Rectangle(*args)


@pytest.mark.parametrize("args", [
    (math.nan, 0, 1, 1), (0, 0, math.inf, 1), (0, -math.inf, 1, 1),
])
def test_init_not_finite(args):
    with pytest.raises(ValueError, match="skonczone"):
        Rectangle(*args)


def test_eq_hash(rect):
    assert rect == Rectangle(0.0, 0, 4.0, 2)
    assert rect != Rectangle(0, 0, 4, 3)
    assert rect != "[(0, 0), (4, 2)]"
    assert len({rect, Rectangle(0, 0, 4, 2), Rectangle(0, 0, 4, 3)}) == 2


@pytest.mark.parametrize("points", [
    (Point(0, 0), Point(4, 2)),
    [Point(0, 0), Point(4, 2)],
])
def test_from_points(points, rect):
    assert Rectangle.from_points(points) == rect


def test_from_points_uses_cls():

    class Square(Rectangle):
        pass

    square = Square.from_points((Point(0, 0), Point(1, 1)))
    assert isinstance(square, Square)


@pytest.mark.parametrize("points, error, message", [
    (Point(0, 0), TypeError, "listy lub krotki"),
    ({Point(0, 0), Point(4, 2)}, TypeError, "listy lub krotki"),
    ((Point(0, 0),), ValueError, "dwoch punktow"),
    ((Point(0, 0), Point(1, 1), Point(2, 2)), ValueError, "dwoch punktow"),
    (((0, 0), (4, 2)), TypeError, "punktami Point"),
    ((Point(4, 2), Point(0, 0)), ValueError, "x1 < x2"),
])
def test_from_points_errors(points, error, message):
    with pytest.raises(error, match=message):
        Rectangle.from_points(points)


@pytest.mark.parametrize("name, expected", [
    ("left", 0), ("right", 4), ("bottom", 0), ("top", 2),
    ("width", 4), ("height", 2),
    ("topleft", Point(0, 2)), ("bottomleft", Point(0, 0)),
    ("topright", Point(4, 2)), ("bottomright", Point(4, 0)),
    ("pt1", Point(0, 0)), ("pt2", Point(4, 2)), ("center", Point(2, 1)),
])
def test_virtual_attributes(rect, name, expected):
    assert getattr(rect, name) == expected


@pytest.mark.parametrize("name", [
    "left", "right", "bottom", "top", "width", "height", "topleft",
    "bottomleft", "topright", "bottomright", "pt1", "pt2", "center",
    "x1", "y2", "new_attribute",
])
def test_read_only(rect, name):
    with pytest.raises(AttributeError):
        setattr(rect, name, 1)
    if hasattr(rect, name):
        with pytest.raises(AttributeError):
            delattr(rect, name)
    assert rect == Rectangle(0, 0, 4, 2)


def test_center():
    assert Rectangle(0, 0, 1, 1).center == Point(0.5, 0.5)
    center = Rectangle(0.1, 0.2, 0.3, 0.4).center
    assert tuple(center) == pytest.approx((0.2, 0.3))


@pytest.mark.parametrize("args, expected", [
    ((0, 0, 4, 2), "Point(2, 1)"),
    ((0, 0, 3, 2), "Point(1.5, 1)"),
    ((-4, -2, 0, 0), "Point(-2, -1)"),
])
def test_center_keeps_int(args, expected):
    assert repr(Rectangle(*args).center) == expected


def test_huge_rectangle():
    rect = Rectangle(1e308, 0, 1.7e308, 1)
    assert tuple(rect.center) == pytest.approx((1.35e308, 0.5))
    assert len(rect.make4()) == 4
    big = Rectangle(0, 0, 10 ** 400, 10 ** 400)
    assert big.center == Point(10 ** 400 // 2, 10 ** 400 // 2)
    assert big.area() == 10 ** 800


@pytest.mark.parametrize("args", [
    (-1e308, 0, 1e308, 1), (0, -1.5e308, 1, 1e308), (0.5, 0, 10 ** 400, 1),
])
def test_too_big(args):
    with pytest.raises(ValueError, match="za duzy"):
        Rectangle(*args)


@pytest.mark.parametrize("args, expected", [
    ((0, 0, 4, 2), 8), ((-1, -1, 1, 1), 4), ((0, 0, 0.5, 0.5), 0.25),
    ((0.1, 0.1, 0.4, 0.2), 0.03),
])
def test_area(args, expected):
    assert Rectangle(*args).area() == pytest.approx(expected)


def test_move(rect):
    assert rect.move(1, -1) == Rectangle(1, -1, 5, 1)
    assert rect.move(0.5, 0) == Rectangle(0.5, 0, 4.5, 2)
    assert rect.move(0, 0) == rect
    assert rect == Rectangle(0, 0, 4, 2)
    with pytest.raises(TypeError, match="liczbami"):
        rect.move("1", 0)


@pytest.mark.parametrize("other, expected", [
    (Rectangle(3, 1, 9, 9), Rectangle(3, 1, 4, 2)),
    (Rectangle(1, 0.5, 2, 1.5), Rectangle(1, 0.5, 2, 1.5)),
    (Rectangle(-5, -5, 5, 5), Rectangle(0, 0, 4, 2)),
    (Rectangle(0, 0, 4, 2), Rectangle(0, 0, 4, 2)),
])
def test_intersection(rect, other, expected):
    assert rect.intersection(other) == expected
    assert other.intersection(rect) == expected


@pytest.mark.parametrize("other", [
    Rectangle(5, 5, 6, 6), Rectangle(4, 0, 5, 2), Rectangle(0, 2, 4, 3),
])
def test_intersection_empty(rect, other):
    with pytest.raises(ValueError, match="wspolnego wnetrza"):
        rect.intersection(other)


@pytest.mark.parametrize("other, expected", [
    (Rectangle(5, 5, 6, 6), Rectangle(0, 0, 6, 6)),
    (Rectangle(1, 0.5, 2, 1.5), Rectangle(0, 0, 4, 2)),
    (Rectangle(-1, 1, 1, 3), Rectangle(-1, 0, 4, 3)),
])
def test_cover(rect, other, expected):
    assert rect.cover(other) == expected
    assert other.cover(rect) == expected


@pytest.mark.parametrize("method", ["intersection", "cover"])
def test_other_must_be_rectangle(rect, method):
    with pytest.raises(TypeError, match="prostokata"):
        getattr(rect, method)((0, 0, 1, 1))


def test_make4(rect):
    parts = rect.make4()
    assert parts == (Rectangle(0, 1, 2, 2), Rectangle(2, 1, 4, 2),
                     Rectangle(2, 0, 4, 1), Rectangle(0, 0, 2, 1))
    assert repr(parts[0]) == "Rectangle(0, 1, 2, 2)"
    assert sum(part.area() for part in parts) == rect.area()
    whole = parts[0]
    for part in parts[1:]:
        whole = whole.cover(part)
    assert whole == rect
    for i, first in enumerate(parts):
        for second in parts[i + 1:]:
            with pytest.raises(ValueError):
                first.intersection(second)


def test_copy_and_replace(rect):
    assert copy.copy(rect) == rect
    assert copy.deepcopy(rect) == rect
    assert dataclasses.replace(rect, x2=10) == Rectangle(0, 0, 10, 2)
    with pytest.raises(ValueError):
        dataclasses.replace(rect, x2=-1)


if __name__ == "__main__":
    pytest.main(["-v", __file__])
