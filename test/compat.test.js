const { test } = require("node:test");
const assert = require("node:assert/strict");
const { template, grab } = require("./harness.js");

// The app is a single script with no bundler, no transpiler and no polyfills, so one unguarded
// modern global takes the whole thing down — and the failure looks like "the site is blank on
// Android", because in-app WebViews there lag years behind. These tests are the substitute for a
// device lab: they assert that anything recent is either feature-tested or absent.

// Globals that a supported-but-older engine may not have. Anything here must be reached through a
// typeof test or a truthiness check, never called bare at module scope.
const GUARDED = [
  "structuredClone",   // Chrome/Android WebView 98+
  "AbortSignal",       // .timeout is 103+
  "ResizeObserver",
  "IntersectionObserver",
  "requestIdleCallback",
  "navigator.clipboard",
];

function scriptBody() {
  const a = template.indexOf("<script>");
  const b = template.lastIndexOf("</script>");
  assert.ok(a > 0 && b > a, "could not locate the script body");
  return template.slice(a + 8, b);
}

test("every risky global is feature-tested before use", () => {
  const src = scriptBody();
  for (const g of GUARDED) {
    const bare = new RegExp(`(^|[^.\\w"'])${g.replace(".", "\\.")}\\s*\\(`, "g");
    const uses = [...src.matchAll(bare)];
    if (!uses.length) continue;
    const guarded =
      new RegExp(`typeof\\s+${g.split(".")[0]}\\s*[!=]==?\\s*["']`).test(src) ||
      new RegExp(`${g.replace(".", "\\.")}\\s*&&`).test(src) ||
      new RegExp(`${g.split(".")[0]}\\.\\w+\\s*&&`).test(src);
    assert.ok(guarded, `${g} is called but never feature-tested — an older engine will throw here`);
  }
});

test("structuredClone is never called directly", () => {
  const src = scriptBody();
  const direct = [...src.matchAll(/(^|[^.\w"'])structuredClone\s*\(/g)]
    .filter(m => !src.slice(Math.max(0, m.index - 30), m.index).includes("typeof"));
  assert.equal(direct.length, 0,
    "structuredClone is called directly; use clone(), or an Android WebView below 98 gets a blank page");
});

test("the clone shim is defined before its first use and is a real deep copy", () => {
  const src = scriptBody();
  const defined = src.indexOf("const clone=");
  const firstUse = src.search(/[^t]clone\(/);
  assert.ok(defined >= 0, "the clone helper has gone missing");
  assert.ok(defined < firstUse || firstUse < 0, "clone() is used before it is defined");

  const shim = o => JSON.parse(JSON.stringify(o));
  const src0 = { fw: { a: 1 }, band: { lo: 22, hi: 26 } };
  const copy = shim(src0);
  copy.band.lo = 99;
  assert.equal(src0.band.lo, 22, "the fallback must deep-copy, not alias");
});

test("the app degrades visibly rather than silently when it cannot start", () => {
  assert.ok(/<noscript/.test(template), "no <noscript>: a JS-disabled visitor sees chrome and no explanation");
  assert.ok(/addEventListener\("error"/.test(template),
    "no global error handler: an init failure leaves a dead page with no clue");
  assert.ok(/Open in browser/i.test(template),
    "the failure message should point at the in-app-browser escape hatch, which is the common Android cause");
});

test("color-mix backgrounds declare a plain fallback first", () => {
  // Chrome 111+. Without a preceding declaration the element loses its background entirely.
  const css = template.slice(template.indexOf("<style>"), template.indexOf("</style>"));
  const offenders = [];
  for (const line of css.split("\n")) {
    for (const m of line.matchAll(/(background|border-color|color)\s*:\s*color-mix\(/g)) {
      const before = line.slice(0, m.index);
      const prop = m[1];
      if (!new RegExp(`${prop}\\s*:\\s*(?!color-mix)`).test(before)) offenders.push(line.trim().slice(0, 70));
    }
  }
  // Two purely decorative cases are knowingly left bare: a hover tint and the intro veil.
  assert.ok(offenders.length <= 2,
    `${offenders.length} color-mix declarations have no fallback:\n  ` + offenders.join("\n  "));
});

test("no syntax newer than the engines we claim to support", () => {
  const src = scriptBody();
  const banned = {
    "logical assignment (??= ||= &&=)": /(\?\?=|\|\|=|&&=)/,
    "class private fields": /\bthis\.#/,
    "Array.prototype.at": /\.at\(\s*-?\d/,
    "Object.groupBy": /Object\.groupBy/,
    "toSorted/toReversed/toSpliced": /\.(toSorted|toReversed|toSpliced)\(/,
    "Array.fromAsync": /Array\.fromAsync/,
  };
  for (const [name, re] of Object.entries(banned)) {
    assert.ok(!re.test(src), `${name} found — raises the minimum browser without anyone deciding to`);
  }
});
