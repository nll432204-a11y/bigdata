import csv
import zipfile
from pathlib import Path
from io import TextIOWrapper

archive = Path("data/raw/BTCUSDT-trades-2024-01.zip")

print("Otwieranie archiwum...")
print("Liczymy rekordy CSV. To może chwilę potrwać.")

with zipfile.ZipFile(archive) as z:
    csv_file = next(
        name for name in z.namelist()
        if name.endswith(".csv")
    )

    with z.open(csv_file) as file:
        reader = csv.reader(TextIOWrapper(file, encoding="utf-8"))

        count = 0
        first_rows = []

        for row in reader:
            count += 1

            if count <= 5:
                first_rows.append(row)

print("\nPierwsze 5 rekordów:")
for row in first_rows:
    print(row)

print("\nLiczba rekordów:", count)
print("Liczba kolumn:", len(first_rows[0]))
print("Czy spełnia minimum 10 mln:", count >= 10_000_000)
