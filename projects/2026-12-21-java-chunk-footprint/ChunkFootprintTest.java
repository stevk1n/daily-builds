import java.io.ByteArrayOutputStream;
import java.io.PrintStream;
import java.nio.charset.StandardCharsets;

public final class ChunkFootprintTest {
    private static void has(String text, String expected) {
        if (!text.contains(expected)) throw new AssertionError(text + " missing " + expected);
    }
    private static void same(Object actual, Object expected) {
        if (!actual.equals(expected)) throw new AssertionError(actual + " != " + expected);
    }
    private static String cli(int expectedStatus, String expectedError, String... args) {
        var stdout = new ByteArrayOutputStream();
        var stderr = new ByteArrayOutputStream();
        try (var out = new PrintStream(stdout, false, StandardCharsets.UTF_8);
             var err = new PrintStream(stderr, false, StandardCharsets.UTF_8)) {
            same(ChunkFootprint.run(args, out, err), expectedStatus);
        }
        String report = stdout.toString(StandardCharsets.UTF_8);
        if (expectedStatus != 0) same(report, "");
        has(stderr.toString(StandardCharsets.UTF_8), expectedError);
        return report;
    }
    public static void main(String[] args) {
        has(ChunkFootprint.describe(0,0,15,15), "Chunks: X 0..0, Z 0..0 (1)");
        has(ChunkFootprint.describe(15,15,16,16), "Chunks: X 0..1, Z 0..1 (4)");
        has(ChunkFootprint.describe(-1,-1,0,0), "Chunks: X -1..0, Z -1..0 (4)");
        has(ChunkFootprint.describe(-16,-16,-16,-16), "Chunks: X -1..-1, Z -1..-1 (1)");
        has(ChunkFootprint.describe(-17,0,-16,0), "Chunks: X -2..-1, Z 0..0 (2)");
        has(ChunkFootprint.describe(-513,511,-512,512), "Region slots (.mca): X -2..-1, Z 0..1 (4)");
        same(ChunkFootprint.describe(15,-3,-5,9), ChunkFootprint.describe(-5,9,15,-3));
        has(ChunkFootprint.describe(Integer.MIN_VALUE, Integer.MIN_VALUE, Integer.MAX_VALUE, Integer.MAX_VALUE),
            "(72057594037927936)");
        has(cli(0, "", "-16", "-16", "31", "31"), "Corner region names: r.-1.-1.mca to r.0.0.mca");
        cli(1, "Usage:");
        cli(1, "signed 32-bit", "0", "0", "0", "2147483648");
        cli(1, "signed 32-bit", "0", "Ⅳ", "0", "0");
        System.out.println("12 tests passed");
    }
}
