# Zestaw 8 - Miłosz Tomiński

Wybrane zadanie: **8.1** - moduł [rectangles.py](rectangles.py), klasa
`Rectangle`, testy w formacie pytest w [test_rectangles.py](test_rectangles.py).

Klasy `Point` ([points.py](points.py)) i `Rectangle` są niezmienne,
zbudowane na `@dataclass(frozen=True)`.

## Testy

```bash
pytest -v
```

Uruchamia testy z plików `test_*.py` oraz doctesty z docstringów
(opcja `--doctest-modules` w [pytest.ini](pytest.ini)).
