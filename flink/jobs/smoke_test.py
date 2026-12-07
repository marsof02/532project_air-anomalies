"""
Smoke test: proves Kafka -> Flink is wired up correctly.

Reads JSON readings from the `aq-readings` topic and prints them.
Output appears in the TaskManager logs:

    docker compose exec jobmanager flink run -py /opt/flink/jobs/smoke_test.py
    docker compose logs -f taskmanager

Use the table definition below as the agreed message schema.
"""
from pyflink.table import EnvironmentSettings, TableEnvironment

t_env = TableEnvironment.create(EnvironmentSettings.in_streaming_mode())

# Message schema produced by producer/replay_producer.py
t_env.execute_sql("""
    CREATE TABLE readings (
        sensor_id      STRING,     -- also the Kafka message key
        event_time     STRING,     -- ISO-8601 UTC, e.g. 2025-01-01T00:00:00Z
        pm25           DOUBLE,     -- PM2.5 in ug/m3 (average of channels A and B)
        latitude       DOUBLE,     -- may be null if a sensor has no location
        longitude      DOUBLE,
        seq            BIGINT,     -- per-sensor sequence number 0,1,2,... within a producer run
        run_id         BIGINT,     -- identifies the producer run
        produce_ts_ms  BIGINT      -- wall-clock ms when the producer sent it (for latency)
    ) WITH (
        'connector' = 'kafka',
        'topic' = 'aq-readings',
        'properties.bootstrap.servers' = 'kafka:9092',
        'properties.group.id' = 'smoke-test',
        'scan.startup.mode' = 'earliest-offset',
        'format' = 'json',
        'json.ignore-parse-errors' = 'true'
    )
""")

t_env.execute_sql("""
    CREATE TABLE console (
        sensor_id     STRING,
        event_time    STRING,
        pm25          DOUBLE,
        seq           BIGINT,
        produce_ts_ms BIGINT
    ) WITH ('connector' = 'print')
""")

t_env.execute_sql(
    "INSERT INTO console SELECT sensor_id, event_time, pm25, seq, produce_ts_ms FROM readings"
).wait()
