const { test } = require("node:test");
const assert = require("node:assert/strict");
const { DATA, share } = require("./harness.js");

const { parseState, stateHash, b36m, RULES } = share();
const F = DATA.factors;

test("a freshly written hash round-trips", () => {
  const st = parseState("#" + stateHash());
  assert.ok(st, "the app's own hash must parse");
  for (const f of F) assert.equal(st.fw[f.key], DATA.defFW[f.key], `${f.key} did not survive the round trip`);
  assert.equal(st.band.lo, DATA.defBand.lo);
  assert.equal(st.band.hi, DATA.defBand.hi);
  assert.equal(st.gateSev, DATA.defSev);
});

test("a hostile hash cannot push a weight past 100", () => {
  const hostile = "#p2=" + "z".repeat(F.length * 2) + ".zz.zz.zz.zz.zz";
  const st = parseState(hostile);
  assert.ok(st, "the hostile link should still parse, just clamped");
  for (const f of F) {
    assert.ok(st.fw[f.key] <= 100, `${f.key} decoded to ${st.fw[f.key]}`);
    assert.ok(st.fw[f.key] >= 0, `${f.key} decoded negative`);
  }
  assert.ok(st.gateSev <= 100 && st.gateSev >= 0, `gate severity decoded to ${st.gateSev}`);
});

test("a hostile hash cannot drive the gate multiplier negative", () => {
  const hostile = "#p2=" + "z".repeat(F.length * 2) + ".zz.zz.zz.zz.zz";
  const st = parseState(hostile);
  const floor = 1 - (st.gateSev / 100) * 0.85;
  assert.ok(floor >= 0, `severity ${st.gateSev} produces a negative gate floor of ${floor}`);
});

test("the comfort band always decodes ordered and in range", () => {
  for (const tail of [".zz.zz.zz.zz", ".00.00.00.00", ".zz.00.zz.00", ".00.zz.00.zz"]) {
    const st = parseState("#p2=" + "0".repeat(F.length * 2) + tail);
    if (!st) continue;
    assert.ok(st.band.hi > st.band.lo, `band ${JSON.stringify(st.band)} is not ordered`);
    assert.ok(st.band.lo >= 0 && st.band.hi <= 100, `band ${JSON.stringify(st.band)} out of range`);
  }
});

test("the rules mask is limited to bits the RULES table defines", () => {
  const valid = RULES.reduce((a, r) => a | r.bit, 0);
  const st = parseState("#p2=" + "0".repeat(F.length * 2) + ".00.00.00.00.zz");
  assert.ok(st, "hash with a maximal rules field should parse");
  assert.equal(st.rules & ~valid, 0, `mask ${st.rules} contains bits outside ${valid}`);
});

test("the rules field is wide enough for the rules that exist", () => {
  const maxMask = RULES.reduce((a, r) => a | r.bit, 0);
  const encoded = b36m(maxMask);
  assert.equal(encoded.length, 2, "the mask must still fit the 2-character field");
  assert.equal(parseInt(encoded, 36), maxMask, `mask ${maxMask} does not survive encoding — a rule was added past the ceiling`);
});

test("a link from an older factor count is rejected rather than misread", () => {
  const short = "#p2=" + "0".repeat((F.length - 1) * 2) + ".00.00.00.00";
  assert.equal(parseState(short), null, "a wrong-length payload must fail closed, not decode shifted");
});

test("junk input returns null instead of throwing", () => {
  for (const junk of ["", "#", "#p2=", "nonsense", "#p1=abc", "#p2=!!!.00.00.00.00", null, undefined]) {
    assert.doesNotThrow(() => parseState(junk), `threw on ${JSON.stringify(junk)}`);
  }
});
