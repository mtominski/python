# Zestaw 7 - Miłosz Tomiński

Wybrane zadania:

- **7.1** - moduł [fracs.py](fracs.py), klasa `Frac`,
  testy w [test_fracs.py](test_fracs.py),
- **7.6** - moduł [iterators.py](iterators.py), iteratory nieskończone,
  testy w [test_iterators.py](test_iterators.py).

Każdy iterator z 7.6 jest w trzech wersjach: klasa z metodami `__iter__`
i `__next__`, funkcja generatora oraz `itertools` lub `iter()` ze strażnikiem.

## Testy

```bash
python3 -m unittest discover -v
```

Uruchamia wszystkie testy `unittest` razem z doctestami z docstringów.
Testy jednego modułu: `python3 test_fracs.py` lub `python3 test_iterators.py`.
