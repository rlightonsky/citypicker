// Pulls real code out of template.html so the tests exercise what actually ships rather than a copy
// that can drift. Extraction is by text anchor, never by line number, and every miss throws — a test
// that silently stops covering anything is worse than no test at all.
const fs = require("node:fs");
const path = require("node:path");

const ROOT = path.join(__dirname, "..");
const template = fs.readFileSync(path.join(ROOT, "template.html"), "utf8");
const artifact = fs.readFileSync(path.join(ROOT, "index.html"), "utf8");

// Everything between two comment markers.
function slice(startMarker, endMarker) {
  const a = template.indexOf(startMarker);
  if (a < 0) throw new Error(`harness: start anchor missing: ${startMarker}`);
  const b = template.indexOf(endMarker, a + startMarker.length);
  if (b < 0) throw new Error(`harness: end anchor missing: ${endMarker}`);
  return template.slice(a, b);
}

// One statement, starting at `anchor`. Balances (), {} and [] and stops at the statement's end, so it
// works for `function f(){...}`, `const x=[...]` and one-line `const f=a=>...;` alike.
function grab(anchor) {
  const a = template.indexOf(anchor);
  if (a < 0) throw new Error(`harness: anchor missing: ${anchor}`);
  let paren = 0, brace = 0, bracket = 0, seen = false;
  for (let i = a; i < template.length; i++) {
    const ch = template[i];
    if (ch === "(") { paren++; seen = true; }
    else if (ch === ")") paren--;
    else if (ch === "{") { brace++; seen = true; }
    else if (ch === "}") brace--;
    else if (ch === "[") { bracket++; seen = true; }
    else if (ch === "]") bracket--;
    const balanced = paren === 0 && brace === 0 && bracket === 0;
    if (seen && balanced && (ch === "}" || ch === "]" || ch === ";")) return template.slice(a, i + 1);
    if (balanced && ch === "\n" && /;\s*$/.test(template.slice(a, i))) return template.slice(a, i);
  }
  throw new Error(`harness: could not close statement at: ${anchor}`);
}

// The data payload the browser receives, read out of the built artifact.
function payload() {
  const i = artifact.indexOf('{"cities"');
  if (i < 0) throw new Error("harness: no payload in index.html — run `python3 build.py`");
  let depth = 0;
  for (let j = i; j < artifact.length; j++) {
    if (artifact[j] === "{") depth++;
    else if (artifact[j] === "}") {
      depth--;
      if (depth === 0) return JSON.parse(artifact.slice(i, j + 1));
    }
  }
  throw new Error("harness: unbalanced payload braces");
}

const DATA = payload();

function evaluate(src, wanted, extra = "") {
  const preamble = `
    const {cities,cats,factors,defFW,defTargets,defBand,gate,defSev} = DATA;
    const factByCat = k => factors.filter(f => f.cat === k);
    let targets = structuredClone(defTargets),
        band    = structuredClone(defBand),
        gateSev = defSev,
        fw      = structuredClone(defFW),
        rulesOn = new Set();
    ${extra}
  `;
  return new Function("DATA", `${preamble}\n${src}\nreturn {${wanted.join(",")}};`)(DATA);
}

// The scoring core plus the aggregation and rule helpers that sit just past it. Assembled from named
// anchors so the 700-line render layer in between stays out.
function core() {
  const src = [
    slice("// ---- scoring ----", "// ---- dealbreakers: non-compensatory"),
    grab("const RULES=["),
    grab("const ruleFails="),
    grab("const rulesMask="),
    grab("const setRulesMask="),
    grab("function catScore("),
    grab("function baseScore("),
    grab("function contribs("),
    grab("function scoreOf("),
    grab("const ranked="),
    grab("function impWord("),
  ].join("\n");
  return evaluate(src, [
    "norm", "comfyMonths", "gateMult", "totalW", "rawTotalW", "eff", "POOL",
    "RULES", "ruleFails", "rulesMask", "setRulesMask",
    "catScore", "baseScore", "contribs", "scoreOf", "ranked", "impWord",
    "fw", "rulesOn", "band", "targets",
  ], "let comfyCacheReset = null;");
}

// Share-link encode and decode, with the module state they read.
function share() {
  const src = [
    slice("// ---- scoring ----", "// ---- dealbreakers: non-compensatory"),
    grab("const RULES=["),
    grab("const rulesMask="),
    grab("const setRulesMask="),
    grab("const b36="),
    grab("const b36m="),
    grab("const unb36="),
    grab("function stateHash("),
    grab("function parseState("),
  ].join("\n");
  return evaluate(src, ["parseState", "stateHash", "b36", "b36m", "unb36", "RULES"]);
}

// computeFW — quiz answers to the 24 weights — with a seeder mirroring what start() does.
function quiz() {
  return evaluate(grab("function computeFW("), ["computeFW", "seed", "catShares", "weights"], `
    let W = {}, gStars = {}, catAlive = {};
    const SEED = 45;
    function seed(stars, elo) {
      gStars = {}; cats.forEach(c => gStars[c.key] = stars[c.key] || 0);
      catAlive = {}; cats.forEach(c => catAlive[c.key] = (gStars[c.key] || 0) > 0);
      W = {}; factors.forEach(f => W[f.key] = catAlive[f.cat] ? SEED : 0);
      if (elo) for (const k of Object.keys(elo)) if (W[k]) W[k] += elo[k];
    }
    function catShares(nf) {
      const tot = factors.reduce((s, f) => s + nf[f.key], 0) || 1, out = {};
      cats.forEach(c => out[c.key] = 100 * factByCat(c.key).reduce((s, f) => s + nf[f.key], 0) / tot);
      return out;
    }
    const weights = () => W;
  `);
}

module.exports = { DATA, template, artifact, ROOT, slice, grab, core, share, quiz };
