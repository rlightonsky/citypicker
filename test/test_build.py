#!/usr/bin/env python3
"""Build-side tests: the artifact must be reproducible, and the two scoring implementations must agree.

Run with:  python3 test/test_build.py

These are the two invariants that make everything else safe. Reproducibility is what lets you trust
the committed index.html, and parity is what stops build.py's checks blessing numbers the browser
never computes. Both are cheap; neither is checked anywhere else.
"""
import importlib.util
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FAILS = []


def check(name, ok, detail=""):
    print(f"  {'PASS' if ok else 'FAIL'}  {name}" + (f"  — {detail}" if detail and not ok else ""))
    if not ok:
        FAILS.append(name)


def load_build(directory):
    """Import build.py from `directory` with its stdout swallowed."""
    spec = importlib.util.spec_from_file_location("cp_build", os.path.join(directory, "build.py"))
    mod = importlib.util.module_from_spec(spec)
    cwd, out = os.getcwd(), sys.stdout
    os.chdir(directory)
    sys.stdout = io.StringIO()
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.stdout = out
        os.chdir(cwd)
    return mod


def payload_from(path):
    s = open(path).read()
    i = s.index('{"cities"')
    depth = 0
    for j in range(i, len(s)):
        if s[j] == "{":
            depth += 1
        elif s[j] == "}":
            depth -= 1
            if depth == 0:
                return json.loads(s[i:j + 1])
    raise AssertionError("unbalanced payload braces")


def sandbox():
    d = tempfile.mkdtemp()
    for f in ("build.py", "template.html", "mappaths.json"):
        shutil.copy(os.path.join(ROOT, f), d)
    return d


print("build integrity")

# ---- reproducibility ----
d = sandbox()
r = subprocess.run([sys.executable, "build.py"], cwd=d, capture_output=True, text=True)
check("a clean build succeeds", r.returncode == 0, r.stderr[-400:])
built, committed = os.path.join(d, "index.html"), os.path.join(ROOT, "index.html")
same = os.path.exists(built) and open(built, "rb").read() == open(committed, "rb").read()
check("the committed index.html is byte-identical to a fresh build", same,
      "index.html is stale — run python3 build.py and commit the result")
shutil.rmtree(d)

# ---- the build must refuse bad data ----
def mutate(fn, label):
    d = sandbox()
    fn(d)
    r = subprocess.run([sys.executable, "build.py"], cwd=d, capture_output=True, text=True)
    wrote = os.path.exists(os.path.join(d, "index.html"))
    check(f"the build rejects {label}", r.returncode != 0 and not wrote,
          f"exit={r.returncode} wrote_artifact={wrote}")
    shutil.rmtree(d)


def _sub(d, fname, a, b):
    p = os.path.join(d, fname)
    s = open(p).read()
    assert a in s, f"fixture anchor missing in {fname}: {a}"
    open(p, "w").write(s.replace(a, b, 1))


def _short_row(d):
    p = os.path.join(d, "build.py")
    s = open(p).read()
    cols = [c.strip().strip('"') for c in re.search(r"COLS = \[(.*?)\]", s, re.S).group(1).replace("\n", "").split(",") if c.strip()]
    done = []

    def once(m):
        if done:
            return m.group(0)
        body = m.group(1)
        if not body.startswith('"'):
            return m.group(0)
        try:
            vals = json.loads("[" + body + "]")
        except Exception:
            return m.group(0)
        if len(vals) != len(cols):
            return m.group(0)
        done.append(1)
        return "[" + json.dumps(vals[:-1], separators=(",", ":"))[1:-1] + "],"

    open(p, "w").write(re.sub(r"^\[(.+)\],$", once, s, flags=re.M))


mutate(_short_row, "a row with a missing value")
mutate(lambda d: _sub(d, "build.py", '["London","United Kingdom"', '["Helsinki","United Kingdom"'), "a duplicate city name")
mutate(lambda d: _sub(d, "template.html", "/*DATA*/", ""), "a template with no injection token")


# ---- python / javascript parity ----
print("\nscoring parity")
mod = load_build(ROOT)
py = {c["name"]: {f["key"]: mod.normf(f, c, mod.DEFAULT_TARGETS) for f in mod.FACTORS} for c in mod.cities}

d = tempfile.mkdtemp()
tpl = open(os.path.join(ROOT, "template.html")).read()
block = tpl[tpl.index("// ---- scoring ----"):tpl.index("// ---- dealbreakers: non-compensatory")]
data = json.dumps(payload_from(os.path.join(ROOT, "index.html")))
open(os.path.join(d, "j.js"), "w").write(f"""
const DATA={data};
const {{cities,factors,defTargets,defBand,defSev,gate}}=DATA;
let targets=structuredClone(defTargets),band=structuredClone(defBand),gateSev=defSev;
{block}
const out={{}};
cities.forEach(c=>{{out[c.name]={{}};factors.forEach(f=>out[c.name][f.key]=norm(f,c));}});
require('fs').writeFileSync(process.argv[2],JSON.stringify(out));
""")
r = subprocess.run(["node", "j.js", os.path.join(d, "js.json")], cwd=d, capture_output=True, text=True)
if r.returncode != 0:
    check("the javascript scoring block runs", False, r.stderr[-400:])
else:
    js = json.load(open(os.path.join(d, "js.json")))
    worst, where, n = 0.0, None, 0
    for city in py:
        for k in py[city]:
            n += 1
            diff = abs(py[city][k] - js[city][k])
            if diff > worst:
                worst, where = diff, (city, k)
    check(f"all {n} ratings agree between build.py and template.html", worst < 1e-9,
          f"max difference {worst:.3e} at {where} — the two implementations have diverged")
shutil.rmtree(d)

# ---- stylesheet integrity ----
# A CSS value with an unclosed paren does not fail loudly: the parser keeps swallowing input
# looking for the ")", eats the rule's own "}", and silently discards EVERY rule after it. A
# color-mix fallback shipped as "background:var(--surface;background:color-mix(...)" once killed
# 233 of 393 rules from #gatebox onward, which unstyled the whole quiz overlay — it rendered inline
# at the bottom of the page instead of full-screen, so the quiz button looked dead.
print("\nstylesheet integrity")
built = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
css = re.search(r"<style>(.*?)</style>", built, re.S).group(1)
nocomment = re.sub(r"/\*.*?\*/", "", css, flags=re.S)

unbalanced = [ln.strip()[:80] for ln in nocomment.split("\n") if ln.count("(") != ln.count(")")]
check("every css line has balanced parentheses", not unbalanced,
      f"{len(unbalanced)} unbalanced: " + " | ".join(unbalanced[:3]))
check("css braces balance", nocomment.count("{") == nocomment.count("}"),
      f"{nocomment.count('{')} open vs {nocomment.count('}')} close")

# Count top-level rules the way a parser would, then assert the ones that live at the very end of
# the sheet are reachable. A truncating parse error shows up here as a missing tail selector.
depth, rules, i = 0, 0, 0
while i < len(nocomment):
    ch = nocomment[i]
    if ch == "{":
        if depth == 0:
            rules += 1
        depth += 1
    elif ch == "}":
        depth -= 1
    i += 1
check("the stylesheet has no stray nesting", depth == 0, f"ended at depth {depth}")
# Text presence only — these cannot detect a truncating parse error, because the source still
# contains the selector while the browser has thrown the rule away. The balance checks above are
# what guarantee these are actually reachable; this guards plain deletion.
for sel in ("#game{", "body.game-on #game{", ".pod-stage{", ".plinth{"):
    check(f"rule {sel[:-1]!r} still exists in the source", sel in css)
print(f"  ({rules} top-level rules)")

# ---- data invariants that are not build-time assertions ----
print("\ndata invariants")
national = ("free", "visa", "cit")
by_country = {}
for c in mod.cities:
    by_country.setdefault(c["country"], []).append(c)
bad = [f"{f} varies within {country}" for country, group in by_country.items()
       for f in national if len({c[f] for c in group}) > 1]
check("factors that are national by definition are constant within a country", not bad, "; ".join(bad))

check("every city has 12 monthly sunshine and 12 monthly high values",
      all(len(c["months"]) == 12 and len(c["tmax"]) == 12 for c in mod.cities))
check("city names are unique", len({c["name"] for c in mod.cities}) == len(mod.cities))
check("the ordinal factors are flagged in the payload",
      sorted(f["key"] for f in mod.FACTORS if f.get("ord")) == ["cit", "gloom", "visa"])

print()
if FAILS:
    print(f"FAILED: {len(FAILS)} check(s) — " + "; ".join(FAILS))
    sys.exit(1)
print("all build checks passed")
