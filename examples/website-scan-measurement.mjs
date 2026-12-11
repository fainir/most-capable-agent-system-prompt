const failureReasons = new Set(["timeout", "unavailable", "unexpected"]);
const customEvents = new Set(["scan_started", "scan_completed", "scan_failed"]);

function browserAllowsMeasurement() {
  return navigator.globalPrivacyControl !== true && navigator.doNotTrack !== "1";
}

export function createScanMetrics(send, canMeasure = browserAllowsMeasurement) {
  let allowed = false;
  let permissionVersion = 0;
  let countedLanding = false;

  function emit(name, reason) {
    if (!allowed || !canMeasure()) return;
    const event = reason ? { name, reason } : { name };
    try {
      // Collector latency or rejection must never interrupt a scan.
      void Promise.resolve(send(event)).catch(() => {});
    } catch {
      // A synchronous collector failure has the same treatment as a rejected request.
    }
  }

  function setAllowed(choice) {
    if (allowed === (choice === true)) return;
    allowed = choice === true;
    permissionVersion += 1;
    if (allowed && !countedLanding && canMeasure()) {
      countedLanding = true;
      emit("landing_view");
    }
  }

  function start() {
    const permission = allowed && canMeasure() ? permissionVersion : null;
    if (permission !== null) emit("scan_started");
    let finished = false;

    return function finish(outcome) {
      if (finished) return;
      finished = true;
      if (permission === null || permission !== permissionVersion) return;
      if (outcome === "completed") {
        emit("scan_completed");
      } else {
        emit("scan_failed", failureReasons.has(outcome) ? outcome : "unexpected");
      }
    };
  }

  return { setAllowed, start };
}

export function betterloopScanSink(writeKey, fetcher = fetch) {
  const validWriteKey = typeof writeKey === "string" && /^(bl|fp)_[a-zA-Z0-9_-]{1,61}$/.test(writeKey);
  let session;
  return function send({ name, reason }) {
    if (!validWriteKey || (name !== "landing_view" && !customEvents.has(name))) return;
    session ??= crypto.randomUUID();
    const event = { t: name === "landing_view" ? "pageview" : "custom", ts: Date.now(), path: "/" };
    if (event.t === "custom") event.attrs = { name };
    if (name === "scan_failed") {
      event.attrs.reason = failureReasons.has(reason) ? reason : "unexpected";
    }
    return fetcher("https://betterloopai.com/api/ingest", {
      method: "POST",
      credentials: "omit",
      referrerPolicy: "no-referrer",
      keepalive: true,
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ key: writeKey, sid: session, events: [event] }),
    });
  };
}
