# Verify analytics tags after publishing

Saving an analytics ID updates a setting. The public website changes when a build using that setting becomes live and its hosts serve the new files. Check each step so a publish or rollback gets the right status.

## Run the local checks

Run this command from the repository root.

```sh
node --test examples/published-analytics.test.mjs
```

The eight checks use fictional tags. They cover first publish, older builds without analytics metadata, a save during a build, a failed build, rollback, removing a pixel, ID normalization and the public readback check.

## Check the next publish

1. Capture the normalized tag IDs once. Use those values to render the HTML and record exactly what the build used. Compare saved IDs with the record selected by the live version pointer. Show a new publish is needed when those values differ.
2. Keep older builds without a record in an unknown state. If you start a build with IDs B and save C while it runs, the published record should still show B. Restore an older build after removing a tag and check that the saved removal needs publishing again.
3. After the hosts have switched, open the served staging page and check its tag IDs against the build record. Keep verification pending while the page serves the earlier tags. For GA4, use Tag Assistant to check what the page sends and DebugView to confirm collection. [Tag Assistant](https://support.google.com/analytics/answer/15756111) · [GA4 DebugView](https://support.google.com/analytics/answer/7201382).

If you’d like a staging review, [request one from AI Your Work](https://aiyourwork.chat/services#implementation-request) and describe the publish or rollback step you want to verify.

## Rehearse first-party lead measurement

Check the host and revision first. Lovable's native Analytics measures its published app and includes navigation within an app. Read **More → Analytics** and **Visitor analytics** in the exact published project. Check a controlled visit there before adding any pageview hook. Treat a separately deployed Vercel preview as its own test surface. [Lovable Analytics](https://docs.lovable.dev/features/analytics).

Run an isolated acceptance test with Node.js:

```sh
node --test examples/first-party-lead-preview.test.mjs
```

The fixture models a consented first-party collector with an in-memory receiver. A successful contact attempt emits one view, one form start and one accepted lead. It also checks client navigation, repeated renders, a fixed CTA label, denied consent, Global Privacy Control, private routes, and late or repeated responses. Measurement requires explicit consent. Global Privacy Control and malformed privacy signals keep it off. Every event contains only an allowlisted event name and a public path.

- For an isolated router adapter, sample the current public pathname once, subscribe to TanStack's `onResolved` event, and remove the subscription on cleanup. Reuse one path allowlist for the initial render and later routes. Use the provider's existing pageview collection when it already covers those routes. [TanStack Router events](https://tanstack.com/router/latest/docs/guide/router-events).
- Count the first interaction with the contact form as a start. Count a lead after the server confirms success. Pass a boolean and the current attempt to the preview observer. Keep form fields, full URLs, payment details and search strings out of its payload. Use the traffic provider's existing source and landing-page reports.
- In a maintainer-controlled preview, check a failed enquiry, a successful test enquiry and navigation to an excluded path. Verify the accepted lead and payload in your approved first-party sink. Use the published app's traffic report for pageviews and the enquiry records for accepted leads. Compare the weekly counts from the same host and window. Keep operator checks out of the outside-user count.
