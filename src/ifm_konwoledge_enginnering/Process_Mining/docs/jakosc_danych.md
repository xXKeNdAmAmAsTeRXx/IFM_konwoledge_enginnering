# Jakość danych: zestaw k12

Raport opisuje problemy jakości danych znalezione w zestawie `k12` (zgłoszenia WABO), decyzje dotyczące każdego z nich oraz ich wpływ na wyniki. Liczby pochodzą z `load_set("k12")`, czyli z tabel `data_quality` i `data_quality_impact` w `stats`.

Zgodność liczona jest przez token-based replay na `model_normatywny.pnml`. „Zgodne ogółem” to udział spraw przechodzących przez model. „Zgodne zakończone” to udział spraw zakończonych, bo sprawy niekompletne nie osiągają znacznika końcowego i nie mogą przejść przez model.

## Podsumowanie

| Problem | Liczba | Decyzja |
|---|---|---|
| Zdublowane zdarzenia | 22 | usunąć |
| Zdarzenia kont testowych | 25 | usunąć (razem ze sprawami testowymi) |
| Sprawy kont testowych | 6 | usunąć |
| Sprawy niekompletne | 135 | zostawić, opisać osobno |
| Zdarzenia o tym samym znaczniku czasu | 6 (3 pary) | zostawić, kolejność po `EventID` |
| Zdarzenia kont systemowych | 488 | zostawić |

## 1. Zdublowane zdarzenia (22)

**Definicja:** zdarzenie o tej samej sprawie, aktywności, znaczniku czasu, wykonawcy i grupie co wcześniejsze zdarzenie.

**Kiedy powstały:** znacznik czasu jest identyczny z oryginałem, więc w danych nie ma osobnego czasu powstania. Wszystkie 22 kopie mają `EventID` z zakresu 9000000+, a zwykłe numery w pliku są rzędu 10^5 (np. 186193). Kopie zostały więc dopisane przy eksporcie, a nie zarejestrowane przez system w chwili zdarzenia.

**Grupa:** żadna para nie różni się grupą. Klucz obejmuje grupę zgodnie z definicją, dzięki czemu zdarzenia różniące się tylko grupą nie są usuwane.

**Decyzja: usunąć.** Zostaje pierwsze wystąpienie.

**Wpływ:** 144 → 136 wariantów; zgodność ogółem 79.1% → 79.9%; zgodność zakończonych 88.0% → 88.9%.

## 2. Zdarzenia i sprawy kont testowych (25 zdarzeń, 6 spraw)

**Definicja:** konto, którego nazwa zawiera „test” (bez względu na wielkość liter). Sprawa jest testowa, gdy wszystkie jej zdarzenia wykonało takie konto.

**Konta:** `TEST` (13 zdarzeń) i `test` (12 zdarzeń).

**Sprawy:** `S17421`, `S17423`, `S17424`, `S17426`, `S17598`, `S17599`.

**Przypadek graniczny:** `S19053` ma odpowiedzialne konto `test`, ale wszystkie zdarzenia wykonał `admin2`. Nie spełnia definicji, więc zostaje. Wcześniejsza wersja kodu usuwała ją jako sprawę testową.

**Decyzja: usunąć** 6 spraw wraz ze zdarzeniami. Zdarzenia kont testowych w sprawach zwykłych są usuwane osobno.

**Wpływ:** 136 → 133 warianty; sprawy 1331 → 1325; zgodność ogółem 80.1%, zakończone 88.9%.

## 3. Sprawy niekompletne (135)

**Czym się kończą** (ostatnia aktywność):

| Ostatnia aktywność | Sprawy |
|---|---|
| Confirmation of receipt (CR) | 96 |
| T06 Determine necessity of stop advice | 14 |
| T02 Check confirmation of receipt | 8 |
| T04 Determine confirmation of receipt | 7 |
| T11 Create document X request unlicensed | 4 |
| pozostałe (T03, T07-1, T07-5, T12, T13) | 6 |

**Kiedy się zaczęły:** od października 2021 do stycznia 2023, z pikiem w styczniu 2022 (16 spraw).

**Dlaczego są niekompletne:** 96 spraw ma tylko zdarzenie `CR`, czyli proces nie ruszył dalej. Mediana to 1 zdarzenie w sprawie.

**Decyzja: zostawić.** To prawdziwe, otwarte sprawy. Usunięcie zniekształciłoby czas trwania i odsetek wariantów. Są opisane osobno w `incomplete_last_activities`.

**Wpływ:** 0% spraw niekompletnych przechodzi przez model, bo nie osiągają znacznika końcowego. Dlatego miara zgodności zakończonych jest miarodajniejsza.

## 4. Konta systemowe (`admin1`, `admin2`, `admin3`)

**Co robią:**

| Konto | Zdarzenia | Główne aktywności |
|---|---|---|
| `admin1` | 351 | T05 drukowanie i wysyłka (302), T15 (32), T20 (14) |
| `admin2` | 134 | rejestracja CR (92), T06 (19), T02 (7), T11 (4) |
| `admin3` | 3 | T04 (2) |

**Skala:** 488 zdarzeń w 451 sprawach. Konto systemowe jest pierwszym zdarzeniem sprawy (`CR`) w 94 sprawach, a ostatnim w 364.

**Decyzja: zostawić.** To część procesu (rejestracja, druk i wysyłka), a nie błąd. Konta są wyłączone z liczby pracowników (`n_employees`).

**Wpływ scenariusza „bez kont systemowych”:** 1233 sprawy, 158 wariantów (zamiast 133), zgodność ogółem 62.7%, zakończone 76.3%. Usunięcie tych zdarzeń zniszczyłoby strukturę procesu.

## 5. Zdarzenia o tym samym znaczniku czasu (3 pary, 6 zdarzeń)

| Sprawa | Znacznik czasu | Aktywności | Konto |
|---|---|---|---|
| S16855 | 2022-01-24 09:04:23 | T03, T06 | admin2 |
| S17637 | 2022-08-04 06:45:50 | T06, T02 | admin2 |
| S18393 | 2022-09-09 13:21:07 | T02, T06 | admin2 |

**Decyzja: zostawić.** Kolejność ustalana jest po `EventID`, co daje powtarzalny wynik niezależny od kolejności w pliku.

**Wpływ:** brak. Zbiór wariantów i zgodność są takie same przy obu kolejnościach.

## Tabela wpływu (`data_quality_impact`)

| Krok | Sprawy | Warianty | Zgodność ogółem | Zgodność zakończonych |
|---|---|---|---|---|
| surowe dane | 1331 | 144 | 79.1% | 88.0% |
| bez duplikatów | 1331 | 136 | 79.9% | 88.9% |
| bez spraw testowych | 1325 | 133 | 80.1% | 88.9% |
| bez kont systemowych (scenariusz) | 1233 | 158 | 62.7% | 76.3% |

## Uwagi

- `n_employees` nadal liczy konta testowe, gdy są wczytane (flaga `load_test_records=True`), bo nie są kontami systemowymi.
- Statystyki jakości danych liczone są na pełnym zbiorze z plików. Pozostałe statystyki (`compute_statistics`) zależą od flag.
