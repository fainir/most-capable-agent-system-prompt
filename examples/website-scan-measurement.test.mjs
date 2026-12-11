import assert from "node:assert/strict";
import { test } from "node:test";
import { betterloopScanSink, createScanMetrics } from "./website-scan-measurement.mjs";

test("measures one landing and one terminal outcome per eligible scan", () => {
  const events = [];
  const metrics = createScanMetrics((event) => events.push(event), () => true);
  metrics.setAllowed(true);
  metrics.setAllowed(true);
  const first = metrics.start();
  first("completed");
  first("unavailable");
  const second = metrics.start();
  second("timeout");
  second("completed");
  assert.deepEqual(events, [
    { name: "landing_view" },
    { name: "scan_started" },
    { name: "scan_completed" },
    { name: "scan_started" },
    { name: "scan_failed", reason: "timeout" },
  ]);
});

test("leaves out non-consenting scans and in-flight outcomes after withdrawal", () => {
  const events = [];
  const metrics = createScanMetrics((event) => events.push(event), () => true);
  const before = metrics.start();
  metrics.setAllowed(false);
  metrics.setAllowed(true);
  before("completed");
  const inFlight = metrics.start();
  metrics.setAllowed(false);
  metrics.setAllowed(true);
  inFlight("completed");
  assert.deepEqual(events, [{ name: "landing_view" }, { name: "scan_started" }]);
});

test("honors browser privacy signals", () => {
  const events = [];
  const metrics = createScanMetrics((event) => events.push(event), () => false);
  metrics.setAllowed(true);
  metrics.start()("completed");
  assert.deepEqual(events, []);
});

test("contains synchronous and asynchronous collector failures", async () => {
  for (const send of [
    () => { throw new Error("offline"); },
    () => Promise.reject(new Error("offline")),
  ]) {
    const metrics = createScanMetrics(send, () => true);
    assert.doesNotThrow(() => {
      metrics.setAllowed(true);
      metrics.start()("completed");
    });
  }
  await new Promise((resolve) => setImmediate(resolve));
});

test("the Betterloop adapter emits only the fixed path, event shape and allowed reason", () => {
  const requests = [];
  const send = betterloopScanSink("bl_fixture", (target, options) => requests.push({ target, options }));
  const sampleInput = "https://synthetic.example/private?marker=never-send";
  send({ name: "landing_view", url: sampleInput });
  send({ name: "scan_failed", reason: sampleInput, url: sampleInput });
  send({ name: sampleInput });
  assert.equal(requests.length, 2);
  const [landing, failure] = requests.map(({ target, options }) => {
    assert.equal(target, "https://betterloopai.com/api/ingest");
    assert.equal(options.credentials, "omit");
    assert.equal(options.referrerPolicy, "no-referrer");
    assert.ok(!options.body.includes("synthetic.example"));
    const body = JSON.parse(options.body);
    assert.deepEqual(Object.keys(body), ["key", "sid", "events"]);
    assert.deepEqual(body.events.map(({ path }) => path), ["/"]);
    return body;
  });
  assert.equal(landing.sid, failure.sid);
  assert.equal(landing.events[0].t, "pageview");
  assert.deepEqual(failure.events[0].attrs, { name: "scan_failed", reason: "unexpected" });
});

test("rejects malformed or secret read-key shapes before sending", () => {
  const rejectSend = () => assert.fail("Invalid key reached the collector");
  for (const key of ["", "fixture", "blk_fixture", "fpk_fixture", "bl_" + "a".repeat(62)]) {
    betterloopScanSink(key, rejectSend)({ name: "landing_view" });
  }
});
