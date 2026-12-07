import marimo

__generated_with = "0.19.11"

app = marimo.App()


@app.cell
def _():
    import marimo as mo
    import requests
    from pathlib import Path

    return Path, mo, requests


@app.cell
def _(mo):
    mo.md("""
    # 01. Pozyskanie danych Bitcoin

    **Cel:** automatyczne pobranie dużego zbioru danych transakcyjnych
    z Binance Public Data.

    - Rynek: Binance Spot
    - Para: BTCUSDT
    - Typ danych: Trades
    - Okres: styczeń 2024

    Dane są pobierane automatycznie do katalogu `data/raw`.
    """)
    return


@app.cell
def _(Path, mo, requests):
    url = (
        "https://data.binance.vision/data/spot/monthly/trades/"
        "BTCUSDT/BTCUSDT-trades-2024-01.zip"
    )

    output_file = Path(
        "data/raw/BTCUSDT-trades-2024-01.zip"
    )

    output_file.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    if output_file.exists():
        mo.md(
            f"Archiwum już istnieje: **{output_file}**"
        )
    else:
        mo.md("Rozpoczynam pobieranie archiwum Binance...")

        with requests.get(
            url,
            stream=True,
            timeout=120
        ) as response:
            response.raise_for_status()

            with open(output_file, "wb") as file:
                for chunk in response.iter_content(
                    chunk_size=1024 * 1024
                ):
                    if chunk:
                        file.write(chunk)

        mo.md("Pobieranie zakończone.")

    return output_file, url


@app.cell
def _(mo, output_file, url):
    size_mb = round(
        output_file.stat().st_size / (1024 * 1024),
        2
    )

    mo.md(f"""
    ## Wynik pozyskania danych

    - Źródło: [Binance Public Data]({url})
    - Plik: `{output_file}`
    - Rozmiar: **{size_mb} MB**
    - Status: **OK**

    Dane są gotowe do kontroli jakości i dalszego przetwarzania.
    """)
    return


if __name__ == "__main__":
    app.run()
