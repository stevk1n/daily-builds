# Beat Grid

Turn a song tempo into a CSV of markers for video cuts or game animations. Runs locally with Node.js 20+ and no packages.

```sh
node beat-grid.mjs 120 30 2 > markers.csv
node --test beat-grid.test.mjs
```

Arguments: `BPM FPS BARS [BEATS_PER_BAR [OFFSET_MS]]`. Bars and beats are one-based; time and video frame count start at zero by default. For example, `node beat-grid.mjs 120 30 2 3 250` uses three beats per bar and starts the grid 250 ms into the timeline.

`BPM` and `FPS` accept positive decimal values up to 1000, with up to three fractional digits. Offset can be zero or positive (up to 24 hours). Up to 1000 bars and 16 beats per bar. At constant tempo, each marker is computed from the start and independently rounded to the nearest millisecond and frame (ties round up). At high tempos or low frame rates, two beats may land on the same frame. `29.97` is the exact decimal input, not NTSC timecode or a promise of editor-specific import. This utility doesn't detect beats or read audio files.
