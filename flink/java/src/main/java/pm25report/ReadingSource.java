package pm25report;

import org.apache.flink.annotation.Public;
import org.apache.flink.streaming.api.functions.source.FromIteratorFunction;

import java.io.IOException;
import java.io.Serializable;
import java.util.Iterator;


@Public
public class ReadingSource extends FromIteratorFunction<Reading> {

    private static final long serialVersionUID = 1L;

    public ReadingSource() throws IOException {
        super(new RateLimitedIterator<>(ReadingIterator.bounded()));
    }

    private static class RateLimitedIterator<T> implements Iterator<T>, Serializable {

        private static final long serialVersionUID = 1L;

        private final Iterator<T> inner;

        private RateLimitedIterator(Iterator<T> inner) {
            this.inner = inner;
        }

        @Override
        public boolean hasNext() {
            return inner.hasNext();
        }

        @Override
        public T next() {
            try {
                Thread.sleep(100);
            } catch (InterruptedException e) {
                throw new RuntimeException(e);
            }
            return inner.next();
        }
    }
}
