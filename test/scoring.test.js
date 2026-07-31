const { test } = require("node:test");
const assert = require("node:assert/strict");
const { DATA, core } = require("./harness.js");

const { norm, scoreOf, gateMult, totalW, rawTotalW, ranked, POOL, contribs, impWord } = core();
const F = DATA.factors;

test("every rating lands in 0..1", () => {
  for (const c of POOL) for (const f of F) {
    const r = norm(f, c);
    assert.ok(Number.isFinite(r), `${c.name}.${f.key} is not finite`);
    assert.ok(r >= 0 && r <= 1, `${c.name}.${f.key} = ${r} is outside 0..1`);
  }
});

test("the ordinal factors are spread, not pinned to the rails", () => {
  const ord = F.filter(f => f.ord);
  assert.equal(ord.length, 3, "expected exactly three ordinal factors");
  for (const f of ord) {
    const rs = POOL.map(c => norm(f, c));
    const pinned = rs.filter(r => r <= 1e-9 || r >= 1 - 1e-9).length;
    assert.equal(pinned, 0, `${f.key} has ${pinned} cities pinned at a rail — the midrank has regressed`);
    assert.ok(new Set(rs.map(r => r.toFixed(6))).size >= 8, `${f.key} lost resolution`);
  }
});

test("winsorised factors keep the outlier guard on price", () => {
  const buy = F.find(f => f.key === "buy");
  const rs = POOL.map(c => norm(buy, c));
  const distinct = new Set(rs.map(r => r.toFixed(6))).size;
  assert.ok(distinct > 30, `price collapsed to ${distinct} distinct ratings; winsorisation is over-clamping`);
});

test("the gate never escapes its floor or exceeds 1", () => {
  const floor = 1 - (DATA.defSev / 100) * 0.85;
  for (const c of POOL) {
    const g = gateMult(c);
    assert.ok(g <= 1 + 1e-12, `${c.name} gate ${g} exceeds 1`);
    assert.ok(g >= floor - 1e-12, `${c.name} gate ${g} is below the floor ${floor}`);
  }
});

test("a city at or above the gate threshold is not penalised", () => {
  for (const c of POOL) {
    if (c[DATA.gate.key] >= DATA.gate.T) assert.equal(gateMult(c), 1, `${c.name} should pass the gate cleanly`);
  }
});

test("all weights Off yields no information and is detectable", () => {
  const saved = { ...DATA.defFW };
  const { norm: n2, scoreOf: s2, totalW: t2, rawTotalW: r2, POOL: P2, fw } = core();
  for (const f of F) fw[f.key] = 0;
  assert.equal(r2(), 0, "rawTotalW must report zero so the UI can say so");
  assert.equal(t2(), 1, "totalW keeps its divide-by-zero guard");
  const scores = new Set(P2.map(c => s2(c).toFixed(9)));
  assert.equal(scores.size, 1, "with no weights every city must score identically");
  assert.ok([...scores][0] === "0.000000000", "and that score should be zero");
  assert.deepEqual(Object.keys(saved).length, 24, "sanity: the default set still has 24 entries");
});

test("contributions sum to the gated score", () => {
  for (const c of POOL) {
    const sum = contribs(c).reduce((a, b) => a + b, 0);
    assert.ok(Math.abs(sum - scoreOf(c)) < 1e-12, `${c.name}: category parts ${sum} != score ${scoreOf(c)}`);
  }
});

test("the ranking is a total order with no NaN", () => {
  const rk = ranked();
  assert.equal(rk.length, POOL.length);
  for (let i = 1; i < rk.length; i++) {
    assert.ok(Number.isFinite(rk[i].s), `${rk[i].c.name} has a non-finite score`);
    assert.ok(rk[i - 1].s >= rk[i].s, "ranking is not monotonically decreasing");
  }
});

test("the displayed scale never reaches 100, and the caption's claim holds", () => {
  const top = Math.max(...POOL.map(c => scoreOf(c) * 100));
  assert.ok(top < 100, "if a city ever reaches 100 the leaderboard caption is wrong");
  assert.ok(top > 40, `top score ${top} looks broken`);
});

test("impWord covers the whole 0..100 range", () => {
  for (let v = 0; v <= 100; v++) assert.ok(typeof impWord(v) === "string" && impWord(v).length, `no word for ${v}`);
  assert.equal(impWord(0), "Off");
});
