# parsers

Wczytują pliki zestawu, sprawdzają je i przekształcają w modele, DataFrame, dziennik pm4py i statystyki.

## Moduły

| Moduł | Funkcja | Wejście → wyjście |
|---|---|---|
| `sets.py` | `resolve_set_dir(source)`, `available_sets()` | numer / nazwa / `Path` → katalog zestawu |
| `commune.py` | `parse_commune(path)` | `opis.json` → `Commune` |
| `cases.py` | `parse_cases(path, commune, errors)` | `sprawy.csv` → `dict[int, Case]` |
| `events.py` | `parse_events(path, commune, cases, errors, duplicates=None, keep_duplicates=False)` | `zdarzenia.csv` → `list[Event]` |
| `common.py` | pomocnicze: `read_rows`, `require`, `parse_case_id`, `parse_timestamp`, `is_valid_resource`, `is_test_account`, `check_known`, `duplicates` | — |
| `dataframe.py` | `to_dataframe`, `to_event_log`, `write_xes` | modele → DataFrame → `EventLog` → XES |
| `statistics.py` | `compute_statistics(log_df, commune, n_duplicate_events=0)` | DataFrame → `dict` |
| `quality.py` | `compute_quality_tables`, `drop_duplicate_events`, `drop_test_records` | zdarzenia → tabele jakości danych; usuwanie duplikatów i kont testowych |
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
- `Responsible` musi być osobą (`U<liczba>`), kontem systemowym albo kontem testowym.

## Zdarzenia (`events.py`)

- Kolumny: `Resource`, `CaseID`, `EventID`, `Activity`, `Timestamp`, `Group`.
- `Activity` to **nazwa** aktywności z `opis.json`, zamieniana na kod. Nieznana nazwa jest błędem.
- `CaseID` musi istnieć w `sprawy.csv`. `EventID` musi być liczbą.
- `Group` równe `EMPTY` zamienia się na `None`.
- Duplikat to zdarzenie o tej samej sprawie, aktywności, znaczniku czasu, wykonawcy i grupie co wcześniejsze. Domyślnie (`keep_duplicates=False`) jest pomijany z ostrzeżeniem `UserWarning`. Przy `keep_duplicates=True` zostaje, a jego liczba trafia do `duplicates`.

## Format czasu

`Timestamp` i `Deadline` mają format `%Y-%m-%d %H:%M:%S`, np. `2021-09-21 11:01:58`.

## Konta testowe

Konto testowe to nazwa zawierająca „test” (bez względu na wielkość liter), np. `TEST`, `test`. Sprawa jest sprawą testową, gdy wszystkie jej zdarzenia wykonało konto testowe. Samo odpowiedzialne konto testowe nie wystarcza.

- `load_set(..., load_test_records=False)` usuwa sprawy testowe razem z ich zdarzeniami oraz pojedyncze zdarzenia wykonane przez konta testowe.
- Tabela `data_quality` zawsze liczy dane z plików, niezależnie od flag.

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

- `to_dataframe` tworzy kolumny: `case:concept:name`, `concept:name`, `time:timestamp`, `org:resource`, `org:group`, `eventId`, `case:channel`, `case:department`, `case:responsible`, `case:deadline`. Zdarzenia są sortowane po sprawie, czasie i `EventID`.
- `to_event_log` zwraca `EventLog` pm4py.
- `write_xes` tworzy brakujące katalogi i zapisuje plik XES klasycznym eksporterem pm4py (`line_by_line`), niezależnie od opcjonalnych backendów.

## Sprawy zakończone

`load_set(..., load_completed_only=True)` zostawia tylko sprawy, których ostatnia aktywność (po czasie i `EventID`) należy do `endActivitiesCodes` z `opis.json`. Flaga działa po pozostałych flagach. Domyślnie wyłączona.

## Jakość danych (`quality.py`)

`load_set` liczy jakość danych na **całym zbiorze z plików**, przed zastosowaniem flag. Wynik trafia do `stats`:

| Klucz | Zawartość |
|---|---|
| `data_quality` | DataFrame `check`, `count`: `duplicate_events`, `test_account_events`, `test_account_cases`, `incomplete_cases`, `same_timestamp_events`, `system_account_events` |
| `data_quality_impact` | DataFrame `step`, `cases`, `variants`, `fit_share`, `fit_complete_share`: wpływ kolejnych kroków czyszczenia i scenariusza bez kont systemowych na warianty i zgodność z modelem normatywnym |
| `incomplete_last_activities` | DataFrame `last_activity`, `cases`: ostatnia aktywność spraw niekompletnych |
| `system_account_activities` | DataFrame `account`, `activity`, `events`: co robią konta systemowe |

Zgodność (`fit_*`) liczona jest token-based replay na `model_normatywny.pnml` z katalogu zestawu. Gdy pliku modelu nie ma, `data_quality_impact` jest pusty. Sprawy niekompletne nie osiągają znacznika końcowego, więc nie przechodzą przez model; dlatego `fit_complete_share` jest miarą najbardziej miarodajną.

## Statystyki (`statistics.py`)

`compute_statistics` zwraca słownik na podstawie załadowanego logu (więc flagi wpływają na wynik). Najważniejsze klucze:

| Klucz | Zawartość |
|---|---|
| `n_cases`, `n_events`, `n_activities`, `n_employees` | liczności (bez kont systemowych w `n_employees`) |
| `n_duplicate_events` | liczba zdarzeń będących duplikatami w pliku (dla k12: 22) |
| `period` | pierwszy i ostatni czas zdarzenia |
| `n_variants` | liczba wariantów |
| `top_variants` | 10 najczęstszych wariantów z udziałami |
| `n_completed_cases`, `n_incomplete_cases` | sprawy kończące się aktywnością końcową lub nie |
| `duration_histogram` | histogram czasu trwania spraw w dniach (bez zerowych) |
| `events_per_case`, `new_cases_per_month`, `channels`, `departments` | tabele rozkładów |
