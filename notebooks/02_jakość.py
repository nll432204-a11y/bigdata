import marimo

__generated_with = "0.19.11"

app = marimo.App()


@app.cell
def _():
    import marimo as mo
    import json
    from pathlib import Path
    import duckdb
    import pyarrow.parquet as pq

    return Path, duckdb, json, mo, pq


@app.cell
def _(mo):
    mo.md("""
    # 02. Kontrola jakości danych

    **Cel:** sprawdzenie poprawności danych transakcyjnych
    oraz przygotowanie ich do analizy.

    Kontrola obejmuje:
    - liczbę rekordów wejściowych i wyjściowych,
    - liczbę rekordów niepoprawnych,
    - wartości ceny i ilości,
    - identyfikatory transakcji,
    - typy danych w pliku Parquet.
    """)
    return


@app.cell
def _(Path, mo):
    parquet_file = Path(
        "data/processed/BTCUSDT-trades-2024-01.parquet"
    )

    report_file = Path(
        "results/data_quality.json"
    )

    if not parquet_file.exists():
        mo.md("""
        Plik Parquet nie istnieje.
        Uruchamiam proces kontroli i konwersji danych.
        """)

        import runpy
        runpy.run_path("src/process_trades.py")

    return parquet_file, report_file


@app.cell
def _(json, mo, report_file):
    report = json.loads(
        report_file.read_text(encoding="utf-8")
    )

    mo.md(f"""
    ## Raport kontroli jakości

    - Liczba rekordów wejściowych: **{report["total_rows"]:,}**
    - Liczba rekordów zapisanych w Parquet: **{report["parquet_rows"]:,}**
    - Nieprawidłowe rekordy: **{report["invalid_rows"]:,}**
    - Brakujące wartości: **{report["missing_values"]:,}**
    - Ceny poza zakresem: **{report["out_of_range_price"]:,}**
    - Ilości poza zakresem: **{report["out_of_range_quantity"]:,}**
    - Duplikaty lub nieciągłe ID: **{report["duplicate_or_non_increasing_ids"]:,}**

    ### Weryfikacja liczby rekordów

    {"**OK — wszystkie rekordy zostały zapisane.**" if report["total_rows"] == report["parquet_rows"] else "**UWAGA — liczba rekordów jest różna.**"}
    """)
    return report


@app.cell
def _(duckdb, mo, parquet_file, pq):
    parquet_metadata = pq.read_metadata(parquet_file)
    parquet_schema = pq.read_schema(parquet_file)

    con = duckdb.connect()

    summary = con.execute(f"""
        SELECT
            COUNT(*) AS row_count,
            MIN(price) AS min_price,
            MAX(price) AS max_price,
            MIN(quantity) AS min_quantity,
            MAX(quantity) AS max_quantity,
            MIN(timestamp) AS first_timestamp,
            MAX(timestamp) AS last_timestamp,
            COUNT(*) FILTER (WHERE price IS NULL) AS null_prices,
            COUNT(*) FILTER (WHERE quantity IS NULL) AS null_quantities,
            COUNT(*) FILTER (WHERE timestamp IS NULL) AS null_timestamps
        FROM read_parquet('{parquet_file.as_posix()}')
    """).df()

    con.close()

    mo.md(f"""
    ## Statystyki Parquet

    - Liczba wierszy: **{parquet_metadata.num_rows:,}**
    - Liczba kolumn: **{parquet_metadata.num_columns}**
    - Liczba grup wierszy: **{parquet_metadata.num_row_groups}**

    ### Typy danych

    ```text
    {parquet_schema}
    ```

    ### Podstawowe statystyki

    {summary.to_markdown(index=False)}
    """)
    return summary


@app.cell
def _(mo):
    mo.md("""
    ## Wnioski z kontroli jakości

    W analizowanym zbiorze wszystkie rekordy zostały zapisane
    w formacie Parquet.

    Kontrola wykazała brak niepoprawnych rekordów w podstawowych
    testach ceny, ilości i liczby kolumn.

    Dane są gotowe do agregacji i dalszej analizy.

    **Ograniczenie:** kontrola identyfikatorów wykrywa duplikaty
    lub nieciągłości w kolejności ID, ale nie jest pełnym testem
    unikalności wszystkich identyfikatorów.
    """)
    return


if __name__ == "__main__":
    app.run()
