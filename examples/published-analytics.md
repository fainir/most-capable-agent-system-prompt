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
