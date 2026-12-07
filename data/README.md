# Data

| Folder | In git? | Contents |
|---|---|---|
| `raw/` | No | PurpleAir downloads: `sensors.csv` + one `sensor_<index>_<start>.csv` per sensor and date range (A and B channels) |
| `processed/` | No | Cleaned `readings.csv` fed to the producer |

## Dataset

- **Source:** PurpleAir outdoor sensors, via the PurpleAir API
- **Area:** Boston metro (lat 42.20–42.50, lon −71.30 to −70.90)
- **Period:** June 1 – September 1, 2023 (UTC). Includes the Canadian wildfire smoke episode, so there are real PM2.5 spikes
- **Resolution:** 10-minute averages of PM2.5 from both of the sensor's channels (A and B)
- **Sensors:** 15 chosen; 9 had usable data for June, and only those 9 were downloaded for July–August

## Recreate it

Needs a PurpleAir API read key (free at develop.purpleair.com; new accounts get 1M points).

```bash
echo "PURPLEAIR_API_KEY=your-key" > .env           # your READ key; .env is git-ignored
python data_prep/find_sensors.py                  # -> data/raw/sensors.csv
python data_prep/fetch_purpleair.py --estimate    # check the cost first
python data_prep/fetch_purpleair.py               # June -> data/raw/sensor_<index>_2023-06-01.csv
python data_prep/fetch_purpleair.py --start 2023-07-01 --end 2023-09-01 \
    --sensors 3642,26219,28273,29389,34953,37663,51347,63569,63573   # July-August
python data_prep/clean_data.py                    # -> data/processed/readings.csv
```

The scripts use only the Python standard library. Run the tests with `python -m unittest discover tests`.

## Cleaning rules

- Drop a reading if either channel is missing, negative or above 1000 µg/m³.
- `pm25` is the average of channels A and B. If they disagree (differ by more than 5 µg/m³
  **and** more than 70%), the reading is dropped. This is the EPA's rule for PurpleAir data.
- Round timestamps down to the 10-minute grid and drop duplicates.
- Drop sensors with less than half as much data as the best sensor.

## Format the producer expects

```
sensor_id,event_time,pm25,latitude,longitude
pa_3642,2023-06-01T00:00:00Z,9.42,42.380974,-71.10436
```

- `event_time`: ISO-8601, UTC
- `pm25`: PM2.5 in µg/m³
- `latitude`, `longitude`: from `data/raw/sensors.csv`
- Rows are sorted by `event_time`. This is the replay order
