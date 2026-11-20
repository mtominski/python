#!/usr/bin/env python3
# coding=utf-8

"""
Zestaw 7 - Milosz Tominski

Zadanie 7.6: testy modulu iterators.
"""

from collections import Counter, deque
from itertools import islice
import doctest
import random
import unittest

import iterators
from iterators import (DIRECTIONS, DirectionIterator, WeekDayIterator,
                       ZeroOneIterator, direction_generator, direction_iter,
                       week_day_generator, week_day_itertools,
                       zero_one_generator, zero_one_itertools)


class TestIterators(unittest.TestCase):

    def setUp(self):
        self.zero_one = (ZeroOneIterator, zero_one_generator,
                         zero_one_itertools)
        self.week_days = (WeekDayIterator, week_day_generator,
                          week_day_itertools)
        self.directions = (DirectionIterator, direction_generator,
                           direction_iter)

    def check_infinite(self, iterator):
        self.assertIs(iter(iterator), iterator)
        deque(islice(iterator, 100000), maxlen=0)
        next(iterator)

    def test_zero_one(self):
        for make in self.zero_one:
            with self.subTest(variant=make.__name__):
                self.assertEqual(list(islice(make(), 10)), [0, 1] * 5)
                self.assertEqual(sum(islice(make(), 10001)), 5000)
                self.check_infinite(make())

    def test_week_days(self):
        expected = list(range(7)) * 3 + [0, 1]
        for make in self.week_days:
            with self.subTest(variant=make.__name__):
                self.assertEqual(list(islice(make(), 23)), expected)
                counts = Counter(islice(make(), 7000))
                self.assertEqual(counts, Counter({day: 1000
                                                  for day in range(7)}))
                self.check_infinite(make())

    def test_directions(self):
        sequences = []
        for make in self.directions:
            with self.subTest(variant=make.__name__):
                walk = list(islice(make(random.Random(42)), 4000))
                sequences.append(walk)
                self.assertTrue(set(walk) <= set(DIRECTIONS))
                counts = Counter(walk)
                self.assertEqual(set(counts), set(DIRECTIONS))
                for direction in DIRECTIONS:
                    self.assertTrue(900 < counts[direction] < 1100)
                self.assertIn(next(make()), DIRECTIONS)
                self.check_infinite(make())
        self.assertEqual(sequences[0], sequences[1])
        self.assertEqual(sequences[0], sequences[2])

    def test_independent_iterators(self):
        for make in self.zero_one + self.week_days:
            with self.subTest(variant=make.__name__):
                first, second = make(), make()
                next(first)
                next(first)
                self.assertEqual(next(second), 0)

    def test_invalid_arguments(self):
        for make in self.directions:
            for rng in ("abc", 5, None):
                with self.subTest(variant=make.__name__, rng=rng):
                    self.assertRaisesRegex(TypeError, "choice", make, rng)

    def test_all(self):
        for name in iterators.__all__:
            with self.subTest(name=name):
                self.assertTrue(hasattr(iterators, name))

    def tearDown(self):
        pass


def load_tests(loader, tests, ignore):
    """Zadanie 7.6: dolacza doctesty modulu iterators do testow unittest."""
    tests.addTests(doctest.DocTestSuite(iterators))
    return tests


if __name__ == "__main__":
    # uruchamia wszystkie testy
    unittest.main(verbosity=2)
