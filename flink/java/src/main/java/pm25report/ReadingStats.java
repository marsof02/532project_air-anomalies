package pm25report;

import java.util.Objects;

public class ReadingStats {
    private String sensorId;

    private long windowStart;

    private long windowEnd;

    private double average;

    private double maximum;

    private long seq;

    private long runId;

    private long produceTsMs;


    public ReadingStats() {
    }

//    public ReadingStats(String sensorId, long windowStart, long windowEnd, double average, double maximum) {
//        this.sensorId = sensorId;
//        this.windowStart = windowStart;
//        this.windowEnd = windowEnd;
//        this.average = average;
//        this.maximum = maximum;
//    }

    public String getSensorId() {
        return sensorId;
    }

    public void setSensorId(String id) {
        this.sensorId = id;
    }

    public long getWindowStart() {
        return windowStart;
    }

    public void setWindowStart(long windowStart) {
        this.windowStart = windowStart;
    }

    public long getWindowEnd() {
        return windowEnd;
    }

    public void setWindowEnd(long windowEnd) {
        this.windowEnd = windowEnd;
    }

    public double getAverage() {
        return average;
    }

    public void setAverage(double average) {
        this.average = average;
    }

    public double getMaximum() {
        return maximum;
    }

    public void setMaximum(double maximum) {
        this.maximum = maximum;
    }

    public long getSeq() { return seq; }

    public void setSeq(long seq) { this.seq = seq; }

    public long getRunId() { return runId; }

    public void setRunId(long runId) { this.runId = runId; }

    public long getProduceTsMs() { return produceTsMs; }

    public void setProduceTsMs(long produceTsMs) { this.produceTsMs = produceTsMs; }


    @Override
    public boolean equals(Object o) {
        if (this == o) {
            return true;
        } else if (o == null || getClass() != o.getClass()) {
            return false;
        }
        ReadingStats readingStats = (ReadingStats) o;
        return Objects.equals(sensorId, readingStats.sensorId)
                && windowStart == readingStats.windowStart
                && windowEnd == readingStats.windowEnd
                && Double.compare(readingStats.average, average) == 0
                && Double.compare(readingStats.maximum, maximum) == 0
                && seq == readingStats.seq
                && runId == readingStats.runId
                && produceTsMs == readingStats.produceTsMs;
    }

    @Override
    public int hashCode() {
        return Objects.hash(sensorId, windowStart, windowEnd, average, maximum);
    }

    @Override
    public String toString() {
        return "ReadingStats{" + "sensorId=" + sensorId + ", windowStart=" + windowStart + ", windowEnd=" + windowEnd + ", average=" + average + ", maximum=" + maximum + ", seq=" + seq +  ", runId=" + runId +  ", produceTsMs=" + produceTsMs + '}';
    }
}
