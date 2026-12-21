#!/bin/sh
set -eu
bin=$(realpath "${1:-./room-census}")
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
cd "$work"
total=0
ok() {
    printf '%b' "$1" > map.txt
    "$bin" map.txt > out
    test "$(tail -n 1 out)" = "$2"
    total=$((total + 1))
}
bad() {
    printf '%b' "$1" > map.txt
    if "$bin" map.txt > out 2> err; then exit 1; fi
    test ! -s out
    grep -q 'Invalid map' err
    total=$((total + 1))
}
ok '..#.\n.##.\n###.\n.###\n' 'Rooms: 3 | Walkable: 7 | Largest: 3 | Isolated: 1'
grep -Fxq 'Room 3: 1 tiles (first: row 4, col 1)' out
ok '.#\r\n#.' 'Rooms: 2 | Walkable: 2 | Largest: 1 | Isolated: 2'
ok '###\n###' 'Rooms: 0 | Walkable: 0 | Largest: 0 | Isolated: 0'
ok '.\n.' 'Rooms: 1 | Walkable: 2 | Largest: 2 | Isolated: 0'
bad ''
bad '#.\n#'
bad '..\n\n'
bad '.x'
bad '.\000'
awk 'BEGIN { for (y=0;y<512;y++) { for (x=0;x<512;x++) printf "."; print "" } }' > map.txt
"$bin" map.txt > out
test "$(tail -n 1 out)" = 'Rooms: 1 | Walkable: 262144 | Largest: 262144 | Isolated: 0'
total=$((total + 1))
printf '.\n' >> map.txt
if "$bin" map.txt > out 2> err; then exit 1; fi
grep -q 'Invalid map' err
total=$((total + 1))
printf '%d tests passed\n' "$total"
