import requests
from pathlib import Path

url = (
    "https://data.binance.vision/data/spot/monthly/trades/"
    "BTCUSDT/BTCUSDT-trades-2024-01.zip"
)

output = Path("data/raw/BTCUSDT-trades-2024-01.zip")
output.parent.mkdir(parents=True, exist_ok=True)

print("Pobieranie archiwum Binance...")

response = requests.get(url, timeout=120)
print("Status HTTP:", response.status_code)

response.raise_for_status()
output.write_bytes(response.content)

print("Plik zapisany:", output)
print("Rozmiar MB:", round(output.stat().st_size / 1024 / 1024, 2))
print("TEST ZAKOŃCZONY")
