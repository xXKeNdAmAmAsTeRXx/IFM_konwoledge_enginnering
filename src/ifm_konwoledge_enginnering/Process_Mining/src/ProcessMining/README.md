# ProcessMining

Pakiet do wczytywania dzienników procesów z zestawów danych, przekształcania ich w formaty pm4py i liczenia statystyk.

Pakiet główny (`ProcessMining/__init__.py`) jest pusty. Publiczne funkcje importuj z podpakietów.

## Struktura

| Moduł | Rola |
|---|---|
| `models/` | klasy danych: `Case`, `Event`, `Commune`, `Activities` |
| `parsers/` | wczytywanie plików, walidacja, DataFrame, XES, statystyki |
| `nb_utils.py` | wyświetlanie statystyk w notatnikach |
| `utils/` | odkrywanie modeli (IM, IMf, heurystyka, wybór progu IMf), `BaseModel`, benchmark; szczegóły w `utils/README.md` |

## API

Z `ProcessMining.parsers`:

| Funkcja / klasa | Opis |
|---|---|
| `load_set(source, save_to=None, *, load_duplicated=False, load_test_records=True)` | wczytuje zestaw i zwraca `(commune, log_df, log, stats)` |
| `resolve_set_dir(source)` | zamienia numer lub nazwę zestawu na katalog |
| `parse_commune(path)` | wczytuje `opis.json` |
| `parse_cases(path, commune, errors)` | wczytuje `sprawy.csv` |
| `parse_events(path, commune, cases, errors)` | wczytuje `zdarzenia.csv` |
| `to_dataframe(cases, events)` | buduje DataFrame zdarzeń |
| `to_event_log(log_df)` | konwertuje DataFrame na `EventLog` pm4py |
| `write_xes(log, path)` | zapisuje dziennik do pliku XES |
| `compute_statistics(log_df, commune, n_duplicate_events=0)` | liczy statystyki |
| `DataError` | błąd danych; atrybut `errors` zawiera listę problemów |

## Przykłady

Zestaw podajesz jako numer (`12`), nazwę (`"k12"`) albo ścieżkę (`Path`):

```python
from pathlib import Path
from ProcessMining.parsers import load_set, DataError

commune, log_df, log, stats = load_set(12)
commune, log_df, log, stats = load_set("k12", save_to=Path("out/k12.xes"))

try:
    load_set("k99")
except ValueError as error:
    print(error)  # unknown set 'k99'; available: k01, k02, ...
```

## nb_utils

`show_stats(stats)` w notatniku wyświetla:

- tabelę podsumowania (sprawy, zdarzenia, pominięte duplikaty, aktywności, pracownicy, okres, warianty, zakończone i niezakończone sprawy),
- tabele jakości danych: `data_quality`, `data_quality_impact`, `incomplete_last_activities`, `system_account_activities` (szczegóły w `parsers/README.md`),
- tabele: zdarzenia na sprawę, top 10 wariantów, nowe sprawy na miesiąc, kanały, wydziały,
- wykresy rozkładów (liczba zdarzeń, czas trwania spraw, wydziały, miesiące, kanały) oraz wykres top 10 wariantów z udziałem skumulowanym.

```python
from ProcessMining.nb_utils import show_stats

show_stats(stats)
```
