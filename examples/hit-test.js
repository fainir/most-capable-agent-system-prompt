// Finds controls that look usable but do not receive the tap. No dependencies.
// Paste it into the browser console, then run coveredControls(). For use in a test, see toolbar-hit-test.test.mjs.
(() => {
  const CONTROLS = "a[href], button, input:not([type=hidden]), select, textarea, summary, [contenteditable=true], " +
    "[role=button], [role=link], [role=tab], [role=menuitem], [role=checkbox], [role=radio], [role=switch], [role=option]";
  const MODAL = "dialog:modal, [aria-modal=true]";
  // Nine points: the center, and eight between the center and the edge. The corners are left out, because a
  // round button does not receive taps there.
  const POINTS = [[0.5, 0.5], [0.2, 0.5], [0.8, 0.5], [0.5, 0.2], [0.5, 0.8], [0.25, 0.25], [0.75, 0.25], [0.25, 0.75], [0.75, 0.75]];

  const label = (el) => {
    const text = el.getAttribute("aria-label") || el.innerText || el.getAttribute("title") || el.getAttribute("placeholder") || el.id || "";
    return `${el.tagName.toLowerCase()} "${text.trim().replace(/\s+/g, " ").slice(0, 40)}"`;
  };

  const usable = (el) => {
    if (el.matches(":disabled") || el.closest("[inert], [aria-disabled=true]")) return false;
    if (el.checkVisibility && !el.checkVisibility({ opacityProperty: true, visibilityProperty: true })) return false;
    return getComputedStyle(el).pointerEvents !== "none";
  };

  // A part of the control, its label, or another link to the same address does what the person wanted.
  const same = (el, hit) => el.contains(hit) ||
    [...(el.labels || [])].some((l) => l.contains(hit)) ||
    Boolean(el.href && hit.closest("a[href]")?.href === el.href);

  // Is the point cut off by a scrolling or clipping parent, as in a carousel? Then nobody sees the control there.
  const clipped = (el, x, y) => {
    for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) {
      if (getComputedStyle(p).overflow === "visible") continue;
      const r = p.getBoundingClientRect();
      if (x < r.left || x > r.right || y < r.top || y > r.bottom) return true;
    }
    return false;
  };

  // A small Save button inside a card is on purpose. A neighbor that reaches into the control is not.
  const inside = (el, hit) => {
    const button = hit.closest(CONTROLS);
    if (!button) return false;
    const a = el.getBoundingClientRect(), b = button.getBoundingClientRect();
    return b.left >= a.left - 1 && b.right <= a.right + 1 && b.top >= a.top - 1 && b.bottom <= a.bottom + 1;
  };

  // "Skip to content" links stay behind the header until the keyboard reaches them.
  const shownOnFocus = (el) => {
    if (!(el.getAttribute("href") || "").startsWith("#")) return false;
    const before = document.activeElement;
    el.focus({ preventScroll: true });
    const r = el.getBoundingClientRect();
    const hit = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2);
    el.blur();
    before?.focus?.({ preventScroll: true });
    return Boolean(hit && el.contains(hit));
  };

  // One row per control that another element covers. center: true means a normal tap goes to the wrong place.
  globalThis.coveredControls = () => {
    const back = [scrollX, scrollY];
    const rows = [];
    for (const el of document.querySelectorAll(CONTROLS)) {
      if (!usable(el)) continue;
      el.scrollIntoView({ block: "center", inline: "center", behavior: "instant" });
      // A link that wraps has one box per line; the largest one is where people tap.
      const box = [...el.getClientRects()].sort((a, b) => b.width * b.height - a.width * a.height)[0];
      if (!box || box.width < 4 || box.height < 4) continue;
      let covered = 0, center = false, by = null;
      POINTS.forEach(([fx, fy], i) => {
        const x = box.left + box.width * fx, y = box.top + box.height * fy;
        const hit = document.elementFromPoint(x, y);
        if (!hit || same(el, hit) || clipped(el, x, y)) return;
        if (i > 0 && (hit.contains(el) || inside(el, hit))) return; // the background next to an odd shape
        covered++;
        if (i === 0) center = true;
        by ??= hit;
      });
      if (!covered || (center && shownOnFocus(el))) continue;
      const modal = by.closest(MODAL);
      if (modal && !modal.contains(el)) continue; // a modal dialog blocks the page on purpose, other pop-ups do not
      rows.push({ control: label(el), coveredBy: label(by.closest(CONTROLS) || by), center, points: `${covered} of ${POINTS.length}` });
    }
    scrollTo({ left: back[0], top: back[1], behavior: "instant" });
    return rows;
  };

  // Layouts break at the edges of a breakpoint, so test 320, 375 and both sides of the widths in the page's media queries.
  globalThis.widthsToTest = ({ min = 320, max = 1440 } = {}) => {
    if (!(min > 0 && min <= max && max < Infinity)) throw new RangeError("widthsToTest needs 0 < min <= max");
    const widths = new Set([min]);
    const add = (w) => { if (w >= min && w <= max) widths.add(w); };
    add(375);
    const read = (condition) => {
      for (const [, value, unit] of condition.matchAll(/([\d.]+)(px|r?em)/g)) {
        const px = parseFloat(value) * (unit === "px" ? 1 : 16);
        [Math.ceil(px) - 1, Math.ceil(px), Math.floor(px) + 1].forEach(add);
      }
    };
    const walk = (rules) => {
      for (const rule of rules) {
        if (rule.media && /width/.test(rule.media.mediaText)) read(rule.media.mediaText);
        if (rule.cssRules) walk(rule.cssRules);
      }
    };
    for (const sheet of document.styleSheets) {
      if (/width/.test(sheet.media.mediaText)) read(sheet.media.mediaText);
      try { walk(sheet.cssRules); } catch { /* a stylesheet from another site cannot be read */ }
    }
    return [...widths].sort((a, b) => a - b);
  };
})();
