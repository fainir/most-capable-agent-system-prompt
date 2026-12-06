# Check a portfolio’s analytics before launch

Decide what you need to measure. For a portfolio that only needs confirmed enquiries, the booking inbox can be the source of truth. If you also want to count how often visitors open the booking link, test one consented event on a staging copy.

| Approach | What to verify in a fresh browser |
|---|---|
| Remove analytics | The site sends zero analytics requests when it loads, after the idle timer and when you open the contact link. |
| Keep Google Analytics with Basic Consent Mode | Google’s tags load after permission. Check the denied path in the Network and Storage panels, then grant permission and confirm the expected tag behavior. [Google’s consent modes](https://support.google.com/analytics/answer/14009635?hl=en) |
| Use a cookieless pilot | Check both browser storage and requests. Google’s Advanced Consent Mode can send pings with consent denied. The example below waits for permission and uses zero cookies or browser storage. [Google’s consent reference](https://support.google.com/analytics/answer/13802165?hl=en) |

For a site in the EU, review the applicable audience-measurement rules for the actual configuration. France’s CNIL describes conditions for its consent exemption. [CNIL guidance](https://www.cnil.fr/fr/cookies-solutions-pour-les-outils-de-mesure-daudience) · [EDPB guidance on device access](https://www.edpb.europa.eu/documents/guideline/guidelines-22023-on-technical-scope-of-art-53-of-eprivacy-directive_en).

## Count one kind of booking intent

Use a separate staging project and test data. Disable any existing analytics loader in that staging copy. Serve the preview over HTTPS or localhost. Save the following as `booking-intent.mjs` and call `measureBookingLink` once for the existing booking link. Pass that project’s public write key, the exact eligible paths and a synchronous `hasConsent` function that reads your current analytics choice. Start it at false and update it when the visitor changes their choice. Add only the exact staging origin to the project’s origin allowlist.

```js
export function measureBookingLink(link, {
  writeKey,
  allowedPaths,
  hasConsent,
  endpoint = "https://betterloopai.com/api/ingest",
}) {
  link.addEventListener("click", (event) => {
    const path = location.pathname;
    if (
      !event.isTrusted ||
      !writeKey ||
      !allowedPaths.includes(path) ||
      navigator.globalPrivacyControl === true ||
      navigator.doNotTrack === "1" ||
      hasConsent() !== true
    ) {
      return;
    }

    void fetch(endpoint, {
      method: "POST",
      credentials: "omit",
      referrerPolicy: "no-referrer",
      keepalive: true,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        key: writeKey,
        sid: crypto.randomUUID(),
        url: location.origin + path,
        events: [{ t: "custom", ts: Date.now(), path, attrs: { name: "booking_intent" } }],
      }),
    }).catch(() => {});
  });
}
```

The event records a booking-link activation. Use the booking system for confirmations. The request includes a fresh random ID, the page origin and path, a timestamp, and the fixed event name. Keep paths free of personal details. Query strings, fragments, the link destination and form fields stay out of the request.

## Run it on a fresh page

For a standalone preview, save this as `index.html` beside the module. Set `data-write-key` on the link to your staging project’s public write key. Use the application’s consent state when you move the counter into an existing site.

```html
<button type="button" id="allow">Allow analytics</button>
<button type="button" id="decline">Decline analytics</button>
<a id="booking" href="#contact" data-write-key>Open booking details</a>
<section id="contact"><h2>Booking details</h2></section>
<script type="module">
  import { measureBookingLink } from "./booking-intent.mjs";
  let allowed = false;
  document.querySelector("#allow").addEventListener("click", () => { allowed = true; });
  document.querySelector("#decline").addEventListener("click", () => { allowed = false; });
  const link = document.querySelector("#booking");
  measureBookingLink(link, {
    writeKey: link.dataset.writeKey,
    allowedPaths: ["/", "/index.html"],
    hasConsent: () => allowed,
  });
</script>
```

1. Load the page fresh, wait for its normal idle work, and open the booking link before making an analytics choice. Repeat after declining. The link should work and produce zero collector requests.
2. Allow analytics and activate the link once. Check for one successful `POST /api/ingest`. In Betterloop’s **Custom events by name** view, check for one `booking_intent`. The browser should create zero analytics cookies and storage entries.
3. Withdraw permission and activate the link again. Check for zero additional collector requests.
4. Try each browser signal separately in a fresh browser. With Global Privacy Control or Do Not Track enabled, choose **Allow analytics**, activate the link and check for zero collector requests. Then clear both signals, allow analytics and block the collector in DevTools. Check that the link still opens.

I build Betterloop. You can try the check in a separate Free project. [Open Free monitoring setup](https://betterloopai.com/signup?from=docs-monitoring&utm_source=github&utm_medium=example&utm_campaign=portfolio_booking_consent) · [Event reporting](https://betterloopai.com/docs/analytics).
