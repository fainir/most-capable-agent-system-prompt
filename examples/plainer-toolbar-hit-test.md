# Test what a narrow toolbar actually receives

A button can be visible, enabled and in the right place, and still not get the tap, because something else lies on top of it. At 320 CSS pixels wide, a tap on the center of Redo in Plainer’s guest note opened Add element: with its label showing, the clickable area of that button reached over Redo. At 375 pixels, a width many people test at, there was enough room and nothing was wrong.

Plainer’s fix hides the visible Add element label at widths of 360 pixels and below. The plus icon remains visible and the button still has the accessible name “Add element.” Wider layouts keep the label.

The example below is a small copy of the problem. Both toolbars look right. In one of them, the clickable area of Add element is wider than the part you see.

![Two toolbars, 320 pixels wide. Both show Undo, Redo and an Add element button. After a tap on Redo, the first one says that Add element received the tap. The second one says that Redo received it.](assets/toolbar-hit-test.png)

## See it

1. Open the [standalone toolbar example](toolbar-hit-test.html) on GitHub. Choose **Download raw file**, then open the downloaded HTML file in a browser.
2. Choose **See both at 320 pixels**. On a screen of 360 pixels or less, use the two layout links instead.
3. Tap the center of Redo, the curved arrow on the right, in both toolbars. The first one says **Add element received the tap**. The second one says **Redo received the tap**.

## Why an agent misses it

Nine checks of Redo on the broken toolbar at 320 pixels, run with Playwright in Chromium:

| Check | What happens | Notices the problem? |
| --- | --- | --- |
| Look at a screenshot | Undo and Redo look the same as on the fixed toolbar | No |
| Tap at its position, as a finger does | Add element opens | Only if you check what happened next |
| `click({ force: true })` | Add element opens | Only if you check what happened next |
| `button.click()` in a script | Redo works | No |
| `dispatchEvent("click")` | Redo works | No |
| Enter on the keyboard | Redo works | No |
| `locator.tap()` | Stops with “intercepts pointer events” | Yes |
| `locator.click()` | Stops with “intercepts pointer events” | Yes |
| `coveredControls()` from this page | Lists Redo and what covers it | Yes |

A script click goes straight to the button, so it passes on a toolbar that no thumb can use. The list of buttons that a browser agent reads does not help: it shows Redo like any other button. An agent’s own click tool may press the right position and answer “clicked,” although another button got the press.

Playwright’s normal actions [check that the element receives the events](https://playwright.dev/docs/actionability#receives-events). Use them, leave `force` out, and check the result after every press.

## Check every control on a page

[hit-test.js](hit-test.js) has no dependencies. Paste it into the browser console on your page, then run:

```js
coveredControls()
```

On the broken toolbar at 320 pixels it returns:

```js
[
  { control: 'button "Undo"', coveredBy: 'button "Add element"', center: false, points: "3 of 9" },
  { control: 'button "Redo"', coveredBy: 'button "Add element"', center: true, points: "9 of 9" }
]
```

`center: true` means that a normal tap goes to the wrong place. `center: false` means that a part of the control is covered: here Undo works in the middle and fails at its right edge, which a check of the center alone does not show. An empty list means that it found nothing on top of the controls it looked at, at those nine points and at this width.

It scrolls to each control and asks the browser which element is on top at nine points, with [`elementFromPoint()`](https://developer.mozilla.org/en-US/docs/Web/API/Document/elementFromPoint). It leaves out what is covered on purpose: disabled controls, a page behind an open modal dialog, a small button inside a card, and links that appear on keyboard focus.

Run `widthsToTest()` to get the widths that matter for your page: 320, 375 and both sides of the breakpoints in its media queries, up to 1,440 pixels. For this example that is 320, 359, 360, 361 and 375. For other limits, use `widthsToTest({ min: 280, max: 1920 })`.

## Keep it in your tests

[toolbar-hit-test.test.mjs](toolbar-hit-test.test.mjs) runs the check at each of those widths and repeats every check in the table above. From the repository root:

```sh
npm install --no-save playwright
npx playwright install chromium
node --test examples/toolbar-hit-test.test.mjs
```

To run it on your own page, with your development server started:

```sh
PAGE=http://localhost:3000 node --test --test-name-pattern="every control" examples/toolbar-hit-test.test.mjs
```

## Give it to your agent

Copy `hit-test.js` into your project, fill in the page and paste this:

```md
Check that people can use every control on <page>.

1. Load hit-test.js in the page. Run widthsToTest(), then coveredControls() at each of those widths.
2. Fix every row with center: true. For the other rows, look at a screenshot and decide.
3. Then use the page as a person does: press by position or with a normal Playwright tap. Do not use
   button.click(), dispatchEvent or force.
4. After each press, read the state that should have changed. "Clicked" is not proof.
5. Show me the list before and after, and the widths you tested.
```

## What it does not tell you

- **Size and spacing.** A control can get its taps and still be too small. See the [W3C guidance on target size](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html).
- **The keyboard.** Test it separately. In this example it worked all along.
- **Controls that are switched off.** It skips disabled controls, and also those with `pointer-events: none` in the CSS. If such a button looks usable, that is a bug this check does not report.
- **Hidden states.** Open menus, dialogs and the on-screen keyboard first, then run the check again. Answer the cookie banner too, or the links behind it are listed.
- **Frames, web components and canvas.** It does not look inside them.
- **Some breakpoints.** It does not read container queries, or stylesheets from other sites. Add those widths yourself.

## Try the real note

The author of this repository also builds Plainer. [Open the sample note](https://plainer.app/demo/from-toolbar-guide) in a fresh browser, add a line, undo it and redo it. At 320 pixels the plus button opens the Add element picker. Close it and reload. The line stays in this browser. **Keep a copy** opens the free account form with your note still available in the browser.
