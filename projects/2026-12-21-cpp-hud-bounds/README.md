# HUD Bounds

Check whether your game HUD widgets overlap or extend off-screen at a particular resolution. This reads a plain-text layout and reports collisions; it does not edit a game or capture its live HUD.

```sh
c++ -std=c++17 -O2 -Wall -Wextra -Wpedantic hud_bounds.cpp -o hud-bounds
./hud-bounds 640 360 sample.txt
sh test.sh ./hud-bounds
```

Each row is `ID X Y WIDTH HEIGHT`, separated by whitespace. Blank rows and full-line `#` comments are ignored. IDs are unique, case-sensitive, and use letters, digits, underscores or hyphens. Coordinates are integer pixels from the top-left (negative positions are allowed); dimensions are positive. Supports up to 1000 widgets. The sample reports an 800 px² overlap between `fps` and `coords`, and `hotbar` extends below the viewport.

Touching edges do not count as overlap, and only the visible portion of an overlap is counted. An outside or overlapping widget is reported but not treated as an input error. Invalid input returns exit code 1 without a partial report. No dependencies beyond a C++17 compiler and standard library; tests use common Linux shell utilities.
