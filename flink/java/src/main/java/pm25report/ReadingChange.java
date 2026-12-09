package pm25report;

import java.util.Objects;

public class ReadingChange {
    private String sensorId;

    private long timestamp;

    private double change;

    private long seq;

    private long runId;

    private long produceTsMs;


    public ReadingChange() {
    }

//    public ReadingChange(String sensorId, long timestamp, double change) {
//        this.sensorId = sensorId;
//        this.timestamp = timestamp;
//        this.change = change;
//    }

    public String getSensorId() {
        return sensorId;
    }

    public void setSensorId(String sensorId) {
        this.sensorId = sensorId;
    }

    public long getTimestamp() {
        return timestamp;
    }

    public void setTimestamp(long timestamp) {
        this.timestamp = timestamp;
    }

    public double getChange() {
        return change;
    }

    public void setChange(double change) {
        this.change = change;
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
        ReadingChange that = (ReadingChange) o;
        return sensorId == that.sensorId && timestamp == that.timestamp && Double.compare(that.change, change) == 0
                && seq == that.seq
                && runId == that.runId
                && produceTsMs == that.produceTsMs;
    }

    @Override
    public int hashCode() {
        return Objects.hash(sensorId, timestamp, change);
    }

    @Override
    public String toString() {
        return "ReadingChange{" + "sensorId=" + sensorId + ", timestamp=" + timestamp + ", change=" + change + ", seq=" + seq + ", runId=" + runId +  ", produceTsMs=" + produceTsMs + '}';
    }
}
