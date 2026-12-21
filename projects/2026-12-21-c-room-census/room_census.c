#include <stdio.h>
#include <stdlib.h>

enum { SIDE = 512, CAP = SIDE * SIDE };
static char tiles[CAP];
static int queue[CAP];

static int read_map(FILE *in, size_t *width, size_t *cells) {
    size_t height = 0, col = 0;
    int ch;
    for (;;) {
        ch = fgetc(in);
        if (ch == '\r') {
            ch = fgetc(in);
            if (ch != '\n') return 0;
        }
        if (ch == '\n' || (ch == EOF && col != 0)) {
            if (col == 0 || (height != 0 && col != *width)) return 0;
            *width = col;
            ++height;
            col = 0;
        } else if (ch != EOF) {
            if ((ch != '.' && ch != '#') || col == SIDE || height == SIDE) return 0;
            tiles[(*cells)++] = (char)ch;
            ++col;
        }
        if (ch == EOF) return !ferror(in) && height != 0;
    }
}

static void visit(int p, int *tail) {
    if (tiles[p] == '.') {
        tiles[p] = '+';
        queue[(*tail)++] = p;
    }
}

int main(int argc, char **argv) {
    size_t width = 0, cells = 0;
    FILE *in;
    if (argc != 2) {
        fputs("Usage: room-census MAP.txt\n", stderr);
        return EXIT_FAILURE;
    }
    in = fopen(argv[1], "rb");
    if (in == NULL) {
        perror(argv[1]);
        return EXIT_FAILURE;
    }
    int valid = read_map(in, &width, &cells);
    if (fclose(in) != 0 || !valid) {
        fputs("Invalid map: expected a nonempty rectangular grid of . and # (max 512x512).\n", stderr);
        return EXIT_FAILURE;
    }
    int rooms = 0, floor = 0, largest = 0, isolated = 0;
    int w = (int)width, n = (int)cells;
    for (int i = 0; i < n; ++i) {
        if (tiles[i] != '.') continue;
        int tail = 0;
        visit(i, &tail);
        for (int head = 0; head < tail; ++head) {
            int p = queue[head];
            if (p % w != 0) visit(p - 1, &tail);
            if (p % w + 1 < w) visit(p + 1, &tail);
            if (p >= w) visit(p - w, &tail);
            if (p + w < n) visit(p + w, &tail);
        }
        printf("Room %d: %d tiles (first: row %d, col %d)\n", ++rooms, tail, i / w + 1, i % w + 1);
        floor += tail;
        if (largest < tail) largest = tail;
        if (tail == 1) ++isolated;
    }
    printf("Rooms: %d | Walkable: %d | Largest: %d | Isolated: %d\n", rooms, floor, largest, isolated);
    return fflush(stdout) == EOF ? EXIT_FAILURE : EXIT_SUCCESS;
}
