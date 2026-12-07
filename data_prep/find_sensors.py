#!/usr/bin/env python3
"""
Find outdoor PurpleAir sensors in a map rectangle that were online
for the whole study period, and save the chosen ones to data/raw/sensors.csv.

Default: Boston area, June 2023 (Canadian wildfire smoke -> real PM2.5 spikes).

    python data_prep/find_sensors.py
    python data_prep/find_sensors.py --count 20 --start 2023-06-01 --end 2023-07-01

This costs very few API points (one request, a few fields per sensor).
"""
import argparse
import csv
from datetime import datetime, timezone

from purpleair_api import PROJECT_ROOT, api_get, load_api_key, rows_from_response

# Boston metro area. Change these to study a different region.
DEFAULT_BOX = {"nwlat": 42.50, "nwlng": -71.30, "selat": 42.20, "selng": -70.90}


def to_unix(date_str):
    return int(datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp())


def choose_sensors(rows, start_ts, end_ts, count):
    """Keep sensors created before the start and still reporting after the end."""
    eligible = [r for r in rows
                if r.get("date_created") is not None and r.get("last_seen") is not None
                and r["date_created"] <= start_ts and r["last_seen"] >= end_ts]
    eligible.sort(key=lambda r: r["sensor_index"])
    return eligible[:count]


def main():
    p = argparse.ArgumentParser(description="Pick PurpleAir sensors for the study.")
    p.add_argument("--start", default="2023-06-01", help="Study start date (UTC, YYYY-MM-DD)")
    p.add_argument("--end", default="2023-07-01", help="Study end date (UTC, YYYY-MM-DD)")
    p.add_argument("--count", type=int, default=15, help="How many sensors to keep")
    for k, v in DEFAULT_BOX.items():
        p.add_argument(f"--{k}", type=float, default=v)
    args = p.parse_args()

    params = {
        "fields": "name,latitude,longitude,date_created,last_seen",
        "location_type": 0,          # 0 = outdoor sensors only
        "max_age": 0,                # include sensors that are offline today
        "nwlat": args.nwlat, "nwlng": args.nwlng, "selat": args.selat, "selng": args.selng,
    }
    payload = api_get("/sensors", params, load_api_key())
    rows = rows_from_response(payload)
    print(f"Found {len(rows)} outdoor sensors in the area.")

    chosen = choose_sensors(rows, to_unix(args.start), to_unix(args.end), args.count)
    if not chosen:
        raise SystemExit("No sensors were online for the whole period. Try a bigger area or other dates.")

    out = PROJECT_ROOT / "data" / "raw" / "sensors.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    cols = ["sensor_index", "name", "latitude", "longitude", "date_created", "last_seen"]
    with open(out, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(chosen)

    print(f"Chose {len(chosen)} sensors online from {args.start} to {args.end}:")
    for r in chosen:
        print(f"  {r['sensor_index']:>7}  {r.get('name', '')}")
    print(f"Saved to {out.relative_to(PROJECT_ROOT)}")


if __name__ == "__main__":
    main()
