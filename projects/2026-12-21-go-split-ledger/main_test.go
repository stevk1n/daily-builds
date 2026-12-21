package main

import (
	"bytes"
	"strings"
	"testing"
)

func TestSample(t *testing.T) {
	var out bytes.Buffer
	if err := run([]string{"baseline.csv", "candidate.csv"}, &out); err != nil {
		t.Fatal(err)
	}
	want := "checkpoint,baseline_split_ms,candidate_split_ms,split_delta_ms,elapsed_delta_ms\nGate,1200,1100,-100,-100\nRamp,800,1100,300,200\nFinish,1600,1300,-300,-100\n"
	if out.String() != want {
		t.Fatalf("got %q", out.String())
	}
}

func TestReadRun(t *testing.T) {
	cases := map[string]string{
		"bad header":  "name,ms\nA,1\n",
		"empty":       "checkpoint,elapsed_ms\n",
		"duplicate":   "checkpoint,elapsed_ms\nA,1\n A ,2\n",
		"same time":   "checkpoint,elapsed_ms\nA,1\nB,1\n",
		"backwards":   "checkpoint,elapsed_ms\nA,2\nB,1\n",
		"zero":        "checkpoint,elapsed_ms\nA,0\n",
		"overflow":    "checkpoint,elapsed_ms\nA,9223372036854775808\n",
		"blank":       "checkpoint,elapsed_ms\n ,1\n",
		"control":     "checkpoint,elapsed_ms\nA\tB,1\n",
		"extra field": "checkpoint,elapsed_ms\nA,1,2\n",
	}
	for name, input := range cases {
		t.Run(name, func(t *testing.T) {
			if _, err := readRun(strings.NewReader(input)); err == nil {
				t.Fatal("accepted invalid CSV")
			}
		})
	}
}

func TestQuotedCheckpoint(t *testing.T) {
	got, err := readRun(strings.NewReader("checkpoint,elapsed_ms\r\n\"Gate, West\",42\r\n"))
	if err != nil || len(got) != 1 || got[0] != (checkpoint{"Gate, West", 42}) {
		t.Fatalf("%v %v", got, err)
	}
}

func TestCompareRejectsDifferentCourse(t *testing.T) {
	for _, other := range [][]checkpoint{{{"A", 1}}, {{"B", 1}, {"A", 2}}} {
		var out bytes.Buffer
		if err := compare(&out, []checkpoint{{"A", 1}, {"B", 2}}, other); err == nil || out.Len() != 0 {
			t.Fatalf("expected rejection before output, got %v %q", err, out.String())
		}
	}
}
