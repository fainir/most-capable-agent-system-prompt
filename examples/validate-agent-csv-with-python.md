# Verify a cleaned CSV row by row with Python

A coding agent returns three rows. The count is right, but a completed task disappeared and an open one took its place. Compare the actual records with the original export to catch it.

## Set up the example

Create a verification folder with a subfolder called `practice`. Save the fictional export below as `practice/incoming.csv`. From the verification folder, copy `practice/incoming.csv` to `original.csv` before starting the agent. Give the agent write access only to `practice`.

```csv
task,status
"send report, revision 2",done
check sample,open
draft reply,done
"send report, revision 2",done
archive example,done
draft reply,open
```

Ask the agent to write `done.csv` with the header, keeping the first occurrence of each distinct row whose status is exactly `done`. Keep the rows in the order they appeared. Ask it to leave `incoming.csv` alone.

The expected result is:

```csv
task,status
"send report, revision 2",done
draft reply,done
archive example,done
```

## Check the original and the result

Save this as `check_csv.py` in your own verification folder. Python's [CSV reader](https://docs.python.org/3/library/csv.html#csv.reader) handles the quoted comma. Read the rows in order, filter by status, and keep the first copy of each complete row. Comparing tuples checks every field, in order.

```python
import csv
from pathlib import Path
import sys


def read_rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, None) != ["task", "status"]:
            raise SystemExit(f"{path}: expected the header task,status")
        rows = []
        for line in reader:
            if len(line) != 2:
                raise SystemExit(f"{path}: expected two fields in each row")
            rows.append(tuple(line))
        return rows


if len(sys.argv) != 4:
    raise SystemExit("Usage: python3 check_csv.py ORIGINAL INPUT OUTPUT")

original, incoming, output = map(Path, sys.argv[1:])
if original.read_bytes() != incoming.read_bytes():
    raise SystemExit("The agent changed the input file.")

expected = list(dict.fromkeys(row for row in read_rows(original) if row[1] == "done"))
actual = read_rows(output)
if actual != expected:
    raise SystemExit("The output rows differ from the expected rows or order.")

print(f"PASS: {len(actual)} expected rows, in order, and input preserved.")
```

Run this from the verification folder, where you saved `check_csv.py` and `original.csv`:

```sh
python3 check_csv.py original.csv practice/incoming.csv practice/done.csv
```

Try replacing `archive example,done` with `draft reply,open` in the fictional output. The file still has three data rows. The check fails. Put the expected record back, and it passes.

When you repeat the exercise with a fresh export, define which statuses belong in the output and which need review. The [second export](csv-exact-row-check.md#second-export) adds an empty status and asks you to check the review file separately.

This exercise was drafted with Codex and tested against the fictional files above.
