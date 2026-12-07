import marimo

__generated_with = "0.26.1"
app = marimo.App()


@app.cell
def _():
    import marimo as mo
    import duckdb
    import pandas as pd
    import matplotlib.pyplot as plt

    return duckdb, mo, plt


@app.cell
def _(mo):
    mo.md("""
    # 03. Analiza danych Bitcoin

    **Cel:** przeprowadzenie analizy danych transakcyjnych BTCUSDT
    z wykorzystaniem DuckDB i formatu Parquet.

    Analiza obejmuje:
    - średnią cenę Bitcoina w poszczególnych godzinach,
    - wolumen transakcji w BTC,
    - liczbę transakcji w ciągu godziny,
    - identyfikację okresów największej aktywności rynkowej.

    Dane pochodzą z Binance Spot BTCUSDT za styczeń 2024.
    """)


@app.cell
def _(duckdb, mo):
    from pathlib import Path

    parquet_file = Path(
        "data/processed/BTCUSDT-trades-2024-01.parquet"
    )

    Path("results").mkdir(parents=True, exist_ok=True)

    if not parquet_file.exists():
        raise FileNotFoundError(
            f"Nie znaleziono pliku danych: {parquet_file}"
        )

    con = duckdb.connect()

    hourly = con.execute(f"""
        SELECT
            date_trunc(
                'hour',
                to_timestamp(timestamp / 1000.0)
            ) AS hour,
            AVG(price) AS avg_price,
            SUM(quantity) AS volume_btc,
            SUM(quote_quantity) AS volume_usdt,
            COUNT(*) AS trade_count
        FROM read_parquet('{parquet_file.as_posix()}')
        GROUP BY hour
        ORDER BY hour
    """).df()

    con.close()

    mo.md(f"""
    ## Wynik agregacji

    - Liczba rekordów źródłowych: **52 549 865**
    - Liczba agregacji godzinowych: **{len(hourly)}**
    - Wykorzystana technologia: **DuckDB SQL**
    - Format danych: **Parquet**

    Dane zostały zagregowane godzinowo przed przygotowaniem wykresów.
    """)
    return Path, hourly


@app.cell
def _(Path, hourly, mo, plt):
    Path("results").mkdir(parents=True, exist_ok=True)

    fig1, ax1 = plt.subplots(figsize=(12, 5))

    Path("results").mkdir(parents=True, exist_ok=True)

    fig1, ax1 = plt.subplots(figsize=(12, 5))

    ax1.plot(
        hourly["hour"],
        hourly["avg_price"],
        linewidth=1.5
    )

    ax1.set_title("Średnia cena BTCUSDT w czasie")
    ax1.set_xlabel("Data i godzina")
    ax1.set_ylabel("Cena (USDT)")
    ax1.grid(True, alpha=0.3)

    fig1.autofmt_xdate()
    fig1.tight_layout()

    fig1.savefig(
        "results/01_btc_price.png",
        dpi=150
    )

    mo.md("## Wykres 1. Dynamika ceny Bitcoina")

    fig1


@app.cell
def _(hourly, mo, plt):
    fig2, ax2 = plt.subplots(figsize=(12, 5))

    ax2.bar(
        hourly["hour"],
        hourly["volume_btc"],
        width=0.03
    )

    ax2.set_title("Wolumen transakcji BTC w poszczególnych godzinach")
    ax2.set_xlabel("Data i godzina")
    ax2.set_ylabel("Wolumen (BTC)")
    ax2.grid(True, axis="y", alpha=0.3)

    fig2.autofmt_xdate()
    fig2.tight_layout()

    fig2.savefig(
        "results/02_btc_volume.png",
        dpi=150
    )

    mo.md("## Wykres 2. Wolumen obrotu")

    fig2


@app.cell
def _(hourly, mo, plt):
    fig3, ax3 = plt.subplots(figsize=(12, 5))

    ax3.plot(
        hourly["hour"],
        hourly["trade_count"],
        linewidth=1.5
    )

    ax3.set_title("Liczba transakcji Bitcoin w ciągu godziny")
    ax3.set_xlabel("Data i godzina")
    ax3.set_ylabel("Liczba transakcji")
    ax3.grid(True, alpha=0.3)

    fig3.autofmt_xdate()
    fig3.tight_layout()

    fig3.savefig(
        "results/03_btc_trade_count.png",
        dpi=150
    )

    mo.md("## Wykres 3. Aktywność transakcyjna")

    fig3


@app.cell
def _(hourly, mo):
    max_price_hour = hourly.loc[
        hourly["avg_price"].idxmax()
    ]

    min_price_hour = hourly.loc[
        hourly["avg_price"].idxmin()
    ]

    max_volume_hour = hourly.loc[
        hourly["volume_btc"].idxmax()
    ]

    max_trades_hour = hourly.loc[
        hourly["trade_count"].idxmax()
    ]

    average_volume = hourly["volume_btc"].mean()
    average_trades = hourly["trade_count"].mean()

    price_difference = (
        max_price_hour["avg_price"]
        - min_price_hour["avg_price"]
    )

    price_difference_percent = (
        price_difference
        / min_price_hour["avg_price"]
        * 100
    )

    mo.md(f"""
    # Wyniki analizy

    ## Statystyki

    - Najwyższa średnia cena godzinowa:
      **{max_price_hour["avg_price"]:.2f} USDT**
      ({max_price_hour["hour"]})

    - Najniższa średnia cena godzinowa:
      **{min_price_hour["avg_price"]:.2f} USDT**
      ({min_price_hour["hour"]})

    - Różnica pomiędzy maksymalną i minimalną średnią ceną:
      **{price_difference:.2f} USDT**

    - Względna różnica ceny:
      **{price_difference_percent:.2f}%**

    - Największy wolumen godzinowy:
      **{max_volume_hour["volume_btc"]:.2f} BTC**
      ({max_volume_hour["hour"]})

    - Największa liczba transakcji w godzinie:
      **{int(max_trades_hour["trade_count"]):,}**
      ({max_trades_hour["hour"]})

    - Średni wolumen na godzinę:
      **{average_volume:.2f} BTC**

    - Średnia liczba transakcji na godzinę:
      **{average_trades:.0f}**
    """)
    return (
        average_trades,
        average_volume,
        max_price_hour,
        max_trades_hour,
        max_volume_hour,
        min_price_hour,
        price_difference_percent,
    )


@app.cell
def _(
    average_trades,
    average_volume,
    max_price_hour,
    max_trades_hour,
    max_volume_hour,
    min_price_hour,
    mo,
    price_difference_percent,
):
    mo.md(f"""
    # Wnioski biznesowe

    1. W badanym okresie średnia cena godzinowa Bitcoina
       zmieniała się od **{min_price_hour["avg_price"]:.2f} USDT**
       do **{max_price_hour["avg_price"]:.2f} USDT**.
       Pokazuje to zmienność ceny w analizowanym miesiącu.

    2. Różnica pomiędzy minimalną i maksymalną średnią ceną
       wynosiła **{price_difference_percent:.2f}%** względem minimum.
       Może to być istotne przy ocenie ryzyka rynkowego.

    3. Największy wolumen obrotu wyniósł
       **{max_volume_hour["volume_btc"]:.2f} BTC w ciągu godziny**.
       Okres największego wolumenu może wskazywać na wzmożoną aktywność rynku.

    4. Maksymalna liczba transakcji godzinowych wyniosła
       **{int(max_trades_hour["trade_count"]):,}**.
       Dane mogą być przydatne do identyfikacji okresów zwiększonego zainteresowania rynkiem.

    5. Średnia liczba transakcji na godzinę wynosiła
       **{average_trades:.0f}**, a średni wolumen
       **{average_volume:.2f} BTC**.
       Agregacja godzinowa pozwala analizować aktywność rynku
       bez konieczności przetwarzania wszystkich rekordów na wykresie.

    ## Ograniczenia

    - Analiza obejmuje wyłącznie Binance Spot BTCUSDT.
    - Dane dotyczą stycznia 2024 roku.
    - Nie uwzględniono prowizji, poślizgu cenowego ani innych giełd.
    - Analiza historyczna nie gwarantuje przyszłych wyników.
    - Wnioski mają charakter opisowy i nie stanowią rekomendacji inwestycyjnej.
    """)


if __name__ == "__main__":
    app.run()
