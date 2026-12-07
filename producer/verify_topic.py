#!/usr/bin/env python3
"""
Check that a producer run arrived in Kafka complete and in order.

For every sensor, `seq` must be 0, 1, 2, ... with no gaps (nothing dropped),
no repeats (nothing duplicated), and all in one partition (keying works).
It also prints how the messages were spread over the partitions, which is what
limits how much parallelism the Flink side can use.

    python producer/replay_producer.py --file data/processed/readings.csv --rate 500 --stats-out run.json
    python producer/verify_topic.py --stats run.json
"""
import argparse
import json
import sys
import time
import uuid
from collections import Counter, defaultdict


def check(messages):
    """messages: list of (partition, message dict) in the order they were read.
    Returns a list of problems (empty means everything is fine)."""
    seqs = defaultdict(list)
    partitions = defaultdict(set)
    for partition, msg in messages:
        seqs[msg["sensor_id"]].append(msg["seq"])
        partitions[msg["sensor_id"]].add(partition)

    problems = []
    for sensor in sorted(seqs):
        if seqs[sensor] != list(range(len(seqs[sensor]))):
            problems.append(f"{sensor}: readings missing, duplicated or out of order")
        if len(partitions[sensor]) > 1:
            problems.append(f"{sensor}: split across partitions {sorted(partitions[sensor])}")
    return problems


def read_topic(bootstrap, topic, run_id, idle_seconds=5):
    """Read every message from this run, stopping after `idle_seconds` with nothing new."""
    from confluent_kafka import Consumer
    consumer = Consumer({
        "bootstrap.servers": bootstrap,
        "group.id": f"verify-{uuid.uuid4()}",   # new group, so it reads from the start
        "auto.offset.reset": "earliest",
    })
    consumer.subscribe([topic])
    messages, last_new = [], time.time() + 10   # allow ~10 s extra to join the group
    while time.time() - last_new < idle_seconds:
        for m in consumer.consume(num_messages=5000, timeout=0.5):
            if m.error():
                continue
            last_new = time.time()
            msg = json.loads(m.value())
            if msg.get("run_id") == run_id:
                messages.append((m.partition(), msg))
    consumer.close()
    return messages


def main(argv=None):
    p = argparse.ArgumentParser(description="Check a producer run for drops and ordering.")
    p.add_argument("--stats", required=True, help="--stats-out file from the producer run")
    p.add_argument("--topic", default="aq-readings")
    p.add_argument("--bootstrap", default="localhost:9094")
    args = p.parse_args(argv)

    with open(args.stats) as f:
        stats = json.load(f)
    messages = read_topic(args.bootstrap, args.topic, stats["run_id"])
    problems = check(messages)
    if len(messages) != stats["sent"]:
        problems.append(f"producer sent {stats['sent']} messages but {len(messages)} arrived")

    per_partition = Counter(p for p, _ in messages)
    print(f"{len(messages)} messages, {len({m['sensor_id'] for _, m in messages})} sensors, "
          f"{len(per_partition)} partitions used")
    print("  messages per partition: "
          + ", ".join(f"p{p}={n:,}" for p, n in sorted(per_partition.items())))
    for problem in problems:
        print("  " + problem)
    print("FAIL" if problems else "PASS: nothing dropped, every sensor in order and in one partition")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
