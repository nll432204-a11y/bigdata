import time
import zipfile
import csv
import threading
import psutil

from io import TextIOWrapper
from pathlib import Path

import duckdb

CSV_ARCHIVE = Path("data/raw/BTCUSDT-trades-2024-01.zip")
PARQUET_FILE = Path("data/processed/BTCUSDT-trades-2024-01.parquet")


def size_mb(path):
    return round(path.stat().st_size / (1024 * 1024), 2)


class MemoryMonitor:
    """
    Monitoruje zużycie pamięci RAM procesu.
    Pomiar wykonywany co 0.05 sekundy.
    """

    def __init__(self):
        self.process = psutil.Process()
        self.peak_memory = 0
        self.stop_event = threading.Event()
        self.thread = None

    def measure(self):
        while not self.stop_event.is_set():
            memory = self.process.memory_info().rss / (1024 * 1024)

            if memory > self.peak_memory:
                self.peak_memory = memory

            self.stop_event.wait(0.05)

    def start(self):
        self.peak_memory = (
            self.process.memory_info().rss / (1024 * 1024)
        )

        self.thread = threading.Thread(
            target=self.measure,
            daemon=True
        )

        self.thread.start()

    def stop(self):
        self.stop_event.set()
        self.thread.join()

        memory = self.process.memory_info().rss / (1024 * 1024)

        if memory > self.peak_memory:
            self.peak_memory = memory

        return round(self.peak_memory, 2)


# ==========================================
# BENCHMARK CSV
# ==========================================

print("Benchmark CSV...")

csv_monitor = MemoryMonitor()
csv_monitor.start()

start = time.perf_counter()

with zipfile.ZipFile(CSV_ARCHIVE) as archive:
    csv_name = next(
        name for name in archive.namelist()
        if name.endswith(".csv")
    )

    with archive.open(csv_name) as source:
        reader = csv.reader(
            TextIOWrapper(source, encoding="utf-8")
        )

        csv_rows = sum(1 for _ in reader)

csv_time = time.perf_counter() - start
csv_memory = csv_monitor.stop()


# ==========================================
# BENCHMARK PARQUET
# ==========================================

print("Benchmark Parquet...")

parquet_monitor = MemoryMonitor()
parquet_monitor.start()

start = time.perf_counter()

parquet_rows = duckdb.sql(f"""
    SELECT COUNT(*)
    FROM read_parquet('{PARQUET_FILE.as_posix()}')
""").fetchall()[0][0]

parquet_time = time.perf_counter() - start
parquet_memory = parquet_monitor.stop()


# ==========================================
# RESULTS
# ==========================================

print("\n========== BENCHMARK RESULTS ==========")

print(f"CSV rows: {csv_rows:,}")
print(f"Parquet rows: {parquet_rows:,}")

print("\nFile sizes:")
print(f"CSV archive: {size_mb(CSV_ARCHIVE)} MB")
print(f"Parquet: {size_mb(PARQUET_FILE)} MB")

print("\nExecution time:")
print(f"CSV read time: {csv_time:.2f} seconds")
print(f"Parquet count time: {parquet_time:.2f} seconds")

print("\nPeak RAM usage (sampled):")
print(f"CSV: {csv_memory} MB")
print(f"Parquet: {parquet_memory} MB")

if parquet_time > 0:
    print(f"\nSpeedup: {csv_time / parquet_time:.2f}x")

print("======================================")

if csv_rows == parquet_rows:
    print("OK: liczba rekordów jest zgodna.")
else:
    print("WARNING: liczba rekordów jest różna!")
