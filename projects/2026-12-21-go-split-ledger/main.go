package main

import (
	"encoding/csv"
	"fmt"
	"io"
	"os"
	"strconv"
	"strings"
	"unicode"
)

type checkpoint struct {
	name string
	ms   int64
}

func readRun(in io.Reader) ([]checkpoint, error) {
	r := csv.NewReader(in)
	r.FieldsPerRecord = 2
	header, err := r.Read()
	if err != nil || header[0] != "checkpoint" || header[1] != "elapsed_ms" {
		return nil, fmt.Errorf("expected CSV header checkpoint,elapsed_ms")
	}
	var points []checkpoint
	seen := make(map[string]bool)
	var last int64
	for {
		row, err := r.Read()
		if err == io.EOF {
			break
		}
		if err != nil {
			return nil, err
		}
		name := strings.TrimSpace(row[0])
		ms, err := strconv.ParseInt(strings.TrimSpace(row[1]), 10, 64)
		if name == "" || strings.IndexFunc(name, unicode.IsControl) >= 0 || seen[name] {
			return nil, fmt.Errorf("checkpoint %d has a blank, invalid or duplicate name", len(points)+1)
		}
		if err != nil || ms <= last {
			return nil, fmt.Errorf("checkpoint %q needs a positive elapsed_ms greater than the previous one", name)
		}
		points = append(points, checkpoint{name, ms})
		seen[name] = true
		last = ms
	}
	if len(points) == 0 {
		return nil, fmt.Errorf("no checkpoints found")
	}
	return points, nil
}

func load(path string) ([]checkpoint, error) {
	f, err := os.Open(path)
	if err != nil {
		return nil, err
	}
	defer f.Close()
	return readRun(f)
}

func compare(out io.Writer, a, b []checkpoint) error {
	if len(a) != len(b) {
		return fmt.Errorf("different checkpoint counts: %d and %d", len(a), len(b))
	}
	if len(a) == 0 {
		return fmt.Errorf("no checkpoints found")
	}
	for i := range a {
		if a[i].name != b[i].name {
			return fmt.Errorf("checkpoint %d differs: %q vs %q", i+1, a[i].name, b[i].name)
		}
	}
	w := csv.NewWriter(out)
	if err := w.Write([]string{"checkpoint", "baseline_split_ms", "candidate_split_ms", "split_delta_ms", "elapsed_delta_ms"}); err != nil {
		return err
	}
	var aPrev, bPrev int64
	for i, ap := range a {
		bp := b[i]
		aSplit, bSplit := ap.ms-aPrev, bp.ms-bPrev
		if err := w.Write([]string{ap.name, strconv.FormatInt(aSplit, 10), strconv.FormatInt(bSplit, 10),
			strconv.FormatInt(bSplit-aSplit, 10), strconv.FormatInt(bp.ms-ap.ms, 10)}); err != nil {
			return err
		}
		aPrev, bPrev = ap.ms, bp.ms
	}
	w.Flush()
	return w.Error()
}

func run(args []string, out io.Writer) error {
	if len(args) != 2 {
		return fmt.Errorf("usage: split-ledger BASELINE.csv CANDIDATE.csv")
	}
	a, err := load(args[0])
	if err != nil {
		return fmt.Errorf("baseline: %w", err)
	}
	b, err := load(args[1])
	if err != nil {
		return fmt.Errorf("candidate: %w", err)
	}
	return compare(out, a, b)
}

func main() {
	if err := run(os.Args[1:], os.Stdout); err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}
