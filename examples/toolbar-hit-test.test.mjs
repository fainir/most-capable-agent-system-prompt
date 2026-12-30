// Run from the repository root: npm install --no-save playwright && npx playwright install chromium
// Then: node --test examples/toolbar-hit-test.test.mjs
// Set PAGE to test your own page: PAGE=http://localhost:3000 node --test --test-name-pattern="every control" examples/toolbar-hit-test.test.mjs
import assert from "node:assert/strict";
import { after, before, test } from "node:test";
import { fileURLToPath } from "node:url";
import { chromium } from "playwright";

const example = new URL("toolbar-hit-test.html", import.meta.url).href;
const checker = fileURLToPath(new URL("hit-test.js", import.meta.url));
let browser;

before(async () => { browser = await chromium.launch({ executablePath: process.env.CHROMIUM || undefined }); });
after(() => browser?.close());

async function open(url, width = 320) {
  const context = await browser.newContext({ viewport: { width, height: 568 }, hasTouch: true });
  await context.addInitScript({ path: checker });
  const page = await context.newPage();
  await page.goto(url);
  return page;
}

test("every control receives its own tap at every width", async () => {
  const page = await open(process.env.PAGE || example);
  for (const width of await page.evaluate(() => widthsToTest())) {
    await page.setViewportSize({ width, height: 568 });
    assert.deepEqual(await page.evaluate(() => coveredControls()), [], `at ${width} pixels`);
  }
});

test("Redo does its job when a finger taps it", async () => {
  const page = await open(example);
  await page.getByRole("button", { name: "Redo", exact: true }).tap();
  assert.equal(await page.locator("output").textContent(), "Redo received the tap.");
});

test("the side-by-side view shows both toolbars at 320 pixels", async () => {
  const page = await open(`${example}?view=both`, 800);
  for (const [title, expected] of [["With the overlap", "Add element"], ["Fixed", "Redo"]]) {
    const frame = page.frameLocator(`iframe[title="${title}"]`);
    assert.equal(await frame.locator("html").evaluate(() => innerWidth), 320);
    const box = await frame.getByRole("button", { name: "Redo", exact: true }).boundingBox();
    await page.mouse.click(box.x + box.width / 2, box.y + box.height / 2);
    assert.equal(await frame.locator("output").textContent(), `${expected} received the tap.`);
  }
});

test("the checker finds the overlap, and only where it is", async () => {
  const page = await open(`${example}?layout=overlap`);
  assert.deepEqual(await page.evaluate(() => widthsToTest()), [320, 359, 360, 361, 375]);
  assert.deepEqual(await page.evaluate(() => widthsToTest({ min: 280, max: 360 })), [280, 359, 360]);
  for (const limits of ["{ min: 400, max: 320 }", "{ min: null }", "{ min: NaN }", "{ max: Infinity }"]) {
    await assert.rejects(page.evaluate(`widthsToTest(${limits})`), /needs 0 < min <= max/);
  }
  for (const width of [320, 360]) {
    await page.setViewportSize({ width, height: 568 });
    assert.deepEqual(await page.evaluate(() => coveredControls()), [
      { control: 'button "Undo"', coveredBy: 'button "Add element"', center: false, points: "3 of 9" },
      { control: 'button "Redo"', coveredBy: 'button "Add element"', center: true, points: "9 of 9" },
    ], `at ${width} pixels`);
  }
  await page.setViewportSize({ width: 361, height: 568 });
  assert.deepEqual(await page.evaluate(() => coveredControls()), []);
});

// The table in plainer-toolbar-hit-test.md: the same broken toolbar, pressed in different ways.
test("a screenshot does not show the overlap", async () => {
  const [broken, fixed] = await Promise.all(["overlap", "fixed"].map(async (layout) => {
    const page = await open(`${example}?layout=${layout}`);
    return page.screenshot({ clip: { x: 0, y: 0, width: 160, height: 568 } }); // the left half, with Undo and Redo
  }));
  assert.ok(broken.equals(fixed));
});

test("a click from a script does not notice the overlap", async () => {
  const presses = {
    "Add element received the tap.": [
      async (page, redo) => { const b = await redo.boundingBox(); await page.touchscreen.tap(b.x + b.width / 2, b.y + b.height / 2); },
      (page, redo) => redo.click({ force: true }),
    ],
    "Redo received the tap.": [
      (page, redo) => redo.evaluate((button) => button.click()),
      (page, redo) => redo.dispatchEvent("click"),
      (page, redo) => redo.press("Enter"),
    ],
  };
  const page = await open(`${example}?layout=overlap`);
  for (const [expected, ways] of Object.entries(presses)) {
    for (const press of ways) {
      await page.reload();
      await press(page, page.getByRole("button", { name: "Redo", exact: true }));
      assert.equal(await page.locator("output").textContent(), expected, String(press));
    }
  }
  const redo = page.getByRole("button", { name: "Redo", exact: true });
  await assert.rejects(redo.tap({ timeout: 5000 }), /intercepts pointer events/);
  await assert.rejects(redo.click({ timeout: 5000 }), /intercepts pointer events/);
});

test("the checker stays quiet about things people can use", async () => {
  const page = await open("about:blank");
  await page.setContent(`
    <style>.pill{width:44px;height:44px;border-radius:50%} .card{position:relative;padding:20px} .card a::after{content:"";position:absolute;inset:0}
      .row{display:flex;overflow:hidden;width:200px} .row button{flex:0 0 150px}
      header{position:relative;z-index:1;background:#eee;height:60px} .skip{position:absolute;top:10px;left:10px} .skip:focus{z-index:2}
      .tile{position:relative;width:200px;height:120px} .tile button{position:absolute} .open{inset:0;width:100%} .save{right:8px;top:8px;width:60px;height:60px}</style>
    <a class="skip" href="#main">Skip to content</a><header>Site</header>
    <div class="tile"><button class="open">Open</button><button class="save">Save</button></div>
    <button class="pill">Round</button>
    <label><input type="checkbox" style="position:absolute"><span style="position:relative;background:#fff">Label over its own box</span></label>
    <div class="card"><a href="/post"><img alt="" width="40" height="40"></a><a href="/post">Same address</a></div>
    <button disabled>Disabled</button><div inert><button>Inert</button></div>
    <div class="row"><button>One</button><button>Two</button><button>Three</button></div>
    <p style="width:120px">Some words and then <a href="/long">a link that is long enough to wrap over lines</a></p>`);
  assert.deepEqual(await page.evaluate(() => coveredControls()), []);
});

test("the checker reports a bar, a layer over a card and a pop-up, but not a modal dialog", async () => {
  const page = await open("about:blank");
  await page.setContent(`
    <div style="height:900px"></div><button>Save</button>
    <div id="bar" style="position:fixed;bottom:0;left:0;right:0;height:80px;background:#ddd">Cookies</div>`);
  assert.deepEqual((await page.evaluate(() => coveredControls())).map((r) => [r.control, r.coveredBy, r.center]), [['button "Save"', 'div "Cookies"', true]]);
  await page.setContent(`<style>.c{position:relative}.c::after{content:"";position:absolute;inset:0}</style><div class="c" id="card"><button>Buy</button></div>`);
  assert.deepEqual((await page.evaluate(() => coveredControls())).map((r) => [r.control, r.center]), [['button "Buy"', true]]);
  await page.setContent(`<button>Behind</button><div role="dialog" aria-modal="true" style="position:fixed;inset:0;background:#fff"><button>Close</button></div>`);
  assert.deepEqual(await page.evaluate(() => coveredControls()), []);
  await page.setContent(`<button>Behind</button><dialog>Sure?<button>Yes</button></dialog>`);
  await page.evaluate(() => document.querySelector("dialog").showModal());
  assert.deepEqual(await page.evaluate(() => coveredControls()), []);
  for (const tag of ['div role="dialog"', "dialog open"]) {
    await page.setContent(`<button>Behind</button><${tag} style="position:fixed;inset:0 auto auto 0;margin:0;width:200px;height:80px;background:#fff">Tip</${tag.split(" ")[0]}>`);
    assert.deepEqual((await page.evaluate(() => coveredControls())).map((r) => [r.control, r.center]), [['button "Behind"', true]]);
  }
});
