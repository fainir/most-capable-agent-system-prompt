# Test what a narrow toolbar actually receives

At 320 CSS pixels wide, Redo in Plainer’s guest note was enabled and visible. A tap at its center opened Add element. The visible label on the separately positioned Add element button put its clickable area over Redo. The same edit and Undo left enough room for Redo at 375 pixels.

Plainer’s fix hides the visible Add element label at widths of 360 pixels and below. The plus icon remains visible and the button still has the accessible name “Add element.” Wider layouts keep the label.

## Reproduce the overlap

1. Open the [standalone toolbar example](toolbar-hit-test.html) on GitHub. Choose **Download raw file**, then open the downloaded HTML file in a browser.
2. Set the viewport to 320 pixels wide in the browser’s responsive mode. Choose **Reproduce the overlap** and tap the center of Redo, the curved arrow on the right of Undo. The output says **Add element received the tap**.
3. Choose **Try the fixed toolbar** and repeat the tap. The output says **Redo received the tap**. Tap the plus control to check that Add element still works.

The fixed example places both button groups in the same flex row and hides the visible Add element label on narrow screens.

## Check the target before tapping

Find an enabled control by role and accessible name. Use its center with `elementFromPoint()`, which returns the top element at that point in the viewport. A descendant such as the button’s icon counts as part of the button. Then send a touch event to the same coordinates and assert the resulting state. [MDN hit testing](https://developer.mozilla.org/en-US/docs/Web/API/Document/elementFromPoint)

With the example served locally, this Playwright test exercises the fixed toolbar. Add `?layout=overlap` to the URL to see the center check fail at 320 pixels.

```js
import { expect, test } from "@playwright/test";

test.use({ viewport: { width: 320, height: 568 }, hasTouch: true });

test("Redo receives the tap at its center", async ({ page }) => {
  await page.goto("http://127.0.0.1:8000/examples/toolbar-hit-test.html");
  const redo = page.getByRole("button", { name: "Redo", exact: true });
  await expect(redo).toBeEnabled();
  await redo.scrollIntoViewIfNeeded();

  const point = await redo.evaluate(button => {
    const { left, top, width, height } = button.getBoundingClientRect();
    const x = left + width / 2;
    const y = top + height / 2;
    return { x, y, hitsButton: button.contains(document.elementFromPoint(x, y)) };
  });

  expect(point.hitsButton).toBe(true);
  await page.touchscreen.tap(point.x, point.y);
  await expect(page.locator("output")).toHaveText("Redo received the tap.");
});
```

Run `python3 -m http.server 8000 --bind 127.0.0.1` from the repository root to serve the example. Use the same check at the smallest supported viewport and just above the breakpoint. Test keyboard activation separately. A center check covers one point on a control. Also check target size and spacing. [W3C target-size guidance](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)

## Try the real note

The author of this repository also builds Plainer. [Open the sample note](https://plainer.app/demo/from-toolbar-guide) in a fresh browser, add a line, undo it and redo it. At 320 pixels the plus button opens the Add element picker. Close it and reload. The line stays in this browser. **Keep a copy** opens the free account form with your note still available in the browser.
