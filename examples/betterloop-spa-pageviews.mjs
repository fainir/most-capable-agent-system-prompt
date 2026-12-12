import { createServer } from "node:http";

const trackedPaths = ["/", "/projects", "/blog"];
const pages = [...trackedPaths, "/outside"];
const previewKey = "bl_local_preview";

const html = `<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>SPA pageview rehearsal</title>
<style>
  body { font: 1rem/1.5 system-ui, sans-serif; max-width: 38rem; margin: 3rem auto; padding: 0 1rem; }
  nav { display: flex; flex-wrap: wrap; gap: .25rem 1rem; }
  a, button { display: inline-flex; align-items: center; min-height: 2.75rem; }
  button { font: inherit; padding: 0 .7rem; }
  code { overflow-wrap: anywhere; }
</style>
<main>
  <nav aria-label="Test routes">
    <a href="/">Home</a>
    <a href="/projects">Projects</a>
    <a href="/blog">Blog</a>
    <a href="/projects?sample=local#preview">Change Projects query</a>
    <a href="/outside">Outside the allowlist</a>
  </nav>
  <h1 id="route">Home</h1>
  <p>Compare the local server log with the pageviews below. No data leaves this computer.</p>
  <button id="consent" type="button" aria-pressed="false">Allow local analytics</button>
  <p id="receipt" role="status"></p>
  <h2>Accepted pageviews</h2>
  <ol aria-label="Accepted pageviews" id="receipts"></ol>
</main>
<script>
  const names = { "/": "Home", "/projects": "Projects", "/blog": "Blog", "/outside": "Outside the allowlist" };
  const allowedPaths = new Set(${JSON.stringify(trackedPaths)});
  const session = crypto.randomUUID();
  let optedIn = false;
  let previous = null;

  async function recordPageview(pathname) {
    if (!optedIn || navigator.globalPrivacyControl === true || navigator.doNotTrack === "1") {
      previous = null;
      return;
    }
    if (previous === pathname) return;
    previous = pathname;
    if (!allowedPaths.has(pathname)) return;

    try {
      const response = await fetch("/events", {
        method: "POST",
        credentials: "omit",
        referrerPolicy: "no-referrer",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          key: ${JSON.stringify(previewKey)}, sid: session,
          events: [{ t: "pageview", ts: Date.now(), path: pathname }]
        })
      });
      if (!response.ok) throw new Error("Local receiver rejected the event");
      const item = document.createElement("li");
      item.textContent = pathname;
      document.getElementById("receipts").append(item);
    } catch {
      document.getElementById("receipt").textContent = "The local receiver did not accept the pageview.";
    }
  }

  function render() {
    document.getElementById("route").textContent = names[location.pathname];
    void recordPageview(location.pathname);
  }

  document.querySelector("nav").addEventListener("click", (event) => {
    const link = event.target.closest("a");
    if (!link || event.button !== 0 || event.metaKey || event.ctrlKey || event.altKey || event.shiftKey) return;
    event.preventDefault();
    history.pushState(null, "", link.href);
    render();
  });
  document.getElementById("consent").addEventListener("click", (event) => {
    optedIn = !optedIn;
    const button = event.currentTarget;
    button.setAttribute("aria-pressed", String(optedIn));
    button.textContent = optedIn ? "Withdraw local analytics" : "Allow local analytics";
    render();
  });
  addEventListener("popstate", render);
  render();
</script>
</html>`;

const server = createServer(async (request, response) => {
  const authority = "127.0.0.1:" + server.address().port;
  const origin = "http://" + authority;
  if (request.headers.host !== authority) {
    response.writeHead(403).end();
    return;
  }
  const pathname = request.url?.split("?", 1)[0];
  if (request.method === "GET" && pages.includes(pathname)) {
    console.log("Document " + pathname);
    response.writeHead(200, {
      "Content-Type": "text/html; charset=utf-8",
      "Cache-Control": "no-store",
      "Content-Security-Policy": "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; connect-src 'self'; frame-ancestors 'none'; base-uri 'none'",
    }).end(html);
    return;
  }
  if (request.method !== "POST" || pathname !== "/events") {
    response.writeHead(404).end();
    return;
  }
  if (request.headers.origin !== origin) {
    response.writeHead(403).end();
    return;
  }

  try {
    let body = "";
    for await (const chunk of request) {
      body += chunk;
      if (body.length > 2048) {
        response.writeHead(413).end();
        return;
      }
    }
    const payload = JSON.parse(body);
    const event = payload.events?.[0];
    if (payload.key !== previewKey || payload.events?.length !== 1
        || event?.t !== "pageview" || !trackedPaths.includes(event.path)) {
      response.writeHead(400).end();
      return;
    }
    console.log("Pageview " + event.path);
    response.writeHead(200, { "Content-Type": "application/json" }).end('{"ok":true}');
  } catch {
    response.writeHead(400).end();
  }
});

server.listen(0, "127.0.0.1", () => {
  console.log("Open http://127.0.0.1:" + server.address().port + "/");
});
