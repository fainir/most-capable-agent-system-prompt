# Check a weekly session report

Cuppa’s founder wants four numbers from last week. Its planned session model records when a session actually starts. Joiners may be able to attend without an account. Start with a report over those planned server records. Only a stable member identity the product already has can establish a return visit. [Analytics request](https://github.com/hanoah/cuppa/issues/44) · [Session model](https://github.com/hanoah/cuppa/issues/13) · [Joiner journey](https://github.com/hanoah/cuppa/issues/4).

## Run the example

Run from the repository root with Python 3.10 or later.

~~~sh
python3 -I examples/weekly-session-report.py
~~~

The [fixture](weekly-session-report.py) runs seven tests and prints the figures below for a fictional week. It uses the standard library, reads no user data and makes no network requests.

| Measure | This example | How to count it |
| --- | ---: | --- |
| Sessions started | 2 | One per server-recorded start in the week. |
| Joins | 4 | One per admitted attendance record. A retry of the same record counts once. A new admitted visit counts again. |
| Median stay | 30 minutes | Use the two visits that recorded a departure before the cutoff. Show the sample size beside the median. |
| Returning members | 1 | Count each known member who joined in both this week and the immediately preceding week. Show the number of known members alongside it. |

The sample runs from Monday, November 30, at 00:00 UTC up to the following Monday at 00:00 UTC, with the end excluded. A join counts in the week it starts. Exclude stays with a missing departure, a departure before admission, or a departure at or after the cutoff. The admitted visit still counts as a join. When a week has joins and every join was anonymous, show returning members as unavailable.

## Use it on your own server

Load actual session starts from the report week. Supply admitted visits from the entire report week and the entire preceding week, so the report can recognize returning members. Pass sequences of the corresponding records with timezone-aware UTC datetimes. Use nonempty string identifiers. Give each start a stable ID and each admitted visit its own stable ID across both weeks. Repeated records for one ID must match exactly. A member ID is a stable string or absent. Invalid timestamps, identifiers, record types and conflicting repeats produce errors naming the field or collection. Capture admission and departure in the application’s existing room lifecycle. Keep optional member IDs inside the application and return only the aggregate report. If joiners stay anonymous, leave their return status unknown. The fixture keeps its inputs in memory. For a production dataset, use the same definitions with grouped queries over the two required weeks.

You can show all four results in a single admin view without adding browser tracking. If you use Betterloop for the start and join charts, publish each permitted milestone once from your server with fixed event names and no member or room data. Keep the stay and return calculations in the application report. [Betterloop named event counts](https://betterloopai.com/docs/analytics#custom-event-counts).
