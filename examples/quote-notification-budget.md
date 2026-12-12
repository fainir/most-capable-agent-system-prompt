# Check a quote confirmation with delayed email

Run the [local fixture](quote-notification-budget.test.mjs) with Node.js 22 or later.

~~~sh
node --test examples/quote-notification-budget.test.mjs
~~~

The fixture saves a fictional enquiry before confirming receipt. Its clock, store and single sender are local. The tests hold message preparation, spend 22 seconds preparing a message, enforce the individual send cap, reject a save and reject a notification status update.

For an HTTP Cloudflare Worker, `ctx.waitUntil()` gives all post-response work a shared window of up to 30 seconds. A per-recipient send timeout starts when sending begins. Put a separate shared budget around recipient lookup, message or attachment preparation and sending. The fixture uses 25 seconds for that work, includes a 10-second send cap and gives a send at most three seconds after a 22-second preparation. The remaining window gives the Worker time to persist the outcome. A saved pending or failed record lets a scheduled job recover an interrupted attempt. [Cloudflare Worker context](https://developers.cloudflare.com/workers/runtime-apis/context/#waituntil).

A send already handed to a provider can still complete after a local timeout. Keep the enquiry receipt independent of mail delivery. On your staging worker, verify that a slow preparation leaves a retryable record and that a late preparation result cannot start a new send. Use the same total deadline for every parallel recipient while preserving the app's recipient and retry rules.

If you want help reviewing a staging enquiry handoff, [request an implementation review from AI Your Work](https://aiyourwork.chat/services?utm_source=github&utm_medium=guide&utm_campaign=norduo-notification-budget#implementation-request). Use a fictional example and name the step that needs checking.
