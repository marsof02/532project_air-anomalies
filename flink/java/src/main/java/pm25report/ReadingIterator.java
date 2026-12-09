package pm25report;

import java.io.IOException;
import java.io.Serializable;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.Iterator;
import java.util.List;
import java.util.stream.Stream;

public class ReadingIterator implements Iterator<Reading>, Serializable {

    private static final long serialVersionUID = 1L;
    private static final List<Reading> data = new ArrayList<>();
    static Path dir = Path.of(
            System.getProperty(
                    "purpleair.data.dir",
                    "src/main/pm25report/sensordata"
            )
    );


    static {
        // Stream for only one sensor
//        try {
//            String original = Files.readString(Path.of("src/main/scratches/purpleair_data_i2.json"));
//            data = ReadingParser.parse(original);
//        } catch (IOException e) {
//            throw new RuntimeException(e);
//        }

        // Stream for all sensors
        try (Stream<Path> stream = Files.list(dir)) {
            stream.filter(Files::isRegularFile)
                    .forEach(file ->{
                try{
                    String original = Files.readString(file);
                    data.addAll(ReadingParser.parse(original));
                } catch (IOException e) {
                    Path fName = file.getFileName();
                    System.err.printf("Skipped unreadable file %s", fName);
                }
            });
        } catch (IOException e) {
            throw new RuntimeException(e);
        }

        data.sort(Comparator.comparingLong(Reading::getTimestamp));

    }

    private final boolean bounded;
    private int index = 0;

    private ReadingIterator(boolean bounded) throws IOException {
        this.bounded = bounded;
//        String js = Files.readString(Path.of("src/main/scratches/purpleair_data.json"));
//        this.data = ReadingParser.parse(js);
    }

    static ReadingIterator bounded() throws IOException {
        return new ReadingIterator(true);
    }

    static ReadingIterator unbounded() throws IOException {
        return new ReadingIterator(false);
    }

    @Override
    public boolean hasNext() {
        if (index < data.size()) {
            return true;
        } else if (!bounded) {
            index = 0;
            return true;
        } else {
            return false;
        }
    }

    @Override
    public Reading next() {
        return data.get(index++);
    }
}
