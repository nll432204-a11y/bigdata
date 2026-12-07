import csv
import json
import math
import zipfile
from pathlib import Path
from io import TextIOWrapper

import pyarrow as pa
import pyarrow.parquet as pq


RAW_FILE = Path("data/raw/BTCUSDT-trades-2024-01.zip")
OUTPUT_FILE = Path("data/processed/BTCUSDT-trades-2024-01.parquet")
REPORT_FILE = Path("results/data_quality.json")

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
REPORT_FILE.parent.mkdir(parents=True, exist_ok=True)

BATCH_SIZE = 250_000

EXPECTED_COLUMNS = 7

schema = pa.schema([
    ("trade_id", pa.int64()),
    ("price", pa.float64()),
    ("quantity", pa.float64()),
    ("quote_quantity", pa.float64()),
    ("timestamp", pa.int64()),
    ("is_buyer_maker", pa.bool_()),
    ("is_best_match", pa.bool_()),
])

stats = {
    "source": "Binance Public Data BTCUSDT trades January 2024",
    "total_rows": 0,
    "accepted_rows": 0,
    "parquet_rows": 0,
    "invalid_rows": 0,
    "invalid_structure_rows": 0,
    "missing_values": 0,
    "invalid_numeric_values": 0,
    "invalid_boolean_values": 0,
    "invalid_timestamp": 0,
    "invalid_trade_id": 0,
    "out_of_range_price": 0,
    "out_of_range_quantity": 0,
    "out_of_range_quote_quantity": 0,
    "duplicate_or_non_increasing_ids": 0,
}

last_id = None
batch = []


def save_batch(rows, writer):
    columns = list(zip(*rows))

    table = pa.Table.from_arrays(
        [
            pa.array(columns[0], type=pa.int64()),
            pa.array(columns[1], type=pa.float64()),
            pa.array(columns[2], type=pa.float64()),
            pa.array(columns[3], type=pa.float64()),
            pa.array(columns[4], type=pa.int64()),
            pa.array(columns[5], type=pa.bool_()),
            pa.array(columns[6], type=pa.bool_()),
        ],
        schema=schema,
    )

    writer.write_table(table, row_group_size=BATCH_SIZE)
    stats["parquet_rows"] += table.num_rows


def parse_boolean(value):
    value = value.strip().lower()

    if value == "true":
        return True

    if value == "false":
        return False

    raise ValueError("Invalid boolean value")


print("Rozpoczynam przetwarzanie danych...")

with zipfile.ZipFile(RAW_FILE) as archive:

    csv_name = next(
        name for name in archive.namelist()
        if name.endswith(".csv")
    )

    with archive.open(csv_name) as source:

        reader = csv.reader(
            TextIOWrapper(source, encoding="utf-8")
        )

        with pq.ParquetWriter(
            OUTPUT_FILE,
            schema,
            compression="zstd"
        ) as writer:

            for row in reader:

                stats["total_rows"] += 1
                row_invalid = False

                # Check number of columns
                if len(row) != EXPECTED_COLUMNS:
                    stats["invalid_structure_rows"] += 1
                    stats["invalid_rows"] += 1
                    continue

                # Check empty values
                if any(value.strip() == "" for value in row):
                    stats["missing_values"] += 1
                    stats["invalid_rows"] += 1
                    continue

                try:
                    trade_id = int(row[0])
                    price = float(row[1])
                    quantity = float(row[2])
                    quote_quantity = float(row[3])
                    timestamp = int(row[4])

                except (ValueError, TypeError):
                    stats["invalid_numeric_values"] += 1
                    stats["invalid_rows"] += 1
                    continue

                # Check finite numeric values
                if not all(
                    math.isfinite(value)
                    for value in [price, quantity, quote_quantity]
                ):
                    stats["invalid_numeric_values"] += 1
                    stats["invalid_rows"] += 1
                    continue

                # Check trade ID
                if trade_id <= 0:
                    stats["invalid_trade_id"] += 1
                    row_invalid = True

                # Check price
                if price <= 0:
                    stats["out_of_range_price"] += 1
                    row_invalid = True

                # Check quantity
                if quantity <= 0:
                    stats["out_of_range_quantity"] += 1
                    row_invalid = True

                # Check quote quantity
                if quote_quantity <= 0:
                    stats["out_of_range_quote_quantity"] += 1
                    row_invalid = True

                # Check timestamp
                if timestamp <= 0:
                    stats["invalid_timestamp"] += 1
                    row_invalid = True

                # Check trade ID order
                if last_id is not None and trade_id <= last_id:
                    stats["duplicate_or_non_increasing_ids"] += 1
                    row_invalid = True

                # Check boolean values
                try:
                    buyer_maker = parse_boolean(row[5])
                    best_match = parse_boolean(row[6])

                except ValueError:
                    stats["invalid_boolean_values"] += 1
                    row_invalid = True

                if row_invalid:
                    stats["invalid_rows"] += 1
                    continue

                last_id = trade_id

                batch.append([
                    trade_id,
                    price,
                    quantity,
                    quote_quantity,
                    timestamp,
                    buyer_maker,
                    best_match,
                ])

                stats["accepted_rows"] += 1

                # Write batch to Parquet
                if len(batch) >= BATCH_SIZE:
                    save_batch(batch, writer)
                    batch.clear()

                    print(
                        "Przetworzono:",
                        stats["parquet_rows"],
                        "rekordów"
                    )

            # Write remaining records
            if batch:
                save_batch(batch, writer)


# Save quality report
with open(REPORT_FILE, "w", encoding="utf-8") as file:
    json.dump(
        stats,
        file,
        indent=4,
        ensure_ascii=False
    )


print("\nPRZETWARZANIE ZAKOŃCZONE")
print("Rekordy wejściowe:", stats["total_rows"])
print("Rekordy zaakceptowane:", stats["accepted_rows"])
print("Rekordy Parquet:", stats["parquet_rows"])
print("Nieprawidłowe rekordy:", stats["invalid_rows"])
print("Brakujące wartości:", stats["missing_values"])
print("Nieprawidłowe typy liczbowe:", stats["invalid_numeric_values"])
print("Nieprawidłowe flagi:", stats["invalid_boolean_values"])
print("Nieprawidłowe ID:", stats["invalid_trade_id"])
print("Nieprawidłowe timestampy:", stats["invalid_timestamp"])
print("Ceny poza zakresem:", stats["out_of_range_price"])
print("Ilości poza zakresem:", stats["out_of_range_quantity"])
print("Quote quantity poza zakresem:", stats["out_of_range_quote_quantity"])
print("Duplikaty lub błędna kolejność ID:", stats["duplicate_or_non_increasing_ids"])
print("Raport:", REPORT_FILE)
print("Parquet:", OUTPUT_FILE)