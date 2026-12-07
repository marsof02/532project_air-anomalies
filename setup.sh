#!/usr/bin/env bash
# One-command setup: starts Kafka + Flink, installs producer deps,
# and runs an end-to-end smoke test (producer -> Kafka -> Flink).
#   Run with:  bash setup.sh
set -e
cd "$(dirname "$0")"

echo "==> Checking Docker..."
docker info > /dev/null 2>&1 || { echo "Docker isn't running. Open Docker Desktop and try again."; exit 1; }

echo "==> Building and starting containers (first run takes a few minutes)..."
docker compose up -d --build

echo "==> Waiting for Kafka topics to be created..."
for i in $(seq 1 30); do
  state=$(docker inspect -f '{{.State.Status}}' kafka-init 2>/dev/null || echo missing)
  [ "$state" = "exited" ] && break
  sleep 3
done
docker compose logs kafka-init | tail -n 12

echo "==> Setting up Python environment for the producer..."
[ -d .venv ] || python3 -m venv .venv
source .venv/bin/activate
pip install -q -r producer/requirements.txt

echo "==> Submitting Flink smoke-test job..."
docker compose exec -T jobmanager flink run -d -py /opt/flink/jobs/smoke_test.py

echo "==> Sending 200 real readings..."
[ -f data/processed/readings.csv ] || { echo "data/processed/readings.csv not found. Download and clean the data first (see data/README.md)."; exit 1; }
python producer/replay_producer.py --file data/processed/readings.csv --rate 50 --limit 200

echo "==> Waiting for Flink to print them..."
sleep 10
echo "Last lines from the Flink worker:"
docker compose logs --tail 5 taskmanager

echo
echo "Done. If you see readings like '+I[pa_3642, ...]' above, the pipeline works."
echo "Flink dashboard: http://localhost:8081   Kafka UI: http://localhost:8080"
