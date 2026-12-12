# Preview an event landing page in two languages

The preview gives event teams separate English and Norwegian Bokmål pages, a demo contact link and a place for the API documentation. The sample product copy describes the requested scope. Review it with the team before publishing. [Landing page request](https://github.com/magnusindregard/event-manager/issues/140).

## Try both pages

Run this from the repository root.

```sh
python3 -m http.server 8000 --bind 127.0.0.1
```

1. Open `http://127.0.0.1:8000/examples/bilingual-event-page/en.html`, then choose **Norsk bokmål**. The URL, page title and primary action should change.
2. Choose **Be om en demo** and check that it reaches the Norwegian contact section. The sample email on each page uses the same example address with a language-specific subject.
3. Switch back to **English**. Open both integration links. They lead to the existing integration guide and public API source file.

The pages work without JavaScript and request only their local stylesheet. The sample email opens the visitor's email app.

## Before publishing

- Use the final brand and domain. Replace the example address with the staffed demo mailbox and confirm a test message reaches it from both versions.
- Keep two public URLs and update each page's canonical link to its own URL. Add both absolute language alternatives to each page's head. The preview includes a noindex directive. Remove it from the production copies once the approved URLs are ready. [Google's localized-page guidance](https://developers.google.com/search/docs/specialty/international/localized-versions).
- Replace the source file link with the rendered API reference once it has a public address. The published docs decision is tracked separately. [API documentation request](https://github.com/magnusindregard/event-manager/issues/139).
- If contact moves to a form, show receipt only after the server accepts the request. Decide whether to add analytics and which events to measure before adding a tracker. [Test a contact form receipt and retry](../enquiry-retry.md).
