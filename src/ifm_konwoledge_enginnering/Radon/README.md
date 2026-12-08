# Projekt 4: radon w domach (PyMC)

## Uruchomienie (etap 1: zadania na 4 pkt, część „Dane”)
```
uv pip install -e .            # pakiet Radon z layoutu src/ (wymaga pyproject.toml)
uv add numpy scipy pandas matplotlib pymc arviz pytest   # zależności zewnętrzne
pytest                         # testy; conftest.py w korzeniu dodaje src/ do sys.path
jupyter lab notebooks/01_modele_wielopoziomowe.ipynb
```
Dane: `przyklad/` (kontrola) i `data/zestawy/k10/` (Pensylwania), standardowe nazwy plików.
Ścieżkę do danych zmienia się w jednej zmiennej `data_path` w pierwszej komórce notebooka.

Etap 2 (zadanie 4.2): `notebooks/02_strategie_laczenia.ipynb`; testy modeli PyMC (`tests/network`) pomijają się, gdy `pymc` nie jest zainstalowany.

Etap 3 (zadanie 4.3): `notebooks/03_uran_i_nachylenia.ipynb` (M3, M4, LOO po domach, bez `test.csv`).
Etap 4 (zadanie 4.4): `notebooks/04_predykcja_i_ocena.ipynb` (kontrola a posteriori, tabela ryzyka, ocena na `test.csv`;
zmienna `chosen` ustawia model wybrany w notebooku 03). Kolejność: 01 → 02 → 03 → 04, każdy na `przyklad/` (kontrola), potem na `data/zestawy/k10`.
