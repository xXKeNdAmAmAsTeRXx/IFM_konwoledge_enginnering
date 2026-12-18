# Process Mining

Eksploracja procesów na dziennikach obsługi spraw (przykład: gmina, wniosek o pozwolenie środowiskowe WABO).

## Pojęcia kluczowe

- **Sprawa (case)**: jedno zgłoszenie obsługiwane w urzędzie, identyfikowane przez `CaseID`, np. `S17701`.
- **Zdarzenie (event)**: jedna czynność wykonana na sprawie przez pracownika (`Resource`) w określonym czasie (`Timestamp`).
- **Aktywność (activity)**: krok procesu z kodem, np. `T02` lub `CR` (potwierdzenie odbioru). Definicje są w `opis.json`.
- **Zestaw (set)**: komplet danych jednej gminy, np. `k12`. Każdy zestaw leży w `data/zestawy/<nazwa>/`.
- **Wariant**: unikalna, uporządkowana sekwencja aktywności w sprawie, np. `CR > T02 > T04 > T05 > T06 > T10`.
- **Model normatywny**: wzorcowy przebieg procesu (`model_normatywny.pnml`), do porównania z rzeczywistym.

## Szybki start

```python
from ProcessMining.parsers import load_set

commune, log_df, log, stats = load_set("k12")
print(stats["n_cases"], stats["n_variants"])  # 1331 136
```

`load_set` zwraca:

| Element | Typ | Zawartość |
|---|---|---|
| `commune` | `Commune` | opis gminy i aktywności |
| `log_df` | `pandas.DataFrame` | zdarzenia w formacie pm4py |
| `log` | `EventLog` | dziennik pm4py |
| `stats` | `dict` | statystyki (liczba spraw, wariantów, czasy trwania itd.) |

Opcjonalnie `load_set("k12", save_to=Path("k12.xes"))` zapisuje dziennik w formacie XES.

### Flagi

| Flaga | Domyślnie | Znaczenie |
|---|---|---|
| `load_duplicated` | `False` | `False`: duplikaty zdarzeń są pomijane. `True`: duplikaty zostają w dzienniku. |
| `load_test_records` | `True` | `False`: usuwa sprawy prowadzone przez konto testowe razem z ich zdarzeniami oraz zdarzenia wykonane przez konta testowe. |
| `load_completed_only` | `False` | `True`: zostawia tylko sprawy zakończone (ostatnia aktywność należy do `endActivitiesCodes`). Stosowane po pozostałych flagach. |

```python
commune, log_df, log, stats = load_set("k12", load_duplicated=True, load_test_records=False)
commune, log_df, log, stats = load_set("k12", load_completed_only=True)
```

Statystyki `n_duplicate_events` i `data_quality` zawsze opisują dane z plików, niezależnie od flag.

## Pliki zestawu

| Plik | Zawartość | Kolumny / klucze |
|---|---|---|
| `opis.json` | opis gminy, aktywności, kanały, wydziały, konta systemowe | `meta`, `activities`, `start_activities`, `end_activities`, `channels`, `departments`, `system_accounts` |
| `sprawy.csv` | sprawy | `CaseID`, `Deadline`, `Department`, `Responsible`, `Channel` |
| `zdarzenia.csv` | zdarzenia | `Resource`, `CaseID`, `EventID`, `Activity`, `Timestamp`, `Group` |

## Przepływ danych

```
opis.json ──► parse_commune ──► Commune ─────────────┐
sprawy.csv ─► parse_cases ───► Case ──┐              │
zdarzenia.csv ► parse_events ► Event ─┴► to_dataframe ► to_event_log ► EventLog
                                                       └► compute_statistics ► stats
```

Szczegóły w kartach pakietu:

- [`src/ProcessMining/README.md`](src/ProcessMining/README.md): API i `nb_utils`
- [`src/ProcessMining/models/README.md`](src/ProcessMining/models/README.md): modele danych
- [`src/ProcessMining/parsers/README.md`](src/ProcessMining/parsers/README.md): parsery i statystyki
