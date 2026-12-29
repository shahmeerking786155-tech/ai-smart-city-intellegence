import csv
import numpy as np
from analytics import LOCATIONS, TRAFFIC, AQI

def sample_data():
    return LOCATIONS.copy(), TRAFFIC.copy(), AQI.copy()

def read_csv(file_storage):
    if not file_storage or not file_storage.filename.lower().endswith(".csv"):
        raise ValueError("Please choose a .csv file.")
    if len(file_storage.read()) > 1_000_000:
        raise ValueError("CSV file is too large (maximum 1 MB).")
    file_storage.stream.seek(0)
    rows = list(csv.DictReader(line.decode("utf-8-sig") for line in file_storage.stream))
    if not rows:
        raise ValueError("CSV is empty.")
    required = ["location"] + [f"traffic_d{i}" for i in range(1,8)] + [f"aqi_d{i}" for i in range(1,8)]
    missing = [c for c in required if c not in rows[0]]
    if missing:
        raise ValueError("Missing CSV columns: " + ", ".join(missing))
    try:
        locations = np.array([r["location"].strip() for r in rows])
        traffic = np.array([[float(r[f"traffic_d{i}"]) for i in range(1,8)] for r in rows])
        aqi = np.array([[float(r[f"aqi_d{i}"]) for i in range(1,8)] for r in rows])
    except (ValueError, TypeError, KeyError):
        raise ValueError("CSV contains blank or non-numeric readings.")
    if not len(locations) or any(not x for x in locations) or not np.isfinite(traffic).all() or not np.isfinite(aqi).all():
        raise ValueError("CSV contains missing or invalid values.")
    if (traffic < 0).any() or (aqi < 0).any():
        raise ValueError("Readings cannot be negative.")
    return locations, traffic, aqi
