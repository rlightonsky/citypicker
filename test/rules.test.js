const { test } = require("node:test");
const assert = require("node:assert/strict");
const { DATA, core, grab } = require("./harness.js");

const { RULES, ruleFails, setRulesMask, ranked, POOL, contribs } = core();

test("every rule has a distinct power-of-two bit", () => {
  const bits = RULES.map(r => r.bit);
  assert.equal(new Set(bits).size, bits.length, "duplicate rule bits");
  for (const b of bits) assert.equal(b & (b - 1), 0, `bit ${b} is not a power of two`);
});

test("no rule is armed by default", () => {
  for (const c of POOL) assert.equal(ruleFails(c).length, 0, `${c.name} fails a rule with none armed`);
});

test("arming a rule only ever removes cities, never adds", () => {
  const before = POOL.filter(c => ruleFails(c).length === 0).length;
  for (const r of RULES) {
    setRulesMask(r.bit);
    const after = POOL.filter(c => ruleFails(c).length === 0).length;
    assert.ok(after <= before, `rule ${r.id} increased the passing set`);
    setRulesMask(0);
  }
});

test("a city that fails a rule genuinely violates its stated test", () => {
  for (const r of RULES) {
    setRulesMask(r.bit);
    for (const c of POOL) {
      const fails = ruleFails(c).length > 0;
      assert.equal(fails, r.test(c), `${c.name} disagrees with rule ${r.id}`);
    }
    setRulesMask(0);
  }
});

test("the podium can never crown a city the user ruled out", () => {
  // openPodium's contract, asserted directly against the source: it must not fall back to the
  // unfiltered ranking when fewer than three cities pass. This is the defect that once let the
  // reveal hand you a city you had just excluded, contradicting README.md's own promise.
  const body = grab("function openPodium(");
  assert.ok(!/if\(rk\.length<3\)rk=ranked\(\)/.test(body),
    "openPodium has regained the fallback that discards the user's dealbreakers");
  assert.ok(/buildPodiumEmpty/.test(body),
    "openPodium no longer routes the fewer-than-three case to an explicit empty state");
});

test("arming every rule still leaves the ranking well-formed", () => {
  setRulesMask(RULES.reduce((a, r) => a | r.bit, 0));
  const rk = ranked();
  assert.equal(rk.length, POOL.length, "ruled-out cities must stay in the ranking, dimmed");
  for (const r of rk) assert.ok(Number.isFinite(r.s), `${r.c.name} scored non-finite under all rules`);
  setRulesMask(0);
});

test("joint places are assigned to equal displayed scores", () => {
  // Mirrors renderLB's assignment: equal score at one decimal means equal place.
  const rk = ranked();
  const shown = r => (contribs(r.c).reduce((a, b) => a + b, 0) * 100).toFixed(1);
  let rn = 0, seen = 0, prev = null;
  const places = [];
  for (const r of rk) {
    seen++;
    const sv = shown(r);
    if (sv === prev) places.push({ joint: true, place: rn, name: r.c.name, sv });
    else { rn = seen; prev = sv; places.push({ joint: false, place: rn, name: r.c.name, sv }); }
  }
  const joints = places.filter(p => p.joint);
  assert.ok(joints.length > 0, "expected at least one displayed tie in this dataset");
  for (const j of joints) {
    const leader = places.find(p => p.place === j.place && !p.joint);
    assert.ok(leader, `joint entry ${j.name} has no leader at place ${j.place}`);
    assert.equal(leader.sv, j.sv, `${j.name} is joint with ${leader.name} but shows a different score`);
  }
});
