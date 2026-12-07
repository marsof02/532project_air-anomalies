"""
End-to-end test with a real Kafka broker: send real readings, read them back,
and check nothing was dropped or reordered.

Skipped unless Kafka is running and the cleaned data exists:

    docker compose up -d kafka kafka-init
    python data_prep/clean_data.py          # -> data/processed/readings.csv
    python -m unittest discover tests
"""
import socket
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "producer"))
READINGS = ROOT / "data" / "processed" / "readings.csv"


def kafka_running():
    try:
        socket.create_connection(("localhost", 9094), timeout=2).close()
        return True
    except OSError:
        return False


@unittest.skipUnless(READINGS.exists(), "data/processed/readings.csv not found")
@unittest.skipUnless(kafka_running(), "Kafka is not running on localhost:9094")
class TestKafkaEndToEnd(unittest.TestCase):
    def test_messages_arrive_complete_and_in_order(self):
        import replay_producer
        import verify_topic
        with tempfile.TemporaryDirectory() as d:
            stats_file = str(Path(d) / "stats.json")
            stats = replay_producer.main(["--file", str(READINGS), "--rate", "1000",
                                          "--limit", "3000", "--stats-out", stats_file])
            self.assertEqual(stats["failed"], 0)
            self.assertEqual(verify_topic.main(["--stats", stats_file]), 0)


if __name__ == "__main__":
    unittest.main()
