#!/usr/bin/env python3
# coding=utf-8

"""
Zestaw 8 - Milosz Tominski

Testy klasy Point (wersja z @dataclass) w formacie pytest.
"""

import copy
import math
import operator

import pytest

from points import Point, check_coordinate


@pytest.fixture
def p():
    return Point(1, 2)


@pytest.fixture
def q():
    return Point(3, 4)


def test_str_repr(p):
    assert str(p) == "(1, 2)"
    assert repr(Point(0.1, -3)) == "Point(0.1, -3)"
    assert eval(repr(p), {"Point": Point}) == p


@pytest.mark.parametrize("func, expected", [
    (operator.add, Point(4, 6)),
    (operator.sub, Point(-2, -2)),
    (operator.mul, 11),
    (Point.cross, -2),
])
def test_binary(p, q, func, expected):
    assert func(p, q) == expected


def test_unary(p, q):
    assert -p == Point(-1, -2)
    assert abs(q) == q.length() == 5.0
    assert Point(1, 1).length() == pytest.approx(math.sqrt(2))
    x, y = p
    assert (x, y) == (1, 2)


def test_eq_hash(p):
    assert p == Point(1.0, 2.0)
    assert p != Point(2, 1)
    assert p != (1, 2)
    assert len({p, Point(1, 2), Point(2, 1)}) == 2


@pytest.mark.parametrize("x, y", [("1", 2), (None, 1), (True, 1), (1, 1j)])
def test_wrong_types(x, y):
    with pytest.raises(TypeError, match="liczbami"):
        Point(x, y)


@pytest.mark.parametrize("x, y", [(math.nan, 1), (1, math.inf)])
def test_not_finite(x, y):
    with pytest.raises(ValueError, match="skonczone"):
        Point(x, y)


@pytest.mark.parametrize("value, error", [
    ("1", TypeError), (None, TypeError), (False, TypeError),
    (math.nan, ValueError), (-math.inf, ValueError),
])
def test_check_coordinate_errors(value, error):
    with pytest.raises(error):
        check_coordinate(value)


@pytest.mark.parametrize("value", [0, -5, 2.5, 10 ** 400, 1e308])
def test_check_coordinate_ok(value):
    assert check_coordinate(value) is None


@pytest.mark.parametrize("func", [operator.add, operator.sub, operator.mul])
def test_other_must_be_point(p, func):
    with pytest.raises(TypeError):
        func(p, (1, 2))
    with pytest.raises(TypeError, match="drugiego punktu"):
        p.cross((1, 2))


@pytest.mark.parametrize("name", ["x", "y", "z"])
def test_immutable(p, name):
    with pytest.raises(AttributeError):
        setattr(p, name, 5)
    assert p == Point(1, 2)
    assert copy.deepcopy(p) == p


if __name__ == "__main__":
    pytest.main(["-v", __file__])
