package pm25report;

import org.apache.flink.api.common.serialization.SimpleStringSchema;
import org.apache.flink.connector.base.DeliveryGuarantee;
import org.apache.flink.connector.kafka.sink.KafkaRecordSerializationSchema;
import org.apache.flink.connector.kafka.sink.KafkaSink;

import java.nio.charset.StandardCharsets;

public class ReadingKafkaSink {

    public static KafkaSink<ReadingStats> create() {

        String brokers = System.getenv().getOrDefault(
                "KAFKA_BOOTSTRAP_SERVERS",
                "localhost:9094"
        );

        return KafkaSink.<ReadingStats>builder()
                .setBootstrapServers(brokers)
                .setRecordSerializer(
                        KafkaRecordSerializationSchema
                                .<ReadingStats>builder()
                                .setTopic("aq-anomalies")
                                .setKeySerializationSchema(stats ->
                                        stats.getSensorId()
                                                .getBytes(StandardCharsets.UTF_8)
                                )
                                .setValueSerializationSchema(
                                        stats -> {
                                            try {
                                                return ReadingParser
                                                        .statsToKafkaJson(stats)
                                                        .getBytes(StandardCharsets.UTF_8);
                                            } catch (Exception e) {
                                                throw new RuntimeException(
                                                        "Failed to serialize reading statistics", e
                                                );
                                            }
                                        }
                                )
                                .build()
                )
                .setDeliveryGuarantee(
                        DeliveryGuarantee.NONE
                )
                .build();
    }
}
