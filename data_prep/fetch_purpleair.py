#!/usr/bin/env python3
"""
Download PM2.5 history for each sensor in data/raw/sensors.csv.

Writes one file per sensor per date range: data/raw/sensor_<index>_<start>.csv
(time_stamp, pm2.5_atm_a, pm2.5_atm_b). The two laser channels are kept apart
so clean_data.py can check that they agree before combining them.
Files that already exist are skipped, so you can re-run it safely without
spending points twice. clean_data.py combines all date ranges for a sensor.

    python data_prep/fetch_purpleair.py --estimate      # show cost, download nothing
    python data_prep/fetch_purpleair.py                 # download June 2023

    # add July-August 2023 for only some sensors
    python data_prep/fetch_purpleair.py --start 2023-07-01 --end 2023-09-01 --sensors 3642,26219

PurpleAir only returns a limited time span per request, so each sensor's
period is fetched in chunks.
"""
import argparse
import csv
import time
from datetime import datetime, timedelta, timezone

from purpleair_api import PROJECT_ROOT, api_get, load_api_key, rows_from_response

RAW_DIR = PROJECT_ROOT / "data" / "raw"
# PM2.5 from each of the sensor's two laser counters (channel A and channel B).
# clean_data.py combines them.
FIELDS = ["pm2.5_atm_a", "pm2.5_atm_b"]

# Max days per request for each averaging period (minutes), per PurpleAir's limits.
MAX_DAYS_PER_REQUEST = {10: 3, 30: 7, 60: 14, 360: 90, 1440: 365}


def date_chunks(start, end, days):
    """Split [start, end) into consecutive windows of at most `days` days."""
    cur = start
    while cur < end:
        nxt = min(cur + timedelta(days=days), end)
        yield cur, nxt
        cur = nxt


def parse_date(s):
    return datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc)


def main():
    p = argparse.ArgumentParser(description="Download PurpleAir sensor history.")
    p.add_argument("--start", default="2023-06-01", help="UTC start date (YYYY-MM-DD)")
    p.add_argument("--end", default="2023-07-01", help="UTC end date (YYYY-MM-DD), exclusive")
    p.add_argument("--average", type=int, default=10, choices=sorted(MAX_DAYS_PER_REQUEST),
                   help="Averaging period in minutes")
    p.add_argument("--estimate", action="store_true", help="Only print the expected size/cost")
    p.add_argument("--pause", type=float, default=1.0, help="Seconds between API requests")
    p.add_argument("--sensors", help="Comma-separated sensor indexes to download (default: all in sensors.csv)")
    args = p.parse_args()

    sensors_file = RAW_DIR / "sensors.csv"
    if not sensors_file.exists():
        raise SystemExit("data/raw/sensors.csv not found. Run data_prep/find_sensors.py first.")
    with open(sensors_file) as f:
        sensor_ids = [int(r["sensor_index"]) for r in csv.DictReader(f)]
    if args.sensors:
        sensor_ids = [int(s) for s in args.sensors.split(",")]

    start, end = parse_date(args.start), parse_date(args.end)
    days = (end - start).days
    rows_per_sensor = days * 24 * 60 // args.average
    todo = [s for s in sensor_ids if not (RAW_DIR / f"sensor_{s}_{args.start}.csv").exists()]
    chunks = list(date_chunks(start, end, MAX_DAYS_PER_REQUEST[args.average]))

    print(f"{len(sensor_ids)} sensors, {len(todo)} still to download, "
          f"{days} days at {args.average}-min averages")
    print(f"Expected ~{rows_per_sensor * len(todo):,} rows in {len(chunks) * len(todo)} requests "
          f"(~{len(FIELDS) * rows_per_sensor * len(todo) + 2 * len(chunks) * len(todo):,} points "
          f"at 1 point per field per row + 2 per request; check the Pricing tab on develop.purpleair.com)")
    if args.estimate or not todo:
        return

    api_key = load_api_key()
    for n, sensor in enumerate(todo, 1):
        readings = {}
        for c_start, c_end in chunks:
            payload = api_get(f"/sensors/{sensor}/history", {
                "start_timestamp": int(c_start.timestamp()),
                "end_timestamp": int(c_end.timestamp()),
                "average": args.average,
                "fields": ",".join(FIELDS),
            }, api_key)
            for row in rows_from_response(payload):
                readings[row["time_stamp"]] = [row.get(f) for f in FIELDS]   # dict removes duplicates
            time.sleep(args.pause)

        out = RAW_DIR / f"sensor_{sensor}_{args.start}.csv"
        tmp = out.with_suffix(".part")
        with open(tmp, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["time_stamp", *FIELDS])
            for ts in sorted(readings):
                w.writerow([ts, *readings[ts]])
        tmp.rename(out)   # only a finished download gets the real name
        print(f"[{n}/{len(todo)}] sensor {sensor}: {len(readings):,} rows -> {out.name}")

    print("Done. Next: python data_prep/clean_data.py")


if __name__ == "__main__":
    main()
