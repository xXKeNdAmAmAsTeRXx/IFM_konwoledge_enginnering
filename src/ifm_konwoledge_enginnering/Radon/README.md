# Projekt 4: radon w domach (PyMC)

## Uruchomienie (etap 1: zadania na 4 pkt, część „Dane”)
```
uv pip install -e .            # pakiet Radon z layoutu src/ (wymaga pyproject.toml)
uv add pandas numpy matplotlib pytest   # zależności zewnętrzne (PyMC i ArviZ dojdą w etapie 2)
pytest                         # testy; conftest.py w korzeniu dodaje src/ do sys.path
jupyter lab notebooks/01_modele_wielopoziomowe.ipynb
```
Dane: `przyklad/` (kontrola) i `data/zestawy/k10/` (Pensylwania), standardowe nazwy plików.
Ścieżkę do danych zmienia się w jednej zmiennej `data_path` w pierwszej komórce notebooka.
