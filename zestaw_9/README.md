# Zestaw 9 - Miłosz Tomiński

Wybrane zadanie: **9.3** - gra Snake w pygame, ze wszystkimi dodatkami
(owoce odżywcze i trujące, przyspieszanie, wąż rośnie i się skraca).

- [snake.py](snake.py) - logika gry bez pygame, stan jako
  `@dataclass(frozen=True)`, każda klatka zwraca nowy stan
- [game.py](game.py) - okno gry, klasa `Game` jak w przykładzie z wykładu

## Gra

```bash
python3 game.py
```

Strzałki skręcają, R zaczyna od nowa, Q lub Esc kończy program.
Zielony owoc daje punkt i wydłuża węża, fioletowy zabiera punkt
i skraca węża. Gra kończy się po 90 sekundach, po zawróceniu,
po ugryzieniu własnego ogona albo gdy trucizna zje całego węża.

## Testy

```bash
pytest -v
```

Testy logiki są w [test_snake.py](test_snake.py), testy okna
w [test_game.py](test_game.py) (bez ekranu, sterownik SDL `dummy`).
