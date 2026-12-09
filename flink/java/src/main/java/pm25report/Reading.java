package pm25report;

import java.util.Objects;

public class Reading {
    private String sensorId;

    private long timestamp;

    private double pm25;

    private long seq;

    private long runId;

    private long produceTsMs;


    public Reading() {
    }

//    public Reading(int sensorId, long timestamp, double pm25) {
//        this.sensorId = sensorId;
//        this.timestamp = timestamp;
//        this.pm25 = pm25;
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

    public double getPm25() {
        return pm25;
    }

    public void setPm25(double pm25) {
        this.pm25 = pm25;
    }

    public long getSeq() {
        return seq;
    }

    public void setSeq(long seq) {
        this.seq = seq;
    }

    public long getRunId() { return runId; }

    public void setRunId(long runId) {
        this.runId = runId;
    }

    public long getProduceTsMs() {
        return produceTsMs;
    }

    public void setProduceTsMs(long produceTsMs) {
        this.produceTsMs = produceTsMs;
    }


    @Override
    public boolean equals(Object o) {
        if (this == o) {
            return true;
        } else if (o == null || getClass() != o.getClass()) {
            return false;
        }
        Reading that = (Reading) o;
        return sensorId == that.sensorId && timestamp == that.timestamp && Double.compare(that.pm25, pm25) == 0
                && seq == that.seq
                && runId == that.runId
                && produceTsMs == that.produceTsMs;
    }

    @Override
    public int hashCode() {
        return Objects.hash(sensorId, timestamp, pm25);
    }

    @Override
    public String toString() {
        return "Reading{" + "sensorId=" + sensorId + ", timestamp=" + timestamp + ", pm25=" + pm25 + ", seq=" + seq + ", runId=" + runId +  ", produceTsMs=" + produceTsMs + '}';
    }
}
