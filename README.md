# Analiza aktywności rynku Bitcoin na podstawie danych Binance

## 1. Informacje o projekcie

**Temat:** Analiza aktywności handlowej BTCUSDT na giełdzie Binance z wykorzystaniem narzędzi Big Data

**Autor:** Yaroslav Andrushchenko  
**Numer albumu:** 22906  
**Kierunek:** Informatyka – Technologie webowe i Internet Rzeczy

Projekt przedstawia proces pozyskiwania, kontroli jakości, przetwarzania oraz analizy dużego zbioru danych transakcyjnych dotyczących kryptowaluty Bitcoin.

Celem projektu jest zbadanie aktywności rynku BTCUSDT w styczniu 2024 roku, określenie godzin o największym wolumenie i liczbie transakcji oraz analiza zmian średniej ceny.

## 2. Źródło danych

Dane pochodzą z publicznego repozytorium Binance Public Data:

https://data.binance.vision/

Wykorzystany zbiór:
- Rynek: Binance Spot
- Para handlowa: BTCUSDT
- Typ danych: Trades
- Okres: styczeń 2024
- Liczba rekordów: 52 549 865
- Liczba kolumn: 7

Dane obejmują identyfikator transakcji, cenę, ilość BTC, wartość transakcji w USDT, znacznik czasu oraz informacje o stronie transakcji.

Archiwum jest pobierane automatycznie za pomocą skryptu Python. Dane nie są ręcznie generowane ani modyfikowane przed analizą.

**Licencja i warunki wykorzystania danych**

Dane pochodzą z publicznego repozytorium Binance Public Data. Przed wykorzystaniem zbioru należy zapoznać się z aktualnymi warunkami korzystania z danych udostępnianymi przez Binance. Projekt ma charakter edukacyjny i nie wykorzystuje danych osobowych.

Rozmiar pobranego archiwum ZIP wynosi około 647 MB.
## 3. Wykorzystane technologie

- Python 3.14 – język programowania i realizacja procesu przetwarzania danych
- uv – zarządzanie środowiskiem i zależnościami projektu
- DuckDB – analiza dużych zbiorów danych i zapytania SQL
- PyArrow – zapis i odczyt danych w formacie Parquet
- Matplotlib – wizualizacja wyników analizy
- Pandas – prezentacja zagregowanych wyników
- marimo – interaktywne notebooki analityczne

## 4. Proces przetwarzania danych

Projekt realizuje następujące etapy:

1. Automatyczne pobranie archiwum transakcji z Binance Public Data.
2. Odczyt danych CSV z archiwum ZIP.
3. Kontrola jakości danych wejściowych.
4. Weryfikacja liczby kolumn, brakujących wartości, zakresów cen i ilości oraz kolejności identyfikatorów.
5. Odrzucenie rekordów niepoprawnych, jeśli występują.
6. Konwersja danych do formatu Parquet.
7. Analiza danych za pomocą DuckDB.
8. Agregacja danych godzinowych.
9. Przygotowanie wykresów i wniosków biznesowych.

Proces jest podzielony na skrypty Python oraz notebooki marimo, co pozwala na odtworzenie kolejnych etapów projektu.

## 5. Kontrola jakości danych

Podczas przetwarzania sprawdzane są:
- brakujące wartości,
- poprawność liczby kolumn,
- poprawność podstawowych typów danych,
- wartości ceny i ilości,
- kolejność identyfikatorów transakcji.

W analizowanym zbiorze:
- liczba rekordów wejściowych: 52 549 865,
- liczba rekordów zapisanych w Parquet: 52 549 865,
- liczba odrzuconych rekordów: 0,
- liczba brakujących wartości: 0,
- liczba cen poza zakresem: 0,
- liczba ilości poza zakresem: 0.

Wyniki kontroli są zapisywane w pliku:

`results/data_quality.json`

Kontrola identyfikatorów sprawdza ich kolejność i wykrywa duplikaty lub nieciągłości w tym zakresie. Nie stanowi pełnego testu unikalności wszystkich identyfikatorów.

## 6. Format przechowywania danych

Dane po przetworzeniu są zapisywane w formacie Parquet z kompresją Zstandard (ZSTD).

Zastosowane parametry:
- Format: Parquet
- Kompresja: ZSTD
- Rozmiar row group: 250 000 rekordów
- Liczba row groups: 211
- Liczba kolumn: 7

Format Parquet umożliwia:
- przechowywanie danych w układzie kolumnowym,
- efektywny odczyt wybranych kolumn,
- wykorzystanie kompresji,
- współpracę z narzędziami analitycznymi takimi jak DuckDB.

Dane zachowują kolejność rekordów ze źródła. Nie zastosowano dodatkowego partycjonowania danych.

## 7. Benchmark CSV ZIP vs Parquet

W celu porównania formatów danych wykonano test odczytu 52 549 865 rekordów z pliku CSV ZIP oraz zapytania `COUNT(*)` na pliku Parquet przy użyciu DuckDB.

| Parametr | CSV ZIP | Parquet |
|---|---:|---:|
| Liczba rekordów | 52 549 865 | 52 549 865 |
| Rozmiar pliku | 647.05 MB | 699.93 MB |
| Czas operacji | 53.99 s | 0.05 s |
| Peak RAM | 34.66 MB | 53.23 MB |

Parquet uzyskał około 1103.55 razy krótszy czas wykonania w przeprowadzonym teście. Plik Parquet był większy o 52.88 MB i zużywał około 18.57 MB więcej pamięci RAM.

Pomiar pamięci RAM był wykonywany cyklicznie co 50 ms, dlatego wynik przedstawia przybliżone maksymalne zużycie pamięci procesu.

Wyniki dotyczą konkretnej operacji zliczania rekordów i nie oznaczają, że Parquet jest szybszy dla każdego rodzaju analizy.

## 8. Wyniki analizy

Analiza danych została przeprowadzona w podziale na godziny przy użyciu zapytań SQL w DuckDB.

Wygenerowano trzy wykresy:

- `results/01_btc_price.png` – średnia cena BTC w kolejnych godzinach.
- `results/02_btc_volume.png` – wolumen transakcji w kolejnych godzinach.
- `results/03_btc_trade_count.png` – liczba transakcji w kolejnych godzinach.

Szczegółowe wnioski biznesowe znajdują się w pliku:

`results/business_conclusions.md`

## 9. Struktura projektu

```text
Bitcoin_BigData_New/
├── data/
│   ├── raw/
│   └── processed/
├── docs/
├── notebooks/
│   ├── 01_pozyskanie.py
│   ├── 02_jakosc.py
│   └── 03_analiza.py
├── results/
│   ├── 01_btc_price.png
│   ├── 02_btc_volume.png
│   ├── 03_btc_trade_count.png
│   ├── data_quality.json
│   └── business_conclusions.md
├── src/
│   ├── test_trades.py
│   ├── count_trades.py
│   ├── process_trades.py
│   ├── benchmark.py
│   ├── analysis.py
│   └── business_conclusions.py
├── .python-version
├── pyproject.toml
├── uv.lock
├── .gitignore
└── README.md
```

## 10. Uruchomienie projektu

### Wymagania

- Python 3.14
- uv
- Dostęp do Internetu podczas pobierania danych
- Odpowiednia ilość wolnego miejsca na dysku

### Instalacja zależności

```powershell
uv sync
```

### Pobranie archiwum danych

```powershell
uv run python src/test_trades.py
```

### Zliczenie rekordów

```powershell
uv run python src/count_trades.py
```

### Kontrola jakości i konwersja do Parquet

```powershell
uv run python src/process_trades.py
```

### Benchmark

```powershell
uv run python src/benchmark.py
```

### Analiza danych i generowanie wykresów

```powershell
uv run python src/analysis.py
```

### Generowanie wniosków biznesowych

```powershell
uv run python src/business_conclusions.py
```

### Uruchomienie notebooków marimo

Notebooki można uruchamiać kolejno:

```powershell
uv run marimo edit notebooks/01_pozyskanie.py
```

```powershell
uv run marimo edit notebooks/02_jakosc.py
```

```powershell
uv run marimo edit notebooks/03_analiza.py
```

Notebooki przedstawiają kolejne etapy projektu: pozyskanie danych, kontrolę jakości oraz analizę.

## 11. Wnioski

Projekt pokazuje, że zbiór obejmujący ponad 52 miliony rekordów może zostać przetworzony i przeanalizowany przy użyciu narzędzi Big Data.

Zastosowanie formatu Parquet i silnika DuckDB umożliwia wykonywanie analiz na dużych zbiorach danych bez konieczności ręcznego przetwarzania całego pliku w pamięci.

Analiza godzinowa pozwala wskazać okresy zwiększonego wolumenu i aktywności handlowej oraz obserwować zmienność ceny Bitcoin.

Wyniki mogą być wykorzystane jako podstawa dalszych analiz płynności rynku i aktywności handlowej.

### Najważniejsze wyniki liczbowe

- Zbiór obejmuje **52 549 865 transakcji** z rynku BTCUSDT Binance Spot w styczniu 2024 roku.
- Najwyższa godzinowa średnia cena BTC wyniosła **48 147,90 USDT**.
- Najniższa godzinowa średnia cena BTC wyniosła **38 693,84 USDT**.
- Największy godzinowy wolumen wyniósł **20 155,47 BTC**.
- Największa liczba transakcji w ciągu godziny wyniosła **622 894**.

Wyniki wskazują na znaczące różnice w aktywności handlowej i poziomie cen w analizowanym okresie.

## 12. Ograniczenia

- Analiza obejmuje tylko parę BTCUSDT na Binance Spot.
- Dane dotyczą wyłącznie stycznia 2024 roku.
- Wyniki nie opisują całego rynku kryptowalut.
- Analiza nie uwzględnia prowizji, poślizgu cenowego ani innych giełd.
- Dane historyczne nie gwarantują podobnych zachowań w przyszłości.
- Analiza ma charakter opisowy i nie stanowi rekomendacji inwestycyjnej.

## 13. Wykorzystanie AI

Podczas realizacji projektu wykorzystano ChatGPT wyłącznie jako narzędzie pomocnicze do kontroli poprawności danych, weryfikacji kodu oraz identyfikacji i poprawy błędów technicznych.

AI było wykorzystywane do:
- sprawdzania poprawności działania skryptów przetwarzających dane,
- identyfikacji potencjalnych błędów w kodzie Python,
- weryfikacji poprawności kontroli jakości danych i wyników przetwarzania,
- konsultowania sposobów rozwiązania napotkanych problemów technicznych.

Przykładowe prompty:
- „Sprawdź, czy skrypt poprawnie kontroluje jakość danych i wykrywa nieprawidłowe rekordy”.
- „Przeanalizuj kod Python pod kątem błędów i zaproponuj poprawki”.
- „Sprawdź, czy liczba rekordów w pliku Parquet odpowiada liczbie rekordów wejściowych”.
