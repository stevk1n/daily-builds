# Room Census

Room Census is a read-only tile map checker for level designers. It lists every connected walkable area, so isolated tiles or a room you accidentally walled off are easy to spot.

## Run

With a C11 compiler:

```sh
cc -std=c11 -O2 -Wall -Wextra -Wpedantic room_census.c -o room-census
./room-census sample.txt
```

The sample has three rooms, seven walkable tiles and one isolated tile. The first tile of each room is reported in row-major order (coordinates start at 1). `.` is walkable; `#` is solid. Diagonals do not connect. Input must be rectangular, up to 512 rows by 512 columns, with LF or CRLF line endings; a final newline is optional. No game files are modified. A bad input returns a nonzero exit code and prints an error.

## Test

On Linux, build as above and run `sh test.sh ./room-census`. The tests cover the sample, diagonal separation, all-wall maps, a single column, malformed input and size limits.
