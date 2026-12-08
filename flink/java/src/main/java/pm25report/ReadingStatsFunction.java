package pm25report;

import org.apache.flink.streaming.api.functions.windowing.ProcessWindowFunction;
import org.apache.flink.streaming.api.windowing.windows.TimeWindow;
import org.apache.flink.util.Collector;

public class ReadingStatsFunction extends ProcessWindowFunction<Reading, ReadingStats, String, TimeWindow> {
    @Override
    public void process(String sensorId, Context context, Iterable<Reading> readings, Collector<ReadingStats> collector) {
        double sum = 0;
        double max = Double.NEGATIVE_INFINITY;
        int count = 0;
        Reading latestReading = null;


        for (Reading reading : readings) {
            sum += reading.getPm25();
            max = Math.max(max, reading.getPm25());
            count++;

            if (latestReading == null ||
                    reading.getTimestamp() > latestReading.getTimestamp()) {
                latestReading = reading;
            }
        }

        if (count > 0) {
            ReadingStats readingStats = new ReadingStats();
            readingStats.setSensorId(sensorId);
            readingStats.setWindowStart(context.window().getStart());
            readingStats.setWindowEnd(context.window().getEnd());
            readingStats.setAverage(sum / count);
            readingStats.setMaximum(max);
            readingStats.setSeq(latestReading.getSeq());
            readingStats.setRunId(latestReading.getRunId());
            readingStats.setProduceTsMs(latestReading.getProduceTsMs());
            collector.collect(readingStats);
        }
    }
}
