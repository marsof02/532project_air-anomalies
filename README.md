# Real-Time Air Quality Anomaly Detection: A Performance Study of Kafka and Flink

Historical PurpleAir PM2.5 readings are replayed into **Apache Kafka** at configurable rates. **Apache Flink** computes rolling averages, rolling maximums, and reading-to-reading changes for each sensor, and flags threshold-based anomalies. We measure throughput and end-to-end latency across input rates and Flink parallelism settings.

```
CSV of readings ──> replay_producer.py ──> Kafka topic: aq-readings ──> Flink job ──> aq-anomalies
                    (rate, key=sensor_id)      (N partitions)            (parallelism P)
```

## Repository layout

```
.
├── docker-compose.yml      Kafka, Kafka UI, Flink JobManager + TaskManager
├── data_prep/             PurpleAir download + cleaning              (Partner 3)
├── producer/               Kafka replay producer + topic checker     (Partner 3)
├── tests/                  Unit tests + Kafka end-to-end test
├── flink/
│   ├── Dockerfile          Flink 1.18 + PyFlink + Kafka connector
│   └── jobs/               Flink streaming jobs                      (Partner 2)
├── analysis/               Measurements, experiments, charts         (Partner 1)
├── data/                   Data schema + small sample (real data is git-ignored)
└── scripts/                Helper scripts
```

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) (give it at least 4 GB of memory)
- Python 3.10+
- Git

## Quick start

```bash
# 1. Start Kafka + Flink (the first build downloads ~1 GB and takes a few minutes)
docker compose up -d --build

# 2. Check that it's running
docker compose ps                    # kafka-init should show "Exited (0)", everything else "running"
docker compose logs kafka-init       # should list topics aq-readings and aq-anomalies

# 3. Install the producer's dependencies (a virtual environment is recommended)
python -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r producer/requirements.txt

# 4. Start the Flink smoke-test job (reads Kafka and prints)
docker compose exec jobmanager flink run -d -py /opt/flink/jobs/smoke_test.py

# 5. Send test data
python producer/replay_producer.py --file data/sample/sample_readings.csv --rate 50 --limit 500

# 6. Confirm Flink received it
docker compose logs --tail 20 taskmanager
```

| UI | URL |
|---|---|
| Flink dashboard (jobs, parallelism, throughput) | http://localhost:8081 |
| Kafka UI (topics, partitions, messages) | http://localhost:8080 |

Stop everything with `docker compose down`. To also wipe Kafka's data, use `docker compose down -v`.

## Data and the replay producer

1. `data_prep/` downloads PurpleAir data and cleans it into `data/processed/readings.csv`
   (see [data/README.md](data/README.md)).
2. `producer/replay_producer.py` sends those readings to Kafka in time order at a set rate.
3. `producer/verify_topic.py` reads them back and checks nothing was dropped or reordered.

### Message format (topic `aq-readings`)

The key is `sensor_id`, so each sensor's readings go to one partition and stay in order.
The value is JSON:

```json
{"sensor_id": "pa_3642", "event_time": "2023-06-01T00:00:00Z", "pm25": 9.42,
 "latitude": 42.38, "longitude": -71.10, "seq": 0, "run_id": 1796624620435, "produce_ts_ms": 1796624620436}
```

- `event_time`: when the reading was taken (UTC). Use it as Flink's event time.
- `pm25`: PM2.5 in µg/m³, the average of the sensor's A and B channels.
- `seq`: counts 0, 1, 2, ... for each sensor, so missing readings are easy to spot.
- `run_id`: which producer run sent the message.
- `produce_ts_ms`: when the producer sent it. **Latency = output time − `produce_ts_ms`**.

### Running the producer

```bash
# experiment rates: low = 500, medium = 2,000, high = 8,000 messages/second
python producer/replay_producer.py --file data/processed/readings.csv --preset high --limit 80000 --loop \
    --rate-log results/raw/high_rate.csv --stats-out results/raw/high.json

# check that run: prints PASS or FAIL
python producer/verify_topic.py --stats results/raw/high.json
```

Other options: `--rate N` for any rate (0 = as fast as possible), `--dry-run` to print messages
instead of sending. `--rate-log` saves how many messages went out each second, so you can
compare the actual rate to the target.

### Tests

```bash
python -m unittest discover tests
```

These cover the cleaning rules, sensor-ID keys and sequence numbers, the rate presets, rate
accuracy, and the drop/order checker. If Kafka is running (`docker compose up -d kafka kafka-init`),
one more test sends the sample file through Kafka and checks it arrives complete and in order.

### Results so far

10-second runs per preset with 15 sensors of synthetic data, on a Linux machine with this
Compose setup (4 partitions). Re-run these on the machine used for the final experiments.

| Preset | Target (msg/s) | Actual (msg/s) | Messages | Drop/order check |
|---|---|---|---|---|
| low | 500 | 500.1 | 5,000 | PASS |
| medium | 2,000 | 2,000.1 | 20,000 | PASS |
| high | 8,000 | 8,000.0 | 80,000 | PASS |

## Experiment knobs

- **Input rate:** the producer's `--preset low|medium|high`, or `--rate`
- **Kafka partitions:** `INPUT_PARTITIONS=8 docker compose up -d` (default 4; run `docker compose down -v` first if you want fewer partitions)
- **Flink parallelism:** `flink run -p 4 ...` (the TaskManager has 4 slots; raise `taskmanager.numberOfTaskSlots` in `docker-compose.yml` to go higher)

## Team Git workflow

1. Never commit directly to `main`. Create a branch for each piece of work:
   `git checkout -b producer-rate-limit`
2. Commit and push the branch, then open a Pull Request on GitHub. Ask someone to review it, then merge.
3. Pull often so you stay current: `git checkout main && git pull`
4. Keep to your own folders where possible to avoid merge conflicts.
5. Don't commit datasets, API keys, or `.env` files.

## Troubleshooting

- **Producer can't connect:** use `localhost:9094` from your laptop. Inside Docker (Flink), the address is `kafka:9092`.
- **Port already in use:** something else is using 8080, 8081, or 9094. Stop it, or change the left-hand port number in `docker-compose.yml`.
- **Flink image build fails on `pip install apache-flink`:** usually a network problem or missing build tools. Retry with `docker compose build --no-cache jobmanager`. On Apple Silicon, add `platform: linux/amd64` under `jobmanager` and `taskmanager` if the build still fails.

## Team

| Role | Owner |
|---|---|
| Performance evaluation & analysis | Partner 1 |
| Flink stream processing | Partner 2 |
| Data ingestion, Kafka, Docker environment | Partner 3 |

## AI use

We used Claude (Anthropic) as a coding assistant to do the following:

- organize the project files and folders
- write code comments that explain what each part does and how to run it
- come up with and write test cases
- write the Docker Compose file and `setup.sh`
- organize and format this README

Everything it produced was reviewed, ran, tested, and verified.  
