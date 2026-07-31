const { test } = require("node:test");
const assert = require("node:assert/strict");
const { DATA, quiz } = require("./harness.js");

const CATS = DATA.cats.map(c => c.key);
const size = k => DATA.factors.filter(f => f.cat === k).length;

// The two categories furthest apart in factor count, which is where the size bias showed up.
const smallest = CATS.slice().sort((a, b) => size(a) - size(b))[0];
const largest = CATS.slice().sort((a, b) => size(b) - size(a))[0];

test("equal stars give equal budget regardless of how many factors a category has", () => {
  const { seed, computeFW, catShares } = quiz();
  seed({ [smallest]: 5, [largest]: 5 });
  const sh = catShares(computeFW());
  const gap = Math.abs(sh[smallest] - sh[largest]);
  assert.ok(gap < 1.5,
    `${smallest} (${size(smallest)} factors) got ${sh[smallest].toFixed(2)}% and ${largest} (${size(largest)} factors) got ${sh[largest].toFixed(2)}% — a ${gap.toFixed(2)}pp gap means category size is leaking into the budget again`);
});

test("cross-category evidence actually moves the budget", () => {
  const a = quiz(); a.seed({ climate: 2, urban: 2 });
  const before = a.catShares(a.computeFW()).climate;
  const b = quiz();
  const boost = {}; DATA.factors.filter(f => f.cat === "climate").forEach(f => boost[f.key] = 40);
  b.seed({ climate: 2, urban: 2 }, boost);
  const after = b.catShares(b.computeFW()).climate;
  assert.ok(after - before > 3,
    `climate share moved only ${(after - before).toFixed(2)}pp; cross-category answers are being discarded again`);
});

test("the budget stays bounded — evidence tilts the stars, it cannot overturn them", () => {
  const q = quiz();
  const boost = {}; DATA.factors.filter(f => f.cat === "climate").forEach(f => boost[f.key] = 500);
  q.seed({ climate: 1, urban: 9 }, boost);
  const sh = q.catShares(q.computeFW());
  assert.ok(sh.urban > sh.climate,
    `9 stars on urban lost to 1 star on climate (${sh.urban.toFixed(1)}% vs ${sh.climate.toFixed(1)}%) — the drift cap is not holding`);
});

test("within-category sharpness no longer depends on the star budget", () => {
  const ratios = [2, 3, 4].map(stars => {
    const q = quiz();
    q.seed({ climate: stars, urban: 10 - stars }, { comfy: +27, dew: -27 });
    const nf = q.computeFW();
    return nf.comfy / Math.max(1, nf.dew);
  });
  const spread = Math.max(...ratios) / Math.min(...ratios);
  assert.ok(spread < 1.5,
    `sharpness ratios ${ratios.map(r => r.toFixed(1)).join(", ")} vary by ${spread.toFixed(2)}x across star budgets`);
});

test("a category with no stars contributes nothing", () => {
  const q = quiz();
  q.seed({ climate: 10 });
  const nf = q.computeFW();
  for (const f of DATA.factors) {
    if (f.cat !== "climate") assert.equal(nf[f.key], 0, `${f.key} has weight despite its category getting no stars`);
  }
});

test("every produced weight is an integer in 0..100", () => {
  const q = quiz();
  q.seed({ climate: 3, urban: 3, cost: 2, culture: 1, nature: 1 }, { comfy: +30, safety: -20 });
  const nf = q.computeFW();
  for (const f of DATA.factors) {
    const v = nf[f.key];
    assert.ok(Number.isInteger(v), `${f.key} = ${v} is not an integer`);
    assert.ok(v >= 0 && v <= 100, `${f.key} = ${v} is outside 0..100`);
  }
});

test("computeFW is a pure function of its inputs", () => {
  const stars = { climate: 4, urban: 3, cost: 3 };
  const elo = { comfy: +20, buy: +10, safety: -5 };
  const a = quiz(); a.seed(stars, elo);
  const b = quiz(); b.seed(stars, elo);
  assert.deepEqual(a.computeFW(), b.computeFW(), "identical answers must produce identical weights");
  const q = quiz(); q.seed(stars, elo);
  assert.deepEqual(q.computeFW(), q.computeFW(), "calling twice must not change the result");
});

test("the highest-elo factor in a category wins that category", () => {
  const q = quiz();
  q.seed({ climate: 5 }, { comfy: +40, gloom: -10, winterT: -10, dew: -10 });
  const nf = q.computeFW();
  const climate = DATA.factors.filter(f => f.cat === "climate");
  const top = climate.slice().sort((a, b) => nf[b.key] - nf[a.key])[0];
  assert.equal(top.key, "comfy", `expected comfy to lead its category, got ${top.key}`);
});
