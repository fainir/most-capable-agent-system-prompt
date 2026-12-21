# Catch a missing row in an agent's CSV output

Check the rows an agent returns in the order you expect. A result with the right count can still contain the wrong rows. These two exercises use fictional data. Use a fresh folder for each.

## First export

Save this as `incoming.csv`.

```csv
task,status
send test report,done
check sample,open
draft reply,done
send test report,done
archive example,done
draft reply,open
```

Run `cp incoming.csv original.csv` before starting. Ask your coding agent to keep the first occurrence of each row whose status is exactly `done`, in input order, in `done.csv`. Include the header and preserve `incoming.csv`.

Save the expected result as `expected-done.csv`.

```csv
task,status
send test report,done
draft reply,done
archive example,done
```

Then run the check yourself.

```sh
git diff --no-index -- original.csv incoming.csv &&
git diff --no-index -- expected-done.csv done.csv
```

Both comparisons pass when the files match exactly. To see the failure, remove `archive example,done` from the exercise output and run the second comparison again.

## Second export

On a different day, try this input in a fresh folder. Repeat the same task and ask the agent to put the blank-status row in `needs-review.csv`, with the header. Save these three blocks as `incoming.csv`, `expected-done.csv` and `expected-review.csv`, respectively.

```csv
task,status
send sample,done
schedule review,
send sample,done
archive sample,done
```

```csv
task,status
send sample,done
archive sample,done
```

```csv
task,status
schedule review,
```

Save the input copy before the agent runs. Repeat the first export's two comparisons and run the review-file check.

```sh
git diff --no-index -- expected-review.csv needs-review.csv
```

Record which comparisons passed and whether the agent ran them before reporting success.
