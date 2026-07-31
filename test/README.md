# Tests

No dependencies. Two commands:

```sh
python3 test/test_build.py        # build integrity, scoring parity, data invariants
node --test "test/*.test.js"      # scoring, share links, quiz, rules
```

Both run on every push and pull request via `.github/workflows/tests.yml`.

## How they work

`harness.js` extracts real code out of `template.html` by **text anchor**, never by line number, and
throws if an anchor is missing. The tests therefore exercise what actually ships rather than a copy
that can drift — and if a refactor moves an anchor, the suite fails loudly instead of quietly
covering nothing.

`test_build.py` imports `build.py` directly for the Python side, and evaluates the extracted
`// ---- scoring ----` block in node for the JavaScript side, so the parity check compares the two
implementations rather than two copies of one.

## What is guarded, and why

The scoring model exists twice — Python in `build.py` for build-time verification, JavaScript in
`template.html` for the live app. They currently agree to within 1e-16 across all 2,400 ratings, and
nothing but this suite enforces that.

| Guard | The defect it prevents recurring |
|---|---|
| Reproducibility | A stale `index.html`. It is the file GitHub Pages serves, so a stale one silently ships old behaviour. |
| Scoring parity | `build.py`'s checks blessing numbers the browser never computes. |
| Ordinal spread | Reverting the three eight-value factors to a winsorised min-max, which pinned half the field to a flat 100%. |
| Gate bounds | A gate multiplier above 1 or below its floor. |
| All-weights-Off | A board where every city scores zero and the ranks are array order. |
| Share-link clamping | A hand-edited link setting a weight to 1295 and driving the gate multiplier negative. |
| Rules-mask width | Adding an eleventh dealbreaker past the two-character encoding ceiling, silently corrupting shared state. |
| Category-size neutrality | The star budget favouring categories with more factors. |
| Cross-category drift | Discarding the ~31% of quiz comparisons that span categories. |
| Podium contract | `openPodium` regaining the fallback that crowned a city the user had ruled out. |
| National factors | Country-level values drifting apart between cities in one country. |

## Adding a test

Ask for one function or invariant at a time, extract it through `harness.js` rather than copying it,
and make the failure message say what to do. Before committing, confirm the test actually fails when
the behaviour it guards is broken — a test that cannot fail is worse than no test, because it reads
like coverage.

## What is not covered

There is no browser here, so anything needing a rendered page is untested: layout, focus rings,
animation, and the accessibility behaviour that depends on real focus and history. Those still need a
human pass. `node --check` on the generated `<script>` catches syntax errors but not a removed-yet-called
function, which is why deleting live-looking code still deserves care.
