# models

Klasy danych (`dataclass`) opisujące sprawy, zdarzenia i gminę. Nie zawierają logiki wczytywania.

## Case (`Case.py`)

Sprawa z pliku `sprawy.csv`.

| Pole | Typ | Opis |
|---|---|---|
| `caseId` | `int` | numer sprawy bez prefiksu `S` (`S17701` → `17701`) |
| `channel` | `str` | kanał wpływu, np. `Internet`, `Desk` |
| `department` | `str` | wydział, np. `General` |
| `responsible` | `str` | osoba odpowiedzialna, np. `U404` |
| `deadline` | `datetime` | termin sprawy |

## Event (`Event.py`)

Zdarzenie z pliku `zdarzenia.csv`.

| Pole | Typ | Opis |
|---|---|---|
| `eventId` | `int` | numer zdarzenia |
| `caseId` | `int` | numer sprawy, do której należy zdarzenie |
| `activityCode` | `str` | kod aktywności, np. `T06` |
| `timeStamp` | `datetime` | czas wykonania |
| `resource` | `str` | wykonawca, np. `U607` lub konto systemowe |
| `group` | `str \| None` | grupa; `None`, gdy w pliku jest `EMPTY` |

## Commune (`Commune.py`)

Opis gminy z pliku `opis.json`.

| Pole | Typ | Opis |
|---|---|---|
| `name` | `str` | nazwa, np. `Gmina k12` |
| `set` | `str` | identyfikator zestawu, np. `k12` |
| `activities` | `Activities` | słowniki kod ↔ nazwa |
| `startActivitiesCodes` | `list[str]` | kody aktywności początkowych |
| `endActivitiesCodes` | `list[str]` | kody aktywności końcowych |
| `channels` | `list[str]` | dozwolone kanały |
| `departments` | `list[str]` | dozwolone wydziały |
| `systemAccounts` | `list[str]` | konta systemowe |
| `resource` | `str` | pole niewypełniane przez parser (zawsze `""`) |

## Activities (`Acitivities.py`)

Dwukierunkowe słowniki aktywności. Nazwa pliku zawiera literówkę (`Acitivities`); klasa nazywa się poprawnie `Activities`.

| Metoda | Zwraca |
|---|---|
| `code_to_name(code)` | nazwę aktywności albo `None` |
| `name_to_code(name)` | kod aktywności albo `None` |

```python
commune.activities.code_to_name("T02")  # "T02 Check confirmation of receipt"
```
