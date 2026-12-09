package pm25report;

import org.apache.flink.api.common.state.ValueState;
import org.apache.flink.api.common.state.ValueStateDescriptor;
import org.apache.flink.api.common.typeinfo.Types;
import org.apache.flink.configuration.Configuration;
import org.apache.flink.streaming.api.functions.KeyedProcessFunction;
import org.apache.flink.util.Collector;


public class ReadingChangeFunction extends KeyedProcessFunction<String, Reading, ReadingChange> {

    private transient ValueState<Double> previousPm25;

    // Registering state before the function starts processing data
    @Override
    public void open(Configuration parameters) {
        ValueStateDescriptor<Double> descriptor = new ValueStateDescriptor<>("previous-pm25", Types.DOUBLE);
        previousPm25 = getRuntimeContext().getState(descriptor);
    }


    @Override
    public void processElement(Reading reading, Context context, Collector<ReadingChange> collector) throws Exception {

        // Retrieve previous PM2.5 reading for this sensor
        Double previous = previousPm25.value();

        // Calculate change if previous reading exists
        if (previous != null) {
            double change = reading.getPm25() - previous;

            ReadingChange readingChange = new ReadingChange();
            readingChange.setSensorId(reading.getSensorId());
            readingChange.setTimestamp(reading.getTimestamp());
            readingChange.setChange(change);
            readingChange.setSeq(reading.getSeq());
            readingChange.setRunId(reading.getRunId());
            readingChange.setProduceTsMs(reading.getProduceTsMs());
            collector.collect(readingChange);
        }

        // Store current reading for next comparison
        previousPm25.update(reading.getPm25());
    }
}
