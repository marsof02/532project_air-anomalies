#!/usr/bin/env python3
"""
Generate a small SYNTHETIC dataset so the pipeline can be tested before the
real PurpleAir data is ready. Includes a few injected PM2.5 spikes so the
anomaly detection has something to find.

    python scripts/make_sample_data.py   # writes data/sample/sample_readings.csv
"""
import csv
import math
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path

random.seed(42)
OUT = Path(__file__).resolve().parent.parent / "data" / "sample" / "sample_readings.csv"
SENSORS = ["sensor_001", "sensor_002", "sensor_003", "sensor_004", "sensor_005"]
READINGS_PER_SENSOR = 500
STEP = timedelta(minutes=2)
START = datetime(2025, 1, 1, tzinfo=timezone.utc)

rows = []
for s_idx, sensor in enumerate(SENSORS):
    base = 8 + 3 * s_idx
    lat, lon = round(42.30 + 0.02 * s_idx, 5), round(-71.10 + 0.02 * s_idx, 5)   # made-up locations
    spikes = set(random.sample(range(50, READINGS_PER_SENSOR), 4))
    for i in range(READINGS_PER_SENSOR):
        t = START + i * STEP
        daily = 4 * math.sin(2 * math.pi * i / 720)        # slow daily cycle
        value = max(0.0, base + daily + random.gauss(0, 1.5))
        if i in spikes:
            value += random.uniform(60, 150)                # anomaly
        rows.append((t, sensor, round(value, 2), lat, lon))

rows.sort()  # replay in time order across all sensors
OUT.parent.mkdir(parents=True, exist_ok=True)
with open(OUT, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["sensor_id", "event_time", "pm25", "latitude", "longitude"])
    for t, sensor, value, lat, lon in rows:
        w.writerow([sensor, t.strftime("%Y-%m-%dT%H:%M:%SZ"), value, lat, lon])
print(f"Wrote {len(rows)} rows to {OUT}")
