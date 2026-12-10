import { readFile } from "node:fs/promises";
import { createServer } from "node:http";

const sdkPath = process.argv[2];
if (!sdkPath) {
  console.error("Usage: node betterloop-consent-preflight.mjs path/to/betterloop.esm.js");
  process.exit(1);
}
const sdk = await readFile(sdkPath);

function page(title, content) {
  return `<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${title}</title>
<style>
  html { color-scheme: light dark; }
  body { font: 1rem/1.5 system-ui, sans-serif; margin: 2rem auto; max-width: 38rem; padding: 0 1rem; }
  button { font: inherit; min-height: 44px; margin: 0.25rem 0.25rem 0.25rem 0; }
</style>
<main>
  <h1>${title}</h1>
  ${content}
</main>`;
}

const artwork = page("Betterloop consent preflight", `
  <p>This artwork preview uses the SDK with a collector on your computer. It does not send email.</p>
  <div role="group" aria-label="Analytics consent">
    <button id="allow">Accept analytics</button>
    <button id="decline">Decline</button>
    <button id="withdraw">Withdraw consent</button>
  </div>
  <p id="status" role="status">Analytics are off.</p>
  <button id="intent">Test artwork email intent</button>
  <p><a href="/registration">Open the registration control</a></p>
  <script type="module" src="/artwork.mjs"></script>`);

const artworkScript = `
const status = document.querySelector("#status");
const privacySignal = () => navigator.globalPrivacyControl === true || navigator.doNotTrack === "1";
let generation = 0;
let tracker;

function stop() {
  generation += 1;
  tracker?.shutdown({ discard: true });
  tracker = undefined;
  try { sessionStorage.removeItem("_fp_sid"); } catch {}
  status.textContent = "Analytics are off.";
}

document.querySelector("#allow").addEventListener("click", async () => {
  if (privacySignal()) {
    stop();
    status.textContent = "Your browser privacy setting keeps analytics off.";
    return;
  }
  if (tracker) return;
  const attempt = ++generation;
  status.textContent = "Loading the SDK.";
  try {
    const client = await import("/fixture-sdk.mjs");
    if (attempt !== generation) return;
    if (privacySignal()) {
      stop();
      status.textContent = "Your browser privacy setting keeps analytics off.";
      return;
    }
    client.init({
      key: "bl_local_preflight",
      endpoint: "/collect",
      respectDNT: true,
      includePaths: ["/artwork"],
      excludeSelectors: ["body"],
      captureText: false,
    });
    tracker = client;
    status.textContent = "Analytics are on. Use the test button and watch your terminal.";
  } catch {
    if (attempt === generation) status.textContent = "The SDK could not load. Check the ES module file passed to Node.";
  }
});
document.querySelector("#decline").addEventListener("click", stop);
document.querySelector("#withdraw").addEventListener("click", stop);
document.querySelector("#intent").addEventListener("click", (event) => {
  if (event.isTrusted) tracker?.track("artwork_email_intent");
});
`;

const registration = page("Registration control", `
  <p>This is a separate page with no analytics loader. Your terminal should show no events for this page.</p>
  <p><a href="/artwork">Back to the artwork preview</a></p>`);

const assets = new Map([
  ["/artwork", ["text/html; charset=utf-8", artwork]],
  ["/registration", ["text/html; charset=utf-8", registration]],
  ["/artwork.mjs", ["text/javascript; charset=utf-8", artworkScript]],
  ["/fixture-sdk.mjs", ["text/javascript; charset=utf-8", sdk]],
]);

function send(response, status, type, body) {
  response.writeHead(status, {
    "Content-Type": type,
    "Content-Security-Policy": "default-src 'none'; script-src 'self'; style-src 'unsafe-inline'; connect-src 'self'; base-uri 'none'; form-action 'none'",
    "Cache-Control": "no-store",
    "X-Content-Type-Options": "nosniff",
  });
  response.end(body);
}

async function collect(request, response) {
  try {
    let raw = "";
    for await (const chunk of request) {
      raw += chunk;
      if (raw.length > 64_000) {
        send(response, 413, "text/plain", "Local event batch is too large.");
        return;
      }
    }
    const { key, events } = JSON.parse(raw);
    if (key !== "bl_local_preflight" || !Array.isArray(events)) throw new Error("Unexpected fixture batch");
    for (const event of events) {
      if (event?.path !== "/artwork") {
        console.log("Unexpected collection outside the artwork page.");
        continue;
      }
      if (event.t === "pageview") console.log("pageview /artwork");
      if (event.t === "custom" && event.attrs?.name === "artwork_email_intent") {
        console.log("artwork_email_intent /artwork");
      }
    }
    send(response, 200, "application/json", '{"ok":true}');
  } catch {
    send(response, 400, "text/plain", "Invalid fixture event batch.");
  }
}

const server = createServer((request, response) => {
  if (request.headers.host !== `127.0.0.1:${server.address().port}`) {
    send(response, 421, "text/plain", "Use the address shown in the terminal.");
    return;
  }
  if (request.method === "POST" && request.url === "/collect") {
    void collect(request, response);
    return;
  }
  const asset = request.method === "GET" && assets.get(request.url);
  if (asset) send(response, 200, ...asset);
  else send(response, 404, "text/plain", "Fixture page not found.");
});
server.listen(0, "127.0.0.1", () => {
  console.log(`Open http://127.0.0.1:${server.address().port}/artwork`);
});
