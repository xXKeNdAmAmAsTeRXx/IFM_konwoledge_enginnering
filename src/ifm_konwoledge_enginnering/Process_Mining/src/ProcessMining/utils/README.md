# utils

Odkrywanie modeli procesów (pm4py) i ich ocena na dzienniku. Modele są zwracane jako `BaseModel`, więc każda funkcja odkrywania daje ten sam typ wyniku.

Rysowanie wymaga Graphviz (`dot`) w systemie.

## Struktura

| Moduł | Zawartość |
|---|---|
| `models.py` | `BaseModel`: wczytanie, benchmark, rysowanie |
| `discovery.py` | `discover_im`, `discover_imf`, `discover_heuristic`, `discover_imf_best` |
| `benchmark.py` | `score_model`, `compare` |

## BaseModel (`models.py`)

| Element | Opis |
|---|---|
| `BaseModel.from_set(source)` | wczytuje `model_normatywny.pnml` z zestawu; etykiety przejść zamienia z nazw na kody (`CR`, `T02`), tak jak w dzienniku z `load_set` |
| `BaseModel.from_pnml(path, name=None)` | wczytuje dowolny model PNML (etykiety bez zmian) |
| `model.benchmark(log)` | słownik metryk, patrz niżej |
| `model.draw(path, rankdir="LR")` | zapisuje sieć jako obraz (np. `.png`) i zwraca ścieżkę |
| `model.relabel(mapping)` | zmienia etykiety przejść według słownika |

Pola: `net`, `initial`, `final` (sieć i znaczniki pm4py), `name`, `params`.

## Odkrywanie (`discovery.py`)

| Funkcja | Algorytm | `params` |
|---|---|---|
| `discover_im(log)` | Inductive Miner (drzewo procesowe → sieć) | — |
| `discover_imf(log, noise_threshold=0.0)` | Inductive Miner z filtrowaniem szumu | `threshold` |
| `discover_heuristic(log)` | Heuristics Miner (sieć heurystyczna → sieć) | — |
| `discover_imf_best(log, thresholds=0.0…1.0, folds=5, seed=42)` | IMf z progiem wybranym walidacją krzyżową | `threshold`, `cv_scores` |

`discover_imf_best` wybiera próg bez etykiet testowych. Dziennik dzielony jest na foldy po sprawach. Na każdym foldzie model uczony jest na pozostałych sprawach, a wynik to prostota × F1 (średnia harmoniczna dopasowania i precyzji) na foldzie testowym. Wynik dla progu to średnia z foldów. Model końcowy uczony jest na całym dzienniku z najlepszym progiem.

## Benchmark (`benchmark.py`)

`score_model(model, log)` zwraca:

| Klucz | Znaczenie |
|---|---|
| `przejścia` | liczba przejść w sieci |
| `dopasowanie` | log fitness (token-based replay) |
| `pasujące przypadki [%]` | odsetek śladów przechodzących przez model |
| `precyzja` | precyzja (token-based replay) |
| `prostota` | prostota sieci (0–1) |

`compare({nazwa: model, ...}, log)` zwraca `DataFrame` z jednym wierszem na model.

## Przykład

```python
from ProcessMining.parsers import load_set
from ProcessMining.utils import BaseModel, compare, discover_im, discover_imf_best

_, log, _, _ = load_set("k12")

reference = BaseModel.from_set("k12")
imf = discover_imf_best(log)
print(compare({"normatywny": reference, "IM": discover_im(log), imf.name: imf}, log).round(3))
reference.draw("out/k12_normatywny.png")
```

Wynik dla k12 (log z `load_set`, domyślne flagi):

| Model | Przejścia | Dopasowanie | Pasujące [%] | Precyzja | Prostota |
|---|---|---|---|---|---|
| normatywny | 31 | 0.974 | 79.9 | 0.855 | 0.641 |
| IM | 61 | 1.000 | 100.0 | 0.228 | 0.605 |
| IMf (najlepszy próg=0.1) | 58 | 0.969 | 69.7 | 0.470 | 0.647 |
| Heuristic | 74 | 0.918 | 7.7 | 0.871 | 0.545 |
