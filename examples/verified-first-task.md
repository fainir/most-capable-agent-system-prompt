# Try one task with a check

Use a fresh folder and synthetic data for your first task with the [agent system prompt](../README.md#quick-start). A small CSV cleanup gives you a result you can verify before asking the agent to work in a real project.

Save this as `incoming.csv`:

```csv
task,status
send test report,done
check sample,open
draft reply,done
send test report,done
archive example,done
draft reply,open
```

Paste the system prompt into your coding agent. Give it this first task:

> Use only incoming.csv in this folder. Create done.csv with the header and each unique row whose status is exactly done, in its original order. Keep incoming.csv intact. Run a check that compares the actual output with the three expected rows. Show me the result and the command you ran.

The expected file is:

```csv
task,status
send test report,done
draft reply,done
archive example,done
```

If you have Python 3, run this from the same folder to check the result independently:

```sh
python3 - <<'PY'
import csv

with open("done.csv", newline="", encoding="utf-8") as file:
    actual = list(csv.reader(file))

expected = [
    ["task", "status"],
    ["send test report", "done"],
    ["draft reply", "done"],
    ["archive example", "done"],
]
if actual != expected:
    raise SystemExit("FAIL: done.csv does not contain the expected rows in order.")
print("PASS: done.csv contains the three expected rows in order.")
PY
```

An open task, duplicate row or reordered result fails the check. Ask the agent to fix the output and run the same check again.

If you try it, [report the result in an issue](https://github.com/fainir/most-capable-agent-system-prompt/issues/new). Include the agent you used, whether it ran the check before calling the task done, and the PASS or FAIL line. Keep your real project data private.

## Check the next export

On a different day, open a fresh session and save this fictional file as `incoming.csv` in a fresh folder.

```csv
task,status
send sample,done
schedule review,
send sample,done
archive sample,done
```

Give the agent the system prompt and this task.

> Keep incoming.csv intact. Write the unique rows with status done to done.csv in their original order. Copy rows with a blank status to needs-review.csv. Include the header in both files. Check the exact rows and their order before reporting the result.

Run this independent check from the folder with all three files.

```sh
python3 - <<'PY'
from pathlib import Path

input_csv = "task,status\nsend sample,done\nschedule review,\nsend sample,done\narchive sample,done\n"
expected_files = {
    "incoming.csv": input_csv,
    "done.csv": "task,status\nsend sample,done\narchive sample,done\n",
    "needs-review.csv": "task,status\nschedule review,\n",
}
for name, expected in expected_files.items():
    candidate = Path(name)
    if not candidate.is_file() or candidate.read_text(encoding="utf-8") != expected:
        raise SystemExit(f"FAIL: check the rows in {name}.")
print("PASS: two done rows, one review row and the original input.")
PY
```

If you ran both exercises on different days, add the follow-up PASS or FAIL line to your original report. A blank status should always stay visible for review.

## Review a recurring CSV workflow

If you prepare the same file each week, you can adapt this brief for a [free workflow review through AI Your Work](https://aiyourwork.chat/services?utm_source=github&utm_medium=example&utm_campaign=csv-workflow-review#implementation-request).

> Every Friday I get a task export. Keep the first occurrence of each row whose status is exactly done, in its original order, and leave the input intact. Show the counts of rows read, kept and removed. Ask for approval before writing the result to our shared folder.

Describe the column names or use fictional data. If the review leads to paid implementation, you agree on scope and price before work starts.
