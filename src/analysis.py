from pathlib import Path

import duckdb
import matplotlib.pyplot as plt

PARQUET_FILE = Path(
    "data/processed/BTCUSDT-trades-2024-01.parquet"
)

RESULTS_DIR = Path("results")
RESULTS_DIR.mkdir(parents=True, exist_ok=True)

print("Analiza danych Bitcoin...")
print("Wczytywanie danych Parquet przez DuckDB...")

con = duckdb.connect()

query = f"""
SELECT
    date_trunc(
        'hour',
        to_timestamp(timestamp / 1000.0)
    ) AS hour,
    AVG(price) AS avg_price,
    SUM(quantity) AS total_volume,
    COUNT(*) AS trade_count,
    AVG(CASE WHEN is_buyer_maker THEN 1.0 ELSE 0.0 END)
        AS buyer_maker_ratio
FROM read_parquet('{PARQUET_FILE.as_posix()}')
GROUP BY hour
ORDER BY hour
"""

df = con.execute(query).df()

print("\nDane zagregowane:")
print("Liczba godzin:", len(df))
print(df.head())

# Chart 1: Average BTC price
plt.figure(figsize=(14, 6))
plt.plot(df["hour"], df["avg_price"])
plt.title("Bitcoin - średnia cena w kolejnych godzinach (styczeń 2024)")
plt.xlabel("Godzina")
plt.ylabel("Średnia cena BTC (USDT)")
plt.xticks(rotation=45)
plt.grid(True)
plt.tight_layout()
plt.savefig(RESULTS_DIR / "01_btc_price.png", dpi=150)
plt.close()

# Chart 2: Trading volume
plt.figure(figsize=(14, 6))
plt.bar(df["hour"], df["total_volume"])
plt.title("Bitcoin - wolumen transakcji w kolejnych godzinach")
plt.xlabel("Godzina")
plt.ylabel("Wolumen BTC")
plt.xticks(rotation=45)
plt.grid(True, axis="y")
plt.tight_layout()
plt.savefig(RESULTS_DIR / "02_btc_volume.png", dpi=150)
plt.close()

# Chart 3: Number of trades
plt.figure(figsize=(14, 6))
plt.bar(df["hour"], df["trade_count"])
plt.title("Bitcoin - liczba transakcji w kolejnych godzinach")
plt.xlabel("Godzina")
plt.ylabel("Liczba transakcji")
plt.xticks(rotation=45)
plt.grid(True, axis="y")
plt.tight_layout()
plt.savefig(RESULTS_DIR / "03_btc_trade_count.png", dpi=150)
plt.close()

# Basic numerical analysis
max_price_hour = df.loc[df["avg_price"].idxmax()]
min_price_hour = df.loc[df["avg_price"].idxmin()]
max_volume_hour = df.loc[df["total_volume"].idxmax()]
max_trades_hour = df.loc[df["trade_count"].idxmax()]

print("\n========== ANALIZA WYNIKÓW ==========")

print(
    f"Najwyższa średnia cena: "
    f"{max_price_hour['avg_price']:.2f} USDT "
    f"({max_price_hour['hour']})"
)

print(
    f"Najniższa średnia cena: "
    f"{min_price_hour['avg_price']:.2f} USDT "
    f"({min_price_hour['hour']})"
)

print(
    f"Największy wolumen: "
    f"{max_volume_hour['total_volume']:.2f} BTC "
    f"({max_volume_hour['hour']})"
)

print(
    f"Najwięcej transakcji: "
    f"{int(max_trades_hour['trade_count'])} "
    f"({max_trades_hour['hour']})"
)

print("\nWykresy zapisane w folderze results/")
print("====================================")

con.close()
