from pathlib import Path

import duckdb

PARQUET_FILE = Path(
    "data/processed/BTCUSDT-trades-2024-01.parquet"
)

OUTPUT_FILE = Path("results/business_conclusions.md")
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

con = duckdb.connect()

query = f"""
SELECT
    date_trunc('hour', to_timestamp(timestamp / 1000.0)) AS hour,
    AVG(price) AS avg_price,
    SUM(quantity) AS total_volume,
    COUNT(*) AS trade_count
FROM read_parquet('{PARQUET_FILE.as_posix()}')
GROUP BY hour
ORDER BY hour
"""

df = con.execute(query).df()
con.close()

max_price = df.loc[df["avg_price"].idxmax()]
min_price = df.loc[df["avg_price"].idxmin()]
max_volume = df.loc[df["total_volume"].idxmax()]
max_trades = df.loc[df["trade_count"].idxmax()]

price_change = (
    (max_price["avg_price"] - min_price["avg_price"])
    / min_price["avg_price"]
) * 100

average_volume = df["total_volume"].mean()
average_trades = df["trade_count"].mean()

conclusions = f"""
# Wnioski biznesowe – Bitcoin BTCUSDT, styczeń 2024

## Wyniki analizy

1. Najwyższa średnia godzinowa cena BTC wyniosła
   {max_price["avg_price"]:.2f} USDT.
   Wystąpiła: {max_price["hour"]}.

2. Najniższa średnia godzinowa cena BTC wyniosła
   {min_price["avg_price"]:.2f} USDT.
   Wystąpiła: {min_price["hour"]}.

3. Różnica pomiędzy maksymalną i minimalną średnią ceną
   wyniosła {price_change:.2f}% względem minimum.
   Pokazuje to zmienność cen w analizowanym miesiącu,
   ale nie oznacza bezpośrednio zysku możliwego do uzyskania.

4. Największy godzinowy wolumen obrotu wyniósł
   {max_volume["total_volume"]:.2f} BTC.
   Wystąpił: {max_volume["hour"]}.

5. Największa aktywność transakcyjna wyniosła
   {int(max_trades["trade_count"]):,} transakcji w ciągu godziny.
   Wystąpiła: {max_trades["hour"]}.

## Dodatkowe statystyki

- Liczba analizowanych godzin: {len(df)}
- Średni wolumen na godzinę: {average_volume:.2f} BTC
- Średnia liczba transakcji na godzinę: {average_trades:.0f}

## Interpretacja biznesowa

- Godziny o wysokim wolumenie mogą być interesujące
  dla dalszej analizy płynności rynku.
- Duża liczba transakcji może wskazywać na zwiększoną
  aktywność uczestników rynku.
- Zmienność ceny może zwiększać ryzyko handlu,
  dlatego sama cena nie wystarcza do podejmowania decyzji.
- Wyniki mogą być wykorzystane do budowy monitoringu
  aktywności rynku lub dalszych analiz ilościowych.

## Ograniczenia

- Analiza obejmuje tylko BTCUSDT Spot z Binance.
- Zakres czasowy to styczeń 2024.
- Dane historyczne nie gwarantują podobnych zachowań w przyszłości.
- Analiza nie uwzględnia prowizji, poślizgu cenowego
  ani innych giełd.
- Wnioski opisują obserwacje, a nie rekomendacje inwestycyjne.
"""

OUTPUT_FILE.write_text(conclusions, encoding="utf-8")

print("Wnioski zapisane:", OUTPUT_FILE)
print("\n" + conclusions)
