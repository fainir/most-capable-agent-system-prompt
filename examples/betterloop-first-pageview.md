# Verify one Betterloop pageview on localhost

Download a test page from Setup in a new Free Betterloop project. You need Python 3.

<details>
<summary>Watch the 15-second walkthrough for the copy option</summary>

![Betterloop setup walkthrough. Copy the local test page, start the local server, open the page and check that Setup reports Connected.](assets/betterloop-first-pageview.gif)

</details>

1. [Set up monitoring](https://betterloopai.com/signup/from-install-guide) or sign in to your own starter project. Open **Setup**.
2. Under **Drop in the snippet**, expand **Try the snippet on localhost**. Choose **Download local test page** and put `betterloop-setup-test.html` in an empty folder. To copy it instead, expand **View or copy the HTML**, choose **Copy local test page**, and save the full contents with the same filename.
3. Open a terminal in that folder. Use **Copy local server command** or run the command below.

   ```sh
   python3 -m http.server 8765 --bind 127.0.0.1
   ```
4. If Setup asks you to add an allowed origin, open **Settings** and append `http://127.0.0.1:8765` to the existing comma-separated list under **Allowed origins**. Save and allow up to 15 seconds for the change.
5. Choose **Open the local test page** in Setup or open `http://127.0.0.1:8765/betterloop-setup-test.html` in your browser. Use that address to send the test pageview. Return to Setup after a few seconds and look for **Connected. Events received.** The test page uses your project’s event allowance.

If you added an allowed origin for this test, remove just that entry when you finish. Stop the local server with Ctrl+C.

To start monitoring your site, [install the snippet there](https://betterloopai.com/docs/install) and [verify an accepted pageview](https://betterloopai.com/docs/install#verify). Use the same verification steps if Setup is still waiting or your project already has the snippet installed.

<details>
<summary>Build the HTML page manually</summary>

Use this option if your project allows `http://127.0.0.1:8765` and you prefer to paste your own snippet. From **Drop in the snippet**, copy the script and paste it where marked. Save this file as `betterloop-pageview-test.html`.

```html
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <title>Betterloop pageview test</title>
    <!-- Paste the script from your Betterloop Setup tab here. -->
  </head>
  <body>
    <h1>Betterloop pageview test</h1>
  </body>
</html>
```

Run the same Python command above and open `http://127.0.0.1:8765/betterloop-pageview-test.html`. The first pageview should show in Setup. To inspect it, open the browser’s Network panel on the test page before reloading. Look for a `POST /api/ingest` response of HTTP 200 with `{"ok":true}`.

</details>

## Check consent and registration exclusion locally

Use the SDK from its published archive with a collector that runs on your computer. You need Node.js and the download tools below. This exercise needs no Betterloop account or real write key.

1. Save the [raw preflight script](https://raw.githubusercontent.com/fainir/most-capable-agent-system-prompt/main/examples/betterloop-consent-preflight.mjs) as `betterloop-consent-preflight.mjs`. Run these commands in that folder.

   ```sh
   curl --fail --location https://betterloopai.com/sdk/betterloop-sdk-0.1.1.tgz --output betterloop-sdk-0.1.1.tgz
   tar -xzf betterloop-sdk-0.1.1.tgz package/dist/betterloop.esm.js
   node betterloop-consent-preflight.mjs package/dist/betterloop.esm.js
   ```

2. Open the artwork URL shown in the terminal. With the browser’s Network panel open, test the intent before accepting and after declining. The preview should request neither the SDK nor the collector.
3. Accept analytics, then test the artwork email intent once. Wait a few seconds for the SDK batch. The terminal should show a pageview and one `artwork_email_intent /artwork`. The event means an attempt to start an email.
4. Withdraw consent and try again. There should be no new intent. Open the separate registration control. It should request neither the SDK nor the collector.

Stop the local server with Ctrl+C. For a separate development trial that records a real event in your own project, use [the development setup](https://betterloopai.com/docs/install#development-evaluation) and an exact origin and path. Keep registration on a page without the loader.

## Compare SPA pageviews with server requests

A client-side route can render without loading another HTML document. Rehearse the difference with a local server and a browser. The script uses Node.js and a local receiver.

1. Save the [rehearsal script](https://raw.githubusercontent.com/fainir/most-capable-agent-system-prompt/main/examples/betterloop-spa-pageviews.mjs) as `betterloop-spa-pageviews.mjs` and run `node betterloop-spa-pageviews.mjs`. Open the loopback URL printed in the terminal.
2. On Home, choose **Allow local analytics**. Open **Projects**, open **Blog**, then use the browser’s Back button. Wait for each receipt before continuing. The terminal logs one document request. The page lists `/`, `/projects`, `/blog`, then `/projects` again.
3. On Projects, choose **Change Projects query**. The pageview list stays at four. Choose **Outside the allowlist** to confirm that its path is also excluded. Choose **Withdraw local analytics** and navigate again. Reloading clears the preview’s state and starts with analytics off.

The rehearsal uses a synthetic key, an allowlist and a session ID held in memory for one document. Its requests go to loopback. It checks Global Privacy Control and Do Not Track before recording a view.

In an actual router, call the reporter after the intended page renders. Handle Back and Forward through `popstate`. If access logs miss useful navigation, try the [hosted route example](https://github.com/Joehl1103/personal-website/issues/63#issuecomment-7631072424) on one authorized staging origin. Open a [Free project](https://betterloopai.com/signup?from=docs-monitoring&utm_source=github&utm_medium=example&utm_campaign=spa_navigation_pageviews), set the exact allowed origin, and confirm the accepted paths in that project's Analytics.

## Verify SvelteKit pageviews after consent

1. Open a [Free SvelteKit project](https://betterloopai.com/signup/from-sveltekit-guide). Copy its public write key from **Setup** and use it with the [SvelteKit consent example](https://betterloopai.com/docs/install#sveltekit). Use a staging site you control and include its exact origin if your project has an origin allowlist.
2. Start on one monitored path with analytics off and check that the Network panel has zero ingest requests. Allow analytics and wait for an accepted pageview for that path. Navigate to a second monitored path and wait for its pageview, then go Back and confirm one more for the first path. Change only a query value using client-side navigation and check that it adds no pageview.
3. Withdraw consent, navigate again and verify that no new ingest request is sent. Repeat this check after the next deploy. Use the same project to compare the pageview results.

## Count pageviews from a Vite bundle

Use the app's own bundle to count one view of its configured base path per opted-in load. The example uses the browser's `fetch` and a Free Betterloop project.

1. Open a [Free monitoring project](https://betterloopai.com/signup?from=docs-monitoring&utm_source=github&utm_medium=example&utm_campaign=vite_pageview_only). Copy the public project write key from **Setup**. If you use **Allowed origins**, include your exact deployed origin.
2. In the environment that runs `npm run build`, set `VITE_BETTERLOOP_WRITE_KEY` to that public write key and `VITE_ANALYTICS_ORIGIN` to the deployed HTTPS origin, such as `https://example.com` with the scheme and without a path or trailing slash. Set Vite's `base` to the deployed pathname, such as `/` or `/my-app/`.
3. Put this in `src/analytics.ts` and import it in the app entry module. Keep analytics off by default and remember either choice in your app. Call the function with the current choice after startup or when the visitor grants permission. In React, the entry module or the choice handler keeps this outside the render tree.

```ts
let countedPageview = false

export function countPageview(analyticsAllowed: boolean): void {
  const key = import.meta.env.VITE_BETTERLOOP_WRITE_KEY
  const signals = navigator as Navigator & { globalPrivacyControl?: boolean }

  if (
    countedPageview ||
    !analyticsAllowed ||
    !import.meta.env.PROD ||
    !key ||
    location.origin !== import.meta.env.VITE_ANALYTICS_ORIGIN ||
    location.pathname !== import.meta.env.BASE_URL ||
    signals.doNotTrack === '1' ||
    signals.globalPrivacyControl === true
  ) {
    return
  }

  countedPageview = true
  void fetch('https://betterloopai.com/api/ingest', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    credentials: 'omit',
    referrerPolicy: 'no-referrer',
    body: JSON.stringify({
      key,
      sid: crypto.randomUUID(),
      url: location.origin,
      events: [{ t: 'pageview', ts: Date.now(), path: import.meta.env.BASE_URL }],
    }),
  }).catch((): undefined => undefined)
}
```

On the deployed page, confirm one `POST /api/ingest` response of `200` with `{"ok":true}` after allowing analytics. Check **Setup** for **Connected. Events received.** If it's already connected, check the pageview total for the base path. Confirm zero requests before permission, after declining, in development and in local preview. When the page has a Content Security Policy, allow `https://betterloopai.com` in `connect-src`. [Ingest contract](https://betterloopai.com/docs/api#ingest).

Use pageview totals for this example. Each load sends a fresh ID and the code keeps that ID in memory for the request. The request omits cookies and referrers. Your privacy note should name Betterloop and describe the received origin, path, timestamp, ID and browser User-Agent. Betterloop uses the request IP for rate limiting. [Betterloop data handling](https://betterloopai.com/docs/privacy).

## Send a first pageview from Astro

Use this temporary page in a static Astro site to send one test visit from a specific deployment. The page waits for a click before sending the visit.

1. Open **Setup** in a [Free Betterloop project](https://betterloopai.com/signup?from=astro-monitoring&utm_source=github&utm_medium=example&utm_campaign=astro_first_pageview) and copy its public project write key. If the project uses **Settings → Allowed origins**, add your exact HTTPS origin.
2. Set `PUBLIC_BETTERLOOP_CHECK=true`, `PUBLIC_BETTERLOOP_ORIGIN` to that origin without a trailing slash, and `PUBLIC_BETTERLOOP_WRITE_KEY` to your public `bl_` or `fp_` write key in the test deployment’s build environment. Leave `PUBLIC_BETTERLOOP_CHECK` unset in other builds.
3. Save this as `src/pages/betterloop-check.astro`. Build and deploy to the configured origin.

```astro
---
const origin = import.meta.env.PUBLIC_BETTERLOOP_ORIGIN;
const key = import.meta.env.PUBLIC_BETTERLOOP_WRITE_KEY;
const enabled = import.meta.env.PROD &&
  import.meta.env.PUBLIC_BETTERLOOP_CHECK === 'true' &&
  Boolean(origin && (key?.startsWith('bl_') || key?.startsWith('fp_')));
---
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="robots" content="noindex" />
    <title>Betterloop pageview check</title>
  </head>
  <body>
    <h1>Betterloop pageview check</h1>
    {enabled ? (
      <>
        <button id="send-pageview" type="button" data-origin={origin} data-key={key} disabled>
          Send test pageview
        </button>
        <p id="pageview-status" role="status"></p>
      </>
    ) : <p>The pageview check is disabled in this build.</p>}
    <script>
      const button = document.querySelector('#send-pageview');
      const status = document.querySelector('#pageview-status');
      const privacy = navigator as Navigator & { globalPrivacyControl?: boolean };

      if (button instanceof HTMLButtonElement && status) {
        if (location.origin !== button.dataset.origin) {
          status.textContent = 'Open the check on the configured origin.';
        } else if (privacy.doNotTrack === '1' || privacy.globalPrivacyControl === true) {
          status.textContent = 'Your browser privacy preference keeps this check off.';
        } else {
          button.disabled = false;
          button.addEventListener('click', async () => {
            button.disabled = true;
            status.textContent = 'Sending test pageview…';
            try {
              const response = await fetch('https://betterloopai.com/api/ingest', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                credentials: 'omit',
                referrerPolicy: 'no-referrer',
                body: JSON.stringify({
                  key: button.dataset.key,
                  sid: crypto.randomUUID(),
                  url: location.origin,
                  events: [{ t: 'pageview', ts: Date.now(), path: location.pathname }],
                }),
              });
              status.textContent = response.status === 200 && (await response.json()).ok === true
                ? 'Betterloop accepted the test pageview.'
                : `Check the ingest response in Network (HTTP ${response.status}).`;
            } catch {
              status.textContent = 'Could not confirm the test pageview. Check the Network panel.';
            }
          }, { once: true });
        }
      }
    </script>
  </body>
</html>
```

Open `/betterloop-check/` under your Astro base path. With `build.format: 'file'` or `'preserve'`, use `/betterloop-check.html`. In your browser’s Network panel, check for zero requests to Betterloop before you click and one `POST /api/ingest` returning `200` and `{"ok":true}` afterward. In a fresh project, confirm **Connected. Events received.** in Setup. In a connected project, look for the check page’s path in Analytics. [Astro build format](https://docs.astro.build/en/reference/configuration-reference/#buildformat).

If the page says the check is disabled, verify all three variables in the deployed production build. For HTTP 403, check that the exact origin is saved under **Allowed origins**. Allow up to 15 seconds for changes, then reload and try again. [Betterloop ingest contract](https://betterloopai.com/docs/api#ingest).

The example sends the public write key, origin, pathname, time and a fresh ID. It omits cookies and referrers. Betterloop receives the browser User-Agent and uses the request IP for rate limiting. If your site uses a Content Security Policy, allow `https://betterloopai.com` in `connect-src` and follow your site’s script policy. Remove the check route and its environment variables when you finish. For regular monitoring, [check the install on your actual Astro pages](#check-analytics-privacy-on-an-astro-site). [Betterloop data handling](https://betterloopai.com/docs/privacy) · [Astro script handling](https://docs.astro.build/en/guides/client-side-scripts/).

### Check analytics privacy on an Astro site

Use your shared layout to verify the real landing and docs pages in a production build. The Betterloop SDK is bundled with your site's JavaScript. With the integration below, the pages send zero requests to Betterloop when analytics is declined or Global Privacy Control (GPC) is on at page load. While running, the SDK can send pageview, interaction, error and performance events.

1. Create a [Free monitoring project](https://betterloopai.com/signup?from=astro-monitoring&utm_source=github&utm_medium=example&utm_campaign=astro_analytics_privacy) for your test deployment. Set `PUBLIC_BETTERLOOP_WRITE_KEY` to the project's public write key and `PUBLIC_BETTERLOOP_ORIGIN` to the exact deployed origin, with no path or trailing slash. Add that origin under **Allowed origins** if you restrict them.
2. Install the SDK from the [versioned Betterloop archive](https://betterloopai.com/docs/install#npm).

   ```sh
   npm install https://betterloopai.com/sdk/betterloop-sdk-0.1.1.tgz
   ```
3. Put this in `src/betterloop.ts`. Import it from a processed client-side `<script>` in the layout. Call it with your site's saved analytics choice at startup and again when the visitor changes that choice. Pass `false` until you have an explicit allow. Remove any existing Betterloop script tag from the layout so this choice controls collection.

   ```ts
   import { init, shutdown } from '@betterloop/sdk';

   export function setBetterloopAnalytics(analyticsAllowed: boolean): void {
     const key = import.meta.env.PUBLIC_BETTERLOOP_WRITE_KEY;

     if (!analyticsAllowed || !import.meta.env.PROD ||
         !key || location.origin !== import.meta.env.PUBLIC_BETTERLOOP_ORIGIN) {
       shutdown({ discard: true });
       return;
     }

     init({
       key,
       endpoint: 'https://betterloopai.com/api/ingest',
       respectDNT: true,
     });
   }
   ```

Serve both pages with `Referrer-Policy: strict-origin-when-cross-origin` to limit the HTTP `Referer` on the cross-origin ingest request to your site's origin. If you use a Content Security Policy, include `https://betterloopai.com` in `connect-src`.

Open the Network panel before loading the landing page and `/docs/?q=privacy-check#test`. Filter by `betterloopai.com`. Keep each tab visible for at least five seconds so the SDK can send a batch. [Chrome Network panel](https://developer.chrome.com/docs/devtools/network/reference/#payload).

- With analytics declined, expect zero requests to Betterloop on both pages. Repeat with analytics allowed and GPC enabled, reloading each page after turning GPC on. [Firefox GPC setting](https://support.mozilla.org/en-US/kb/global-privacy-control).
- In a test profile with GPC and Do Not Track off, allow analytics. On both pages, expect a successful `POST /api/ingest`. In **Payload**, find `pageview` events with `events[].path` of `/` on the landing page and `/docs/` on the docs page. The `url` field is your site's origin. Confirm the synthetic query and fragment are absent from the payload, and check that the HTTP `Referer` header is absent or contains just the site's origin.
- With analytics allowed, repeat on a different preview origin. Also repeat with Do Not Track enabled if your test browser offers it. Expect zero requests in each case.
- To test a queued event, open a new tab with Network recording and a saved allow choice. Load the page and immediately withdraw permission, before the first five-second batch. Check for zero requests in that tab and after reloading. For a fresh project, **Setup** should show **Connected. Events received.** after the successful requests. [Betterloop data handling](https://betterloopai.com/docs/privacy).

## Measure App Store clicks from your guides

Start with your homepage and one guide. In App Store Connect, open **Analytics → Acquisition → Campaigns** and generate a different link for each page. Use the complete links as the `href` values on your existing download buttons. If Campaigns is unavailable while Apple collects app activity, start with the website click counts below.

Apple’s first-time download count uses a 24-hour window after a campaign link visit. A new campaign takes at least 24 hours to appear, and small results may be withheld. Treat a hidden count as unknown and compare dates once both sources have reported. [Apple campaign links](https://developer.apple.com/help/app-store-connect-analytics/acquisition/campaign-links).

To also count clicks in Betterloop, give the homepage link the ID `home-app-store` and the guide link `guide-app-store`. Keep both as ordinary links. On each page, run this script after the link is in the DOM. Load the SDK after opt-in and set `data-analytics-consent="granted"` on the root HTML element while the choice is active. On withdrawal, remove that attribute and call `Betterloop.shutdown({ discard: true })` to stop collection and discard queued events. [SDK installation](https://betterloopai.com/docs/install#custom-events).

```js
const storeLinks = [
  ["home-app-store", "app_store_click_home"],
  ["guide-app-store", "app_store_click_guide"],
];

for (const [id, eventName] of storeLinks) {
  document.getElementById(id)?.addEventListener("click", () => {
    if (
      document.documentElement.dataset.analyticsConsent !== "granted" ||
      navigator.globalPrivacyControl === true ||
      navigator.doNotTrack === "1"
    ) {
      return;
    }
    window.Betterloop?.track?.(eventName);
  });
}
```

In a staging project, opt in and activate each link once. Check that each destination opens. In your project’s **Analytics**, **Custom events by name** should show one event under each name. Repeat after declining or withdrawing analytics and check that both links still work without sending new named events. The script sends fixed names without campaign tokens or other custom attributes. Use Apple’s download counts alongside Betterloop’s click totals, since the two reports measure different actions. [Betterloop custom event setup](https://betterloopai.com/docs/analytics?utm_source=github&utm_medium=readme&utm_campaign=app_store_guide_clicks#custom-event-counts).

## Read the pageview count in Claude Code

After Betterloop receives the event, [connect Claude Code to Betterloop](https://betterloopai.com/docs/mcp/from-coding-agent-claude). The Betterloop API key can read every project in your account. Set it in your terminal environment and use the guide’s command, which saves a reference to the variable.

Replace `Launch site` with the name of the project you just tested and give Claude Code this prompt.

> Use Betterloop to find my project named “Launch site”. Run `get_metrics` with `days: 1` and show the pageview total and top pages.

Existing site traffic and repeated loads can raise the count. To compare with the Analytics Pageviews card, repeat the query with `days: 7` for the same project.

If you made the key for this exercise, revoke it from **API Keys** when you finish.
