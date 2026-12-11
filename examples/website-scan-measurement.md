# Test the measurement around a website scan

Measure the landing view, the accepted submit, and its first terminal outcome. Count a scan that returns a valid result as completed even when that result found no match. Treat transport failure, an error response or an unexpected body as failure. A category such as `unavailable` is enough.

[Download the module](website-scan-measurement.mjs), [local browser preview](website-scan-preview.html) and [Node checks](website-scan-measurement.test.mjs) into the same folder. Run `node --test website-scan-measurement.test.mjs` for the automated checks. To try the form, run `python3 -m http.server --bind 127.0.0.1 8000` there and open `http://127.0.0.1:8000/website-scan-preview.html`. The form completes a local simulation and prints its events without contacting a scan service or analytics collector.

## Attach the counters to a staging copy

1. Instantiate `createScanMetrics(send)` once for the landing view. Pass an adapter that accepts the fixed event names and reasons. Feed the page’s analytics choice into `setAllowed(true)` or `setAllowed(false)`. The first allowed view emits one landing event. The example honors Do Not Track and Global Privacy Control.
2. After your existing validation accepts a submit and before it starts the scan, call `const finish = metrics.start()` once for that submission. Keep the returned function with that request. Pass no inputs to `start()`.
3. After the existing success rendering, call `finish("completed")`. In the normal failure path, use `finish("unavailable")`, `finish("timeout")` or `finish("unexpected")`. Subsequent terminal calls for the same submission are ignored. Keep the callback until the request settles.

The adapter receives only the fixed event name and any approved failure reason. The scan keeps its own input and error handling. A withdrawal stops subsequent events, including the completion of a scan that started under the former choice.

## Run the same staging checks for each collector

Use distinct synthetic values in the browser query, the scan form and the simulated error message. In a staging copy, intercept the scan request and return mock results before submitting any test values. Inspect analytics requests and their headers in the browser Network panel. Confirm only the intended fields arrive in the staging collector.

| Staging action | Expected new measurement |
|---|---|
| Load the page, decline, and complete a scan | Zero |
| Allow analytics | One landing view |
| Submit a valid scan and render its result | One start and one completion |
| Simulate a failed scan | One start and one failure with an approved reason |
| Invoke the terminal callback again | Zero |
| Withdraw while a scan is pending, then show its result | Zero events after withdrawal |
| Block the collector and retry the scan | The scan still produces its regular result |

Compare the providers on the same event counts. Record script bytes, requests, cost, maintenance time, data control and terms. Choose a short retention period for the test and confirm what each provider keeps outside the event body. Starts per view and completions per start are event rates. A visitor can run more than one scan.

For Umami, disable automatic pageviews and check the other automatic trackers in your configuration. For a manual event use an explicit object with the staging `website` ID, `url: "/"`, the fixed `name` and optional `data` containing only the approved reason. Check the exact request so default referrers and page details stay out. Include self-hosting and maintenance in the cost comparison. [Umami’s tracker controls](https://docs.umami.is/docs/tracker-functions).

For CloudWatch, keep dimensions bounded to the event and coarse outcome. Include custom metrics, log ingestion and storage in the cost comparison. Set short retention on any raw pilot logs and account for CloudWatch’s separate retention for metric aggregates. [CloudWatch’s metric and log costs](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/CloudWatch_Embedded_Metric_Format.html) · [Metric retention](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/cloudwatch_concepts.html#Metric).

## Optional hosted comparison with Betterloop

I build Betterloop. To include it in the comparison, create a separate Free staging project, allow its exact browser origin and pass `betterloopScanSink(projectWriteKey)` to `createScanMetrics`. The module sends an in-memory random session identifier, event timestamp, fixed `/` path and the approved event attributes. Use the project’s public `bl_` write key. The module keeps its state in memory. The endpoint also receives ordinary network metadata and records the user agent. Betterloop keeps raw events until project deletion. Delete the separate staging project at the agreed end of the pilot. [Free staging setup](https://betterloopai.com/signup?from=docs-monitoring&utm_source=github&utm_medium=issue&utm_campaign=awsornot_scan_pilot) · [Ingest contract](https://betterloopai.com/docs/api#ingest) · [Data fields and deletion](https://betterloopai.com/docs/privacy).
