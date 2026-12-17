# Measure a two-week quote pilot

Use the [quote pilot workbook](quote-pilot.xlsx) when an operator prices jobs by hand. Start with the operator’s existing requests, then record the new referral requests in a second 14-day window. Give each operator a private copy. [WASTR pilot brief](https://github.com/wastr-as/wastr-learning-loop/issues/139).

## Rehearse the handoff with fictional details

[Download the browser rehearsal](https://github.com/fainir/most-capable-agent-system-prompt/releases/download/quote-handoff-2026-12-17/quote-handoff.html) and open it locally. Select **Clearing** or **Moving**, choose **Fill with example details**, and preview the operator handoff. On Moving, clear the drop-off address to see the required field block an incomplete request. Switch back to Clearing to see the extra stop disappear.

The [rehearsal](quote-handoff.html) exports a sample record with status `quote_requested` and route planning on hold. You can select several sample photos to check the count. The HTML runs offline. Before piloting with real customers, test that your staging app stores the request, delivers attachments to the right operator, and keeps pending quotes out of the route queue.

## Log one request

1. In **Summary**, set the first day of each window. Enter the dates in the operator’s local time.
2. In **Requests**, give each request a unique reference and record its cohort, source code and arrival time. For example, enter `B-001`, **Baseline**, `PHONE` and the local date and time. A pilot enquiry from a van’s QR code can use the source `QR-VAN`.
3. Update the same row after the first contact or a quote. Record a win or loss when confirmed. Enter the won amount when the operator supplies it. Use one agreed pricing basis for NOK amounts. Choose a loss reason and a handling-time band when known.
4. Check the summary after the same follow-up interval for each window. Review the number received, status coverage, median time to first contact and won jobs. Compare the count of wins with a recorded value against total wins before comparing amounts. Review the handling-time bands alongside the number of requests with time recorded.

Use the workbook for short codes, dates and totals. Keep contact details, job addresses, photos and emails in the existing intake system. Share aggregate results from the summary.

## Choose the first workflow to automate

If responding to requests takes the most effort, start with intake and one operator notification. If outcomes take longer to collect, start with a single operator status update. Bring one example and the summary to the [AI Your Work implementation review](https://aiyourwork.chat/services?utm_source=github&utm_medium=example&utm_campaign=quote-intake-pilot&utm_content=wastr-baseline#implementation-request). The form lets you choose Lead capture & follow-up and asks for contact permission.
