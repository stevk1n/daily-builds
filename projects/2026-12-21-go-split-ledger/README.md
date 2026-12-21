# Split Ledger

Compare two speedruns or obstacle-course attempts checkpoint by checkpoint. See whether a faster finish came from a stronger final section or from time saved earlier.

## Run (Go 1.20+)

```sh
go run . baseline.csv candidate.csv
go test ./...
```

The input is two CSV files with header `checkpoint,elapsed_ms`. Enter **cumulative** times as positive whole milliseconds. Use each checkpoint once and list the same checkpoints in course order in both files. The tool calculates segment times from elapsed times; it does not record runs itself.

Output is CSV. Both delta columns subtract baseline from candidate, so **negative is faster**. The sample loses 300 ms on Ramp but finishes 100 ms ahead. The tool reads both files without modifying them. There are no external dependencies.
If you open the report in a spreadsheet, import the checkpoint column as text, especially if the input came from someone else.
