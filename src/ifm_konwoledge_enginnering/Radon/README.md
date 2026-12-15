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


Radon/                                  (folder projektu; u Ciebie ...\src\ifm_konwoledge_enginnering\Radon)
├── conftest.py                         dodaje src/ do sys.path dla pytest
├── README.md                           instrukcja uruchomienia
├── projekt4.pdf                        instrukcja zadania
├── przyklad/                           dane syntetyczne z wynikami kontrolnymi (6 plików)
├── data/zestawy/k10/                   Twoja Pensylwania (6 plików)
├── notebooks/
│   ├── 01_modele_wielopoziomowe.ipynb      zad. 4.1
│   ├── 02_strategie_laczenia.ipynb         zad. 4.2
│   ├── 03_uran_i_nachylenia.ipynb          zad. 4.3
│   ├── 04_predykcja_i_ocena.ipynb          zad. 4.4
│   ├── 05_sasiedztwo_i_moran.ipynb         zad. 6.1
│   ├── 06_bym2.ipynb                       zad. 6.2
│   └── 07_uran_a_efekt_przestrzenny.ipynb  zad. 6.3
├── src/Radon/
│   ├── models/        same dataclassy (bez logiki)
│   ├── parsing/       wczytywanie i walidacja plików
│   │   └── util/      drobne narzędzia (CSV, JSON, błędy, liczby)
│   ├── algorithms/    czyste funkcje numpy/scipy
│   └── network/       modele PyMC i predykcja naiwna
└── tests/             lustro struktury src/ (+ integration/)
