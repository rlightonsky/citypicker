const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");

// The other suites test functions in isolation, which is why they missed a real outage: a symbol
// removed as dead code was still called by a live function, so the whole quiz threw at runtime while
// `node --check` stayed happy and every unit test passed. These tests execute the ENTIRE shipped
// script under a stub DOM and then drive it, which is the only way to catch that class of bug
// without a browser.

const ROOT = path.join(__dirname, "..");
const html = fs.readFileSync(path.join(ROOT, "index.html"), "utf8");
const SRC = html.slice(html.indexOf("<script>") + 8, html.lastIndexOf("</script>"));

function el(id, tag = "div") {
  const e = {
    id, tagName: tag.toUpperCase(), children: [], childElementCount: 0, dataset: {},
    style: new Proxy({}, { set: () => true, get: () => "" }),
    classList: {
      _s: new Set(),
      add(...c) { c.forEach(x => this._s.add(x)); },
      remove(...c) { c.forEach(x => this._s.delete(x)); },
      toggle(c, f) { f === undefined ? (this._s.has(c) ? this._s.delete(c) : this._s.add(c)) : (f ? this._s.add(c) : this._s.delete(c)); },
      contains(c) { return this._s.has(c); },
    },
    attributes: {},
    setAttribute(k, v) { this.attributes[k] = v; },
    getAttribute(k) { return this.attributes[k] ?? null; },
    hasAttribute(k) { return k in this.attributes; },
    removeAttribute(k) { delete this.attributes[k]; },
    appendChild(c) { this.children.push(c); this.childElementCount = this.children.length; return c; },
    insertBefore(c) { this.children.push(c); this.childElementCount = this.children.length; return c; },
    removeChild(c) { return c; }, remove() {}, focus() {},
    click() { this.onclick && this.onclick({}); },
    addEventListener() {}, removeEventListener() {}, setPointerCapture() {},
    getBoundingClientRect() { return { top: 0, left: 0, width: 100, height: 20, bottom: 20, right: 100 }; },
    querySelector() { return el("q"); }, querySelectorAll() { return []; },
    closest() { return null; }, contains() { return false; }, scrollIntoView() {},
  };
  let h = "";
  Object.defineProperty(e, "innerHTML", { get: () => h, set(v) { h = String(v); }, configurable: true });
  Object.defineProperty(e, "textContent", { get: () => "", set() {}, configurable: true });
  Object.defineProperty(e, "offsetWidth", { get: () => 100, configurable: true });
  return e;
}

function boot(opts = {}) {
  const els = new Map();
  const get = id => { if (!els.has(id)) els.set(id, el(id)); return els.get(id); };
  const clicks = {};
  const document = {
    body: el("body", "body"), documentElement: el("html", "html"),
    getElementById(id) {
      const e = get(id);
      if (!e.__hooked) {
        e.__hooked = true;
        Object.defineProperty(e, "onclick", { configurable: true, set(v) { clicks[id] = v; this._o = v; }, get() { return this._o; } });
      }
      return e;
    },
    createElement: t => el("", t),
    querySelector: () => el("q"), querySelectorAll: () => [],
    addEventListener() {}, removeEventListener() {},
  };
  const g = globalThis;
  const saved = {};
  for (const k of ["document", "window", "location", "history", "matchMedia",
                   "requestAnimationFrame", "cancelAnimationFrame", "getComputedStyle", "fetch",
                   "setTimeout", "clearTimeout", "setInterval", "clearInterval",
                   "addEventListener", "removeEventListener"]) saved[k] = g[k];
  g.document = document;
  g.addEventListener = () => {}; g.removeEventListener = () => {};
  g.window = g;
  g.location = { hash: opts.hash || "", search: opts.search || "", href: "https://x.test/", pathname: "/" };
  g.history = { replaceState() {}, pushState() {} };
  try { Object.defineProperty(g, "navigator", { value: { clipboard: undefined, userAgent: "test" }, configurable: true, writable: true }); } catch (_) {}
  g.matchMedia = q => ({ matches: !!(opts.media && opts.media[q]), addEventListener() {}, addListener() {} });
  g.requestAnimationFrame = cb => { if (opts.raf) cb(0); return 1; };
  g.cancelAnimationFrame = () => {};
  g.getComputedStyle = () => ({ getPropertyValue: () => "#000000" });
  g.fetch = () => new Promise(() => {});
  // Never schedule real async work. The app sets coach timers and photo fetches that would fire
  // after the test has finished and blow up on a torn-down DOM.
  g.setTimeout = () => 1; g.clearTimeout = () => {};
  g.setInterval = () => 1; g.clearInterval = () => {};
  if (opts.noStructuredClone) { saved.structuredClone = g.structuredClone; delete g.structuredClone; }

  let err = null;
  try { new Function(SRC)(); } catch (e) { err = e; }
  // Restore one key at a time; some globals are getter-only and assigning to them throws.
  const restore = () => { for (const k of Object.keys(saved)) { try { g[k] = saved[k]; } catch (_) {} } };
  return { err, clicks, els, get, restore };
}

const CONDITIONS = [
  ["desktop, cold visit", {}],
  ["phone", { media: { "(max-width:760px)": true, "(max-width:900px)": true } }],
  ["dark mode", { media: { "(prefers-color-scheme: dark)": true } }],
  ["reduced motion", { media: { "(prefers-reduced-motion: reduce)": true } }],
  ["deep link ?quiz", { search: "?quiz" }],
  ["shared weights link", { hash: "#p2=" + "1y".repeat(24) + ".17.16.1a.28.00" }],
  ["malformed hash", { hash: "#p2=garbage" }],
  ["hostile hash", { hash: "#p2=" + "z".repeat(48) + ".zz.zz.zz.zz.zz" }],
  ["old browser, no structuredClone", { noStructuredClone: true }],
];

for (const [name, opts] of CONDITIONS) {
  test(`the whole script runs to completion: ${name}`, () => {
    const b = boot(opts);
    try {
      assert.equal(b.err, null, `init threw: ${b.err && b.err.message}`);
      assert.equal(typeof b.clicks.gameBtn, "function",
        "the game button never got a click handler — everything after the throw is dead");
    } finally { b.restore(); }
  });
}

test("starting the game does not throw, and wires its own button", () => {
  const b = boot();
  try {
    assert.equal(b.err, null, `init threw: ${b.err && b.err.message}`);
    let thrown = null;
    try { b.clicks.gameBtn({}); } catch (e) { thrown = e; }
    assert.equal(thrown, null,
      `start() threw: ${thrown && thrown.message}. The intro renders before this point, so the ` +
      `"Let's go" button appears but its handler never attaches — a visible, dead button.`);
    assert.equal(typeof b.clicks["g-start"], "function",
      "the intro's Let's go button has no handler — this is the outage that prompted these tests");
  } finally { b.restore(); }
});

test("the game advances past the intro without throwing", () => {
  const b = boot();
  try {
    b.clicks.gameBtn({});
    let thrown = null;
    try { b.clicks["g-start"]({}); } catch (e) { thrown = e; }
    assert.equal(thrown, null, `advancing from the intro threw: ${thrown && thrown.message}`);
    const stage = b.get("g-stage");
    assert.ok((stage.innerHTML || "").length > 100, "the first question rendered nothing");
  } finally { b.restore(); }
});

test("every identifier the script calls is actually defined", () => {
  // The direct guard against the regression: a symbol deleted as dead code while a live function
  // still calls it. node --check cannot see this, because it is valid syntax.
  const b = boot();
  try {
    assert.equal(b.err, null, `init threw before we could check: ${b.err && b.err.message}`);
    // Exercise the paths unit tests do not reach.
    const paths = [
      ["open the game", () => b.clicks.gameBtn({})],
      ["advance the intro", () => b.clicks["g-start"] && b.clicks["g-start"]({})],
      ["reset", () => b.clicks.resetBtn && b.clicks.resetBtn({})],
      ["toggle theme", () => b.clicks.themeBtn && b.clicks.themeBtn({})],
      ["run the stress test", () => b.clicks.stressBtn && b.clicks.stressBtn({})],
    ];
    for (const [label, run] of paths) {
      let e = null;
      try { run(); } catch (x) { e = x; }
      assert.equal(e, null, `${label} threw: ${e && e.message}`);
    }
  } finally { b.restore(); }
});
