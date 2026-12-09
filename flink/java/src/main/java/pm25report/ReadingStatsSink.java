package pm25report;

import org.apache.flink.annotation.PublicEvolving;
import org.apache.flink.streaming.api.functions.sink.SinkFunction;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

@PublicEvolving
@SuppressWarnings("unused")
public class ReadingStatsSink implements SinkFunction<ReadingStats> {

    private static final long serialVersionUID = 1L;

    private static final Logger LOG = LoggerFactory.getLogger(ReadingStatsSink.class);

    @Override
    public void invoke(ReadingStats value, Context context) {
        LOG.info(value.toString());
    }
}
