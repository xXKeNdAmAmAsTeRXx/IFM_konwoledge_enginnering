# parsers

Wczytują pliki zestawu, sprawdzają je i przekształcają w modele, DataFrame, dziennik pm4py i statystyki.

## Moduły

| Moduł | Funkcja | Wejście → wyjście |
|---|---|---|
| `sets.py` | `resolve_set_dir(source)`, `available_sets()` | numer / nazwa / `Path` → katalog zestawu |
| `commune.py` | `parse_commune(path)` | `opis.json` → `Commune` |
| `cases.py` | `parse_cases(path, commune, errors)` | `sprawy.csv` → `dict[int, Case]` |
| `events.py` | `parse_events(path, commune, cases, errors)` | `zdarzenia.csv` → `list[Event]` |
| `common.py` | pomocnicze: `read_rows`, `require`, `parse_case_id`, `parse_timestamp`, `is_valid_resource`, `check_known`, `duplicates` | — |
| `dataframe.py` | `to_dataframe`, `to_event_log`, `write_xes` | modele → DataFrame → `EventLog` → XES |
| `statistics.py` | `compute_statistics(log_df, commune, n_duplicate_events=0)` | DataFrame → `dict` |
| `quality.py` | `compute_data_quality(cases, events, commune, n_duplicate_events)`, `drop_test_records(cases, events, commune)` | dane z plików → DataFrame `data_quality`; usuwanie kont testowych |
| `errors.py` | `DataError` | lista komunikatów w `.errors` |

## Zestaw (`sets.py`)

- Numer `12` i nazwa `"k12"` oznaczają ten sam katalog `data/zestawy/k12/`. Nazwa musi mieć postać `k<liczba>`.
- Brakujący plik zgłasza `DataError` z listą brakujących plików.
- Nieznany zestaw zgłasza `ValueError` z listą dostępnych zestawów.

## Opis gminy (`commune.py`)

- Wymagane klucze: `meta` (z `name`, `set`), `activities`, `start_activities`, `end_activities`, `channels`, `departments`, `system_accounts`.
- Sprawdza: kody i nazwy aktywności są unikalne, aktywności początkowe i końcowe istnieją w `activities`, kanały, wydziały i konta nie mają duplikatów.

## Sprawy (`cases.py`)

- Kolumny: `CaseID`, `Deadline`, `Department`, `Responsible`, `Channel`.
- `CaseID` musi mieć postać `S<liczba>`. Duplikaty są błędem.
- `Department` i `Channel` muszą być w `opis.json`.
- `Responsible` musi być osobą (`U<liczba>`), kontem systemowym albo `test`.

## Zdarzenia (`events.py`)

- Kolumny: `Resource`, `CaseID`, `EventID`, `Activity`, `Timestamp`, `Group`.
- `Activity` to **nazwa** aktywności z `opis.json`, zamieniana na kod. Nieznana nazwa jest błędem.
- `CaseID` musi istnieć w `sprawy.csv`. `EventID` musi być liczbą.
- `Group` równe `EMPTY` zamienia się na `None`.
- Dokładny duplikat (ta sama sprawa, aktywność, czas i wykonawca) jest domyślnie pomijany z ostrzeżeniem `UserWarning`. Nie jest to błąd. Argument `keep_duplicates=True` zachowuje duplikaty. Liczba duplikatów trafia do `stats["n_duplicate_events"]` niezależnie od tego argumentu.

## Konta testowe

Konto testowe to wartość, która nie jest numerem `U<liczba>` i nie jest kontem systemowym z `opis.json` (np. `TEST`, `test`). Parsery je przepuszczają, a statystyki liczą je w `data_quality`. Flaga `load_test_records=False` w `load_set` usuwa je przed zbudowaniem DataFrame (sprawy z kontem testowym jako odpowiedzialnym razem z ich zdarzeniami oraz zdarzenia wykonane przez konta testowe). `data_quality` nadal opisuje dane z plików.

## Format czasu

`Timestamp` i `Deadline` mają format `%Y-%m-%d %H:%M:%S`, np. `2021-09-21 11:01:58`.

## Błędy

Parsery spraw i zdarzeń zbierają błędy zamiast przerywać po pierwszym. Na końcu `load_set` zgłasza `DataError`, a komunikaty mają postać `<plik>:<wiersz>: <opis>`.

```python
from ProcessMining.parsers import DataError, load_set

try:
    load_set("k12")
except DataError as error:
    for message in error.errors:
        print(message)
```

## Dataframe i XES (`dataframe.py`)

- `to_dataframe` tworzy kolumny: `case:concept:name`, `concept:name`, `time:timestamp`, `org:resource`, `org:group`, `eventId`, `case:channel`, `case:department`, `case:responsible`, `case:deadline`.
- `to_event_log` zwraca `EventLog` pm4py.
- `write_xes` tworzy brakujące katalogi i zapisuje plik XES.

## Statystyki (`statistics.py`)

`compute_statistics` zwraca słownik. Najważniejsze klucze:

| Klucz | Zawartość |
|---|---|
| `n_cases`, `n_events`, `n_activities`, `n_employees` | liczności (bez kont systemowych w `n_employees`) |
| `n_duplicate_events` | liczba zdarzeń pominiętych jako duplikaty (dla k12: 22) |
| `data_quality` | DataFrame `check`, `count`: `duplicate_events`, `test_account_events`, `test_account_cases` (dla k12: 22, 25, 7) |
| `period` | pierwszy i ostatni czas zdarzenia |
| `n_variants` | liczba wariantów |
| `top_variants` | 10 najczęstszych wariantów z udziałami |
| `n_completed_cases`, `n_incomplete_cases` | sprawy kończące się aktywnością końcową lub nie |
| `duration_histogram` | histogram czasu trwania spraw w dniach (bez zerowych) |
| `events_per_case`, `new_cases_per_month`, `channels`, `departments` | tabele rozkładów |
