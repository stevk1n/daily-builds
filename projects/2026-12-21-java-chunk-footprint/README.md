# Chunk Footprint

Enter two X/Z corners of a Minecraft Java build to see the chunk ranges it crosses and the region-file coordinates they fall into. It is an offline planning tool, not a world reader. A matching `.mca` file may not exist yet; nothing is opened or changed in your world.

## Run with JDK 17+

```sh
javac ChunkFootprint.java ChunkFootprintTest.java
java ChunkFootprint -16 -16 31 31
java ChunkFootprintTest
```

The sample spans 9 chunks and 4 region slots. Corners are block coordinates and inclusive; reverse order is fine and Y is ignored. Chunks are 16×16 blocks and regions span 32×32 chunks. The tool uses floor division for negative coordinates, so block X `-1` is in chunk X `-1`, not chunk `0`. Coordinates use signed 32-bit integers; this planner does not enforce in-game world borders. Region slot counts are geometric, not a guarantee of generated terrain or file size.
