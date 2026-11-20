#!/usr/bin/env python3
# coding=utf-8

"""
Zestaw 7 - Milosz Tominski

Zadanie 7.1: modul fracs, klasa Frac reprezentujaca ulamki.
"""

from math import gcd
import doctest
import math
import operator

__all__ = ["Frac"]


def _is_int(value):
    """Zadanie 7.1: sprawdza, czy wartosc jest typu int (bez bool)."""
    return isinstance(value, int) and not isinstance(value, bool)


def _ratio(value):
    """Zadanie 7.1: zamienia int, float lub Frac na pare (licznik, mianownik).

    >>> _ratio(3), _ratio(0.75), _ratio(Frac(2, 6))
    ((3, 1), (3, 4), (1, 3))
    """
    if _is_int(value):
        return value, 1
    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("nie mozna zamienic nan ani inf na ulamek")
        return value.as_integer_ratio()
    if isinstance(value, Frac):
        return value.x, value.y
    raise TypeError("ulamek mozna utworzyc tylko z int, float lub Frac")


def _coerce(value):
    """Zadanie 7.1: zamienia int lub float na Frac, inne typy na None.

    Metody dzialan zwracaja NotImplemented, gdy _coerce zwroci None,
    wiec Python sprobuje dzialania po stronie drugiego argumentu.
    """
    if isinstance(value, Frac):
        return value
    if _is_int(value) or isinstance(value, float):
        return Frac(value)
    return None


class Frac:
    """Klasa reprezentujaca ulamki.

    >>> a, b = Frac(1, 2), Frac(1, 3)
    >>> a + b, a - b, a * b, a / b
    (Frac(5, 6), Frac(1, 6), Frac(1, 6), Frac(3, 2))
    >>> 1 + a, 1 - b, 3 * b, 1 / a, a + 0.25, 0.5 - b
    (Frac(3, 2), Frac(2, 3), Frac(1, 1), Frac(2, 1), Frac(3, 4), Frac(1, 6))
    >>> a == 0.5, a > b, Frac(6, 2) == 3, sorted([a, 0, b, 0.4])
    (True, True, True, [0, Frac(1, 3), 0.4, Frac(1, 2)])
    >>> Frac(0.4), Frac(0.4).limit_denominator(1000)
    (Frac(3602879701896397, 9007199254740992), Frac(2, 5))
    >>> Frac(3.14159).limit_denominator(1000)
    Frac(355, 113)
    >>> print(Frac(6, -4), Frac(4, 2), f"{b:.3f}", float(a), {0.5} == {a})
    -3/2 2 0.333 0.5 True
    >>> Frac(1, 0)
    Traceback (most recent call last):
        ...
    ValueError: mianownik nie moze byc zerem
    """

    def __init__(self, x=0, y=1):
        """Zadanie 7.1: tworzy skrocony ulamek x/y z liczb int, float, Frac."""
        (a, b), (c, d) = _ratio(x), _ratio(y)
        if c == 0:
            raise ValueError("mianownik nie moze byc zerem")
        num, den = a * d, b * c
        divisor = gcd(num, den) if den > 0 else -gcd(num, den)
        self.x = num // divisor
        self.y = den // divisor

    def __setattr__(self, name, value):
        """Zadanie 7.1: pozwala ustawic x i y tylko raz, w __init__."""
        if name not in ("x", "y") or hasattr(self, name):
            raise AttributeError("ulamek jest niezmienny")
        super().__setattr__(name, value)

    def __delattr__(self, name):
        """Zadanie 7.1: blokuje usuwanie atrybutow ulamka."""
        raise AttributeError("ulamek jest niezmienny")

    def __str__(self):  # zwraca "x/y" lub "x" dla y=1
        """Zadanie 7.1: zwraca napis "x/y" albo "x" dla y = 1."""
        return str(self.x) if self.y == 1 else f"{self.x}/{self.y}"

    def __repr__(self):  # zwraca "Frac(x, y)"
        """Zadanie 7.1: zwraca napis "Frac(x, y)"."""
        return f"Frac({self.x}, {self.y})"

    def _compare(self, other, op):
        """Zadanie 7.1: porownuje ulamek z Frac, int lub float operatorem."""
        if isinstance(other, float) and not math.isfinite(other):
            return op(0, other)
        if (other := _coerce(other)) is None:
            return NotImplemented
        return op(self.x * other.y, other.x * self.y)

    def __eq__(self, other):
        """Zadanie 7.1: sprawdza rownosc ulamkow, takze z int i float."""
        return self._compare(other, operator.eq)

    def __ne__(self, other):
        """Zadanie 7.1: sprawdza, czy ulamki sa rozne."""
        return not self == other

    def __lt__(self, other):
        """Zadanie 7.1: sprawdza, czy ulamek jest mniejszy."""
        return self._compare(other, operator.lt)

    def __le__(self, other):
        """Zadanie 7.1: sprawdza, czy ulamek jest mniejszy lub rowny."""
        return self._compare(other, operator.le)

    def __gt__(self, other):
        """Zadanie 7.1: sprawdza, czy ulamek jest wiekszy (potrzebne z int)."""
        return self._compare(other, operator.gt)

    def __ge__(self, other):
        """Zadanie 7.1: sprawdza, czy ulamek jest wiekszy lub rowny."""
        return self._compare(other, operator.ge)

    def __add__(self, other):  # frac1+frac2, frac+int
        """Zadanie 7.1: zwraca sume ulamkow."""
        if (other := _coerce(other)) is None:
            return NotImplemented
        return Frac(self.x * other.y + other.x * self.y, self.y * other.y)

    __radd__ = __add__              # int+frac

    def __sub__(self, other):  # frac1-frac2, frac-int
        """Zadanie 7.1: zwraca roznice ulamkow."""
        if (other := _coerce(other)) is None:
            return NotImplemented
        return Frac(self.x * other.y - other.x * self.y, self.y * other.y)

    def __rsub__(self, other):      # int-frac
        """Zadanie 7.1: odejmowanie z liczba po lewej stronie."""
        # tutaj self jest frac, a other jest int!
        if (other := _coerce(other)) is None:
            return NotImplemented
        return Frac(self.y * other - self.x, self.y)

    def __mul__(self, other):  # frac1*frac2, frac*int
        """Zadanie 7.1: zwraca iloczyn ulamkow."""
        if (other := _coerce(other)) is None:
            return NotImplemented
        return Frac(self.x * other.x, self.y * other.y)

    __rmul__ = __mul__              # int*frac

    def __div__(self, other):  # frac1/frac2, frac/int, Py2
        """Zadanie 7.1: dzielenie z Pythona 2, to samo co __truediv__."""
        return self.__truediv__(other)

    def __rdiv__(self, other):  # int/frac, Py2
        """Zadanie 7.1: dzielenie z Pythona 2, to samo co __rtruediv__."""
        return self.__rtruediv__(other)

    def __truediv__(self, other):  # frac1/frac2, frac/int, Py3
        """Zadanie 7.1: zwraca iloraz ulamkow."""
        if (other := _coerce(other)) is None:
            return NotImplemented
        if other.x == 0:
            raise ZeroDivisionError("dzielenie przez ulamek zerowy")
        return self * ~other

    def __rtruediv__(self, other):  # int/frac, Py3
        """Zadanie 7.1: dzielenie z liczba po lewej stronie."""
        if (other := _coerce(other)) is None:
            return NotImplemented
        return other / self

    def __floordiv__(self, other):  # frac1 // frac2
        """Zadanie 7.1: zwraca czesc calkowita ilorazu (int)."""
        if (other := _coerce(other)) is None:
            return NotImplemented
        quotient = self / other
        return quotient.x // quotient.y

    def __rfloordiv__(self, other):  # int // frac
        """Zadanie 7.1: dzielenie calkowite z liczba po lewej stronie."""
        if (other := _coerce(other)) is None:
            return NotImplemented
        return other // self

    def __mod__(self, other):  # frac1 % frac2
        """Zadanie 7.1: zwraca reszte z dzielenia, znak jak u dzielnika."""
        if (other := _coerce(other)) is None:
            return NotImplemented
        return self - other * (self // other)

    def __rmod__(self, other):  # int % frac
        """Zadanie 7.1: reszta z dzielenia z liczba po lewej stronie."""
        if (other := _coerce(other)) is None:
            return NotImplemented
        return other % self

    def __divmod__(self, other):  # divmod(frac1, frac2)
        """Zadanie 7.1: zwraca pare (frac1 // frac2, frac1 % frac2)."""
        if (other := _coerce(other)) is None:
            return NotImplemented
        return self // other, self % other

    def __rdivmod__(self, other):  # divmod(int, frac)
        """Zadanie 7.1: divmod z liczba po lewej stronie."""
        if (other := _coerce(other)) is None:
            return NotImplemented
        return divmod(other, self)

    def __pow__(self, n):  # frac ** n, n calkowite
        """Zadanie 7.1: zwraca potege ulamka o wykladniku calkowitym."""
        if not _is_int(n):
            return NotImplemented
        if n < 0:
            return (~self) ** -n
        return Frac(self.x ** n, self.y ** n)

    # operatory jednoargumentowe
    def __pos__(self):  # +frac = (+1)*frac
        """Zadanie 7.1: zwraca ten sam ulamek."""
        return self

    def __neg__(self):  # -frac = (-1)*frac
        """Zadanie 7.1: zwraca ulamek przeciwny."""
        return Frac(-self.x, self.y)

    def __invert__(self):  # odwrotnosc: ~frac
        """Zadanie 7.1: zwraca odwrotnosc ulamka."""
        if self.x == 0:
            raise ZeroDivisionError("zero nie ma odwrotnosci")
        return Frac(self.y, self.x)

    def __abs__(self):  # abs(frac)
        """Zadanie 7.1: zwraca wartosc bezwzgledna ulamka."""
        return Frac(abs(self.x), self.y)

    def __int__(self):  # int(frac), obcina w strone zera
        """Zadanie 7.1: zamienia ulamek na int, obcinajac w strone zera."""
        whole = abs(self.x) // self.y
        return whole if self.x >= 0 else -whole

    def __trunc__(self):  # math.trunc(frac)
        """Zadanie 7.1: obcina ulamek w strone zera, tak jak int()."""
        return int(self)

    def __floor__(self):  # math.floor(frac)
        """Zadanie 7.1: zwraca podloge ulamka, dokladnie, bez float."""
        return self.x // self.y

    def __ceil__(self):  # math.ceil(frac)
        """Zadanie 7.1: zwraca sufit ulamka, dokladnie, bez float."""
        return -(-self.x // self.y)

    def __format__(self, spec):  # f"{frac:.3f}"
        """Zadanie 7.1: formaty liczbowe jak dla float, pozostale dla "x/y"."""
        if spec and spec[-1] in "eEfFgGn%":
            return format(float(self), spec)
        return format(str(self), spec)

    def __float__(self):  # float(frac)
        """Zadanie 7.1: zamienia ulamek na float."""
        return self.x / self.y

    def __bool__(self):  # bool(frac), if frac:
        """Zadanie 7.1: zero jest falszem, jak dla innych liczb."""
        return self.x != 0

    def limit_denominator(self, max_denominator=1000000):
        """Zadanie 7.1: najblizszy ulamek o mianowniku <= max_denominator."""
        if not _is_int(max_denominator):
            raise TypeError("max_denominator musi byc typu int")
        if max_denominator < 1:
            raise ValueError("max_denominator musi byc >= 1")
        if self.y <= max_denominator:
            return self
        p0, q0, p1, q1 = 0, 1, 1, 0
        n, d = self.x, self.y
        while True:
            a = n // d
            q2 = q0 + a * q1
            if q2 > max_denominator:
                break
            p0, q0, p1, q1 = p1, q1, p0 + a * p1, q2
            n, d = d, n - a * d
        k = (max_denominator - q0) // q1
        bound1 = Frac(p0 + k * p1, q0 + k * q1)
        bound2 = Frac(p1, q1)
        return bound2 if abs(bound2 - self) <= abs(bound1 - self) else bound1

    def __hash__(self):
        """Zadanie 7.1: zwraca hash zgodny z rownymi mu int i float."""
        if self.y == 1:
            return hash(self.x)
        try:
            approx = float(self)
        except OverflowError:
            return hash((self.x, self.y))
        return hash(approx) if self == approx else hash((self.x, self.y))
        # w Pythonie set([2]) == set([2.0])
        # chcemy set([2]) == set([Frac(2)])


if __name__ == "__main__":
    # przyklady z docstringow, pelne testy sa w pliku test_fracs.py
    print(doctest.testmod())
