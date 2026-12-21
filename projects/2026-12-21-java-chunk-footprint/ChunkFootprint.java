import java.io.PrintStream;
import java.util.Locale;

public final class ChunkFootprint {
    private static final int CHUNK = 16;
    private static final int REGION = 32 * CHUNK;

    record Grid(long minX, long minZ, long maxX, long maxZ) {
        long count() {
            return Math.multiplyExact(maxX - minX + 1, maxZ - minZ + 1);
        }

        String report(String label) {
            return String.format(Locale.ROOT, "%s: X %d..%d, Z %d..%d (%d)",
                                 label, minX, maxX, minZ, maxZ, count());
        }
    }

    private static Grid cover(int x1, int z1, int x2, int z2, int size) {
        return new Grid(Math.floorDiv(Math.min(x1, x2), size),
                        Math.floorDiv(Math.min(z1, z2), size),
                        Math.floorDiv(Math.max(x1, x2), size),
                        Math.floorDiv(Math.max(z1, z2), size));
    }

    static String describe(int x1, int z1, int x2, int z2) {
        Grid chunks = cover(x1, z1, x2, z2, CHUNK);
        Grid regions = cover(x1, z1, x2, z2, REGION);
        return chunks.report("Chunks") + "\n" + regions.report("Region slots (.mca)") + "\n"
                + String.format(Locale.ROOT, "Corner region names: r.%d.%d.mca to r.%d.%d.mca\n",
                                regions.minX(), regions.minZ(), regions.maxX(), regions.maxZ());
    }

    static int run(String[] args, PrintStream out, PrintStream err) {
        if (args.length != 4) {
            err.println("Usage: java ChunkFootprint X1 Z1 X2 Z2");
            return 1;
        }
        try {
            int[] coord = new int[4];
            for (int i = 0; i < coord.length; ++i) {
                if (!args[i].matches("-?[0-9]+")) throw new NumberFormatException();
                coord[i] = Integer.parseInt(args[i]);
            }
            out.print(describe(coord[0], coord[1], coord[2], coord[3]));
            return out.checkError() ? 1 : 0;
        } catch (NumberFormatException e) {
            err.println("Coordinates must be signed 32-bit block integers.");
            return 1;
        }
    }

    public static void main(String[] args) {
        System.exit(run(args, System.out, System.err));
    }
}
