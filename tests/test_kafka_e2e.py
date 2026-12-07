"""
End-to-end test with a real Kafka broker: send the sample file, read it back,
and check nothing was dropped or reordered. Skipped if Kafka isn't running.

    docker compose up -d kafka kafka-init
    python -m unittest discover tests
"""
import socket
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "producer"))


def kafka_running():
    try:
        socket.create_connection(("localhost", 9094), timeout=2).close()
        return True
    except OSError:
        return False


@unittest.skipUnless(kafka_running(), "Kafka is not running on localhost:9094")
class TestKafkaEndToEnd(unittest.TestCase):
    def test_messages_arrive_complete_and_in_order(self):
        import replay_producer
        import verify_topic
        with tempfile.TemporaryDirectory() as d:
            stats_file = str(Path(d) / "stats.json")
            stats = replay_producer.main(["--file", str(ROOT / "data/sample/sample_readings.csv"),
                                          "--rate", "1000", "--stats-out", stats_file])
            self.assertEqual(stats["failed"], 0)
            self.assertEqual(verify_topic.main(["--stats", stats_file]), 0)


if __name__ == "__main__":
    unittest.main()
