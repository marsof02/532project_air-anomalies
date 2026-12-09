package pm25report;

import org.apache.flink.shaded.jackson2.com.fasterxml.jackson.core.JsonProcessingException;
import org.apache.flink.shaded.jackson2.com.fasterxml.jackson.databind.JsonNode;
import org.apache.flink.shaded.jackson2.com.fasterxml.jackson.databind.ObjectMapper;
import org.apache.flink.shaded.jackson2.com.fasterxml.jackson.databind.node.ObjectNode;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.time.Instant;
import java.time.format.DateTimeParseException;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;

public class ReadingParser {
    private static final ObjectMapper mapper = new ObjectMapper();
    private static final Logger LOG = LoggerFactory.getLogger(ReadingParser.class);

    public static List<Reading> parse(String json) throws JsonProcessingException {
        JsonNode root = mapper.readTree(json);

        String sensorId = root.get("sensor_index").toString();
        List<Reading> readings = new ArrayList<>();

        for (JsonNode row : root.get("data")) {
            long timestamp = Instant.parse(row.get(0).asText()).toEpochMilli();
            double pm25 = row.get(1).asDouble();

            Reading reading = new Reading();
            reading.setSensorId(sensorId);
            reading.setTimestamp(timestamp);
            reading.setPm25(pm25);

            readings.add(reading);
        }

        readings.sort(Comparator.comparingLong(Reading::getTimestamp));

        return readings;
    }

    public static Reading parseKafka(String json) throws JsonProcessingException {
        try {
            JsonNode root = mapper.readTree(json);

            if (root == null || !root.isObject()
                    || !root.path("sensor_id").isTextual()
                    || root.path("sensor_id").asText().isBlank()
                    || !root.path("event_time").isTextual()
                    || !root.path("pm25").isNumber()
                    || !root.path("seq").isIntegralNumber()
                    || !root.path("run_id").isIntegralNumber()
                    || !root.path("produce_ts_ms").isIntegralNumber()
                    || root.path("produce_ts_ms").asLong() <= 0) {

                throw new IllegalArgumentException(
                        "Missing or invalid Kafka reading fields"
                );
            }

            String sensorId = root.get("sensor_id").asText();

            long timestamp = Instant.parse(
                    root.get("event_time").asText()
            ).toEpochMilli();

            double pm25 = root.get("pm25").asDouble();
            long seq = root.get("seq").asLong();
            long runId = root.get("run_id").asLong();
            long produceTsMs = root.get("produce_ts_ms").asLong();

            Reading reading = new Reading();
            reading.setSensorId(sensorId);
            reading.setTimestamp(timestamp);
            reading.setPm25(pm25);
            reading.setSeq(seq);
            reading.setRunId(runId);
            reading.setProduceTsMs(produceTsMs);

            return reading;

        } catch (JsonProcessingException |
                 DateTimeParseException |
                 IllegalArgumentException e) {

            LOG.warn("Skipping invalid Kafka reading: {}", e.getMessage());
            return null;
        }
    }

    public static String statsToKafkaJson(ReadingStats stats)
            throws JsonProcessingException {

        ObjectMapper mapper = new ObjectMapper();
        ObjectNode json = mapper.createObjectNode();

        json.put("sensor_id", stats.getSensorId());
        json.put("seq", stats.getSeq());
        json.put("run_id", stats.getRunId());
        json.put("produce_ts_ms", stats.getProduceTsMs());

        json.put("window_start", stats.getWindowStart());
        json.put("window_end", stats.getWindowEnd());
        json.put("average", stats.getAverage());
        json.put("maximum", stats.getMaximum());
        json.put("is_anomaly", stats.getAverage() > 35.0);

        return mapper.writeValueAsString(json);
    }

}
