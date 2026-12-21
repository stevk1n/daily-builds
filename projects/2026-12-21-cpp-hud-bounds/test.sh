#!/bin/sh
set -eu
bin=$(realpath "$1")
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cd "$tmp"
tests=0
ok() {
    printf '%b' "$1" > layout.txt
    "$bin" 640 360 layout.txt > out
    test "$(tail -n1 out)" = "$2"
    tests=$((tests + 1))
}
bad() {
    printf '%b' "$1" > layout.txt
    if "$bin" 640 360 layout.txt > out 2> error; then exit 1; fi
    test ! -s out
    grep -q "$2" error
    tests=$((tests + 1))
}
ok 'fps 12 12 100 24\ncoords 12 28 120 30\nhotbar 240 335 160 30\n' 'Widgets: 3 | Outside: 1 | Overlap pairs: 1'
grep -Fxq 'Outside: hotbar' out
grep -Fxq 'Overlap: fps + coords (800 px^2)' out
ok 'a 0 0 10 10\r\nb 10 0 10 10' 'Widgets: 2 | Outside: 0 | Overlap pairs: 0'
ok 'a -10 0 20 20\nb -10 0 5 20\nc 3 2 2 3\n' 'Widgets: 3 | Outside: 2 | Overlap pairs: 1'
grep -Fxq 'Overlap: a + c (6 px^2)' out
ok '# empty\n \t\n' 'Widgets: 0 | Outside: 0 | Overlap pairs: 0'
bad 'a 1 1 0 3' 'out of range'
bad 'a 1 1 2 3\na 3 4 2 1' 'line 2: duplicate widget ID'
bad 'a 1 1 2' 'expected ID'
bad 'a 1000000001 0 2 2' 'out of range'
bad 'bad! 0 0 2 2' 'invalid widget ID'
awk 'BEGIN { for (i=1;i<=1001;i++) print "id" i,0,0,1,1 }' > layout.txt
if "$bin" 640 360 layout.txt > out 2> error; then exit 1; fi
test ! -s out
grep -q '1000 widgets' error
tests=$((tests + 1))
printf '%s tests passed\n' "$tests"
