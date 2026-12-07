"""
Tests for the data-prep scripts. No API key or network needed.

    python -m unittest discover tests
"""
import csv
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "data_prep"))

from clean_data import clean, combine_ab                      # noqa: E402
from fetch_purpleair import date_chunks                       # noqa: E402
from find_sensors import choose_sensors                       # noqa: E402
from purpleair_api import rows_from_response                  # noqa: E402


def write_raw(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["time_stamp", "pm2.5_atm_a", "pm2.5_atm_b"])
        w.writerows(rows)


class TestClean(unittest.TestCase):
    def test_cleaning_rules_and_output_format(self):
        with tempfile.TemporaryDirectory() as d:
            raw = Path(d)
            write_raw(raw / "sensor_111.csv", [
                [1685577600, 10.0, 12.0],    # A and B agree -> kept as the average, 11.0
                [1685578200, "", 8.0],       # channel A missing -> dropped
                [1685578800, -3, 4.0],       # negative -> dropped
                [1685579400, 5000, 7.0],     # sensor fault -> dropped
                [1685580000, 10.0, 40.0],    # A and B disagree -> dropped
                [1685580661, 9.0, 9.0],      # 00:51:01 -> rounded to 00:50:00, kept
                [1685580700, 9.5, 9.5],      # same 10-minute slot -> duplicate, dropped
            ])
            write_raw(raw / "sensor_222.csv", [
                [1685577600, 12.0, 12.0], [1685578200, 13.0, 13.0], [1685578800, 14.0, 14.0],
            ])
            write_raw(raw / "sensor_333.csv", [[1685577600, 1.0, 1.0]])  # too little data -> removed
            with open(raw / "sensors.csv", "w") as f:
                f.write("sensor_index,name,latitude,longitude\n111,Test,42.39,-72.52\n")

            out = raw / "out.csv"
            clean(raw, out)
            with open(out) as f:
                rows = list(csv.DictReader(f))

            self.assertEqual(list(rows[0].keys()),
                             ["sensor_id", "event_time", "pm25", "latitude", "longitude"])
            self.assertEqual({r["sensor_id"] for r in rows}, {"pa_111", "pa_222"})
            self.assertEqual(len(rows), 5)
            times = [r["event_time"] for r in rows]
            self.assertEqual(times, sorted(times))
            pa_111 = [r for r in rows if r["sensor_id"] == "pa_111"]
            self.assertEqual([r["pm25"] for r in pa_111], ["11.0", "9.0"])
            self.assertEqual(pa_111[1]["event_time"], "2023-06-01T00:50:00Z")
            self.assertEqual(pa_111[0]["latitude"], "42.39")

    def test_combine_ab(self):
        self.assertEqual(combine_ab(10.0, 12.0), 11.0)
        self.assertEqual(combine_ab(2.0, 6.0), 4.0)      # 100% apart but only 4 ug/m3 -> ok
        self.assertIsNone(combine_ab(10.0, 40.0))
        self.assertIsNone(combine_ab(None, 8.0))


class TestHelpers(unittest.TestCase):
    def test_date_chunks_cover_range_without_gaps(self):
        start = datetime(2023, 6, 1, tzinfo=timezone.utc)
        end = datetime(2023, 7, 1, tzinfo=timezone.utc)
        chunks = list(date_chunks(start, end, 3))
        self.assertEqual(chunks[0][0], start)
        self.assertEqual(chunks[-1][1], end)
        for (a, b), (c, _) in zip(chunks, chunks[1:]):
            self.assertEqual(b, c)
        self.assertEqual(len(chunks), 10)

    def test_rows_from_response(self):
        payload = {"fields": ["sensor_index", "name"], "data": [[1, "a"], [2, "b"]]}
        self.assertEqual(rows_from_response(payload),
                         [{"sensor_index": 1, "name": "a"}, {"sensor_index": 2, "name": "b"}])

    def test_choose_sensors_requires_full_period(self):
        rows = [
            {"sensor_index": 3, "date_created": 0, "last_seen": 999},     # ok
            {"sensor_index": 1, "date_created": 50, "last_seen": 999},    # created too late
            {"sensor_index": 2, "date_created": 0, "last_seen": 150},     # went offline early
            {"sensor_index": 4, "date_created": 10, "last_seen": 500},    # ok
        ]
        chosen = choose_sensors(rows, start_ts=20, end_ts=200, count=10)
        self.assertEqual([r["sensor_index"] for r in chosen], [3, 4])


if __name__ == "__main__":
    unittest.main()
