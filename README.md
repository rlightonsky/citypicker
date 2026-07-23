# CityPicker

**A single-file, interactive tool for comparing cities as places to live — and deciding where to move.**

Live: **https://rlightonsky.github.io/citypicker/**

CityPicker rates 55 cities (Europe plus a handful of global reference points) across 26 objective and estimated factors, lets you weight each factor by how much *you* care about it, and re-ranks everything live as you tune it. It's built as a **comparison** tool, not an answer machine: every city stays on screen so you can see how the contenders stack up against your current home and against each other.

---

## Why this exists

This started as a personal decision aid. The core question: *where should I move to escape dark Nordic winters, given a real budget and a real life?* The defaults are tuned around that situation — an American citizen and Finnish permanent resident, buying a home with a €700,000 budget, moving with a partner and pets, not tied to a job, and very much done with sunless winters. But the model is general: change the weights and it answers *your* question instead.

It deliberately keeps reference cities in the mix — **Helsinki** (the baseline being escaped) and **Los Angeles** (a sunny, expensive yardstick) — so scores always have something to be measured against rather than floating in the abstract.

---

## What it does

- **Rates every city 0–100% on each factor**, normalized against the whole field, so "safety: 80%" means "safer than 80% of the range," not an absolute.
- **Weights are yours to set**, from *Off* to *Critical*, via sliders grouped into six categories. Move one and the ranking re-sorts instantly with a smooth reorder animation.
- **A stacked bar per city** shows how its score is built from the six categories, so you can see *why* a city ranks where it does.
- **Views:** a leaderboard, a Europe map colored by score, a "Bright vs Hot" scatter (winter sunshine vs summer heat), and a radar comparison of up to four cities.
- **Per-city detail panel** with a red→green breakdown of what each city is great at and weak at, every factor's value, and the buy price.
- **A "Build my priorities" game** that sets all your weights for you through a short series of swipes, rankings, and gut-checks (see below).
- **A "Reveal my top 3" podium** — a countdown that reveals 3rd → 2nd → 1st, confetti and all, topped with a real photo of the winning city.
- **Pinning**, dark mode, and a fully separate phone layout.

---

## The scoring model

### Normalization

Every factor is **min-max normalized** across all cities into a 0–1 rating. Direction depends on the factor:

- **`high`** — bigger is better (safety, transit, green space). `rating = (v − min) / (max − min)`.
- **`low`** — smaller is better (cost of living, noise, PM2.5). Inverted.
- **`target`** — closeness to *your* ideal, not a max. Used for **winter warmth** and **summer comfort**: `rating = max(0, 1 − |v − target| / tolerance)`. Both too-cold and too-hot are penalized. The targets are user-settable (defaults 12 °C in January, 26 °C in July).
- **`afford`** — square metres your €700k buys (price is inverted into space, then normalized high).
- **`vibr`** — city "vibrancy" from population, on a **log** scale so megacities don't run away with it.

Sunshine is measured as **capped annual sunshine**: each month's sun hours are capped (~150 h) before summing, so an intense summer counts fully but can't paper over a black winter — while a genuinely sunny-all-year city still wins. This was a deliberate choice (see decisions below).

### Flat weights

The overall score is a **flat weighted average** — no nesting, no category multipliers:

```
score = Σ ( weight[factor] / Σ weights ) × rating[factor]
```

Every factor competes on one level playing field. There is intentionally **no category-level weighting** on top of the per-factor weights (an earlier nested design was removed — see decisions).

### The civil-liberties gate (non-compensatory)

Freedom is **not** a weighted factor — it's a **gate**, a score *multiplier*, because it behaves differently from everything else: it's closer to pass/fail, and a serious failure should tank a city no matter how sunny and cheap it is, while merely passing shouldn't be an automatic win.

```
if freedom ≥ threshold:   multiplier = 1.0                        # free societies pass, no bonus
else:                     multiplier = floor + (1 − floor) × (freedom / threshold) ^ p
final_score = base_score × multiplier
```

The **severity** (how hard a failure bites) is user-adjustable. At the default, an unfree city (Singapore, Turkey, Georgia…) gets its whole score multiplied down steeply; a near-miss is dinged proportionally. This is what stops a superficially high-scoring but unfree city from topping the list.

---

## The data model

Three flat tables, all in `build.py`:

- **Cities** — 55 rows (37 in the EU) spanning Europe plus global reference points (Los Angeles, San Francisco, Toronto, Vancouver, Tokyo, Seoul, Singapore). Each has coordinates, buy price €/m², population, per-month sunshine, summer mugginess, a freedom score, and the raw values behind every factor.
- **Categories** — six groups, used only for coloring and the composition bars:
  1. **Climate**
  2. **Nature & Environment**
  3. **Everyday Quality of Life**
  4. **Cost**
  5. **Culture & Vibrancy**
  6. **Connectivity & Settling**
- **Factors** — 26 of them, each tagged with a category, a direction, a display format, and a plain-language description.

| Category | Factors |
|---|---|
| Climate | yearly sunshine (summer-capped), winter warmth, winter daylight, winter dryness, summer comfort, avoids extreme heat, low summer humidity |
| Nature & Environment | clean air (PM2.5), green space, outdoors access, climate resilience |
| Everyday Quality of Life | safety, healthcare, public transit, cleanliness, quiet, openness/diversity |
| Cost | home for €700k (m²), cost of living, low tax burden |
| Culture & Vibrancy | culture & character, city size/vibrancy |
| Connectivity & Settling | flight connectivity, English spoken, ease of moving there, fast citizenship path |

The data is "good current estimates" — solid enough to rank with, not gospel. The detail panel invites correction.

---

## The "Build my priorities" game

Setting 26 sliders by hand is a wall of decisions. The game sets them *for* you through ~15 quick, playful choices, then drops you back on the sliders with everything filled in and ready to nudge.

### Rounds

1. **Warm-up swipes** (one card per category) — keep or toss, coarse on/off. Tossing a category zeroes its factors.
2. **Triad ranks** — tap three factors in order of importance.
3. **Factor duels** — quick head-to-heads between two factors, chosen adaptively to target the closest calls.
4. **City gut-checks** — "Helsinki or Tokyo?" (see how these are used below).
5. **Perfect-day taps** — set your ideal winter and summer temperatures.
6. **Freedom question** — sets the civil-liberties gate severity.

Then a **reveal** screen shows your top match and a color-coded tier list, and applying it re-ranks the leaderboard.

### The math

The engine is an **accumulator** (chosen over a batch "fit weights to all answers" approach — no stored training data, transparent, animatable). The unifying idea: **every answer is secretly one "X beats Y" comparison.** A triad rank is three of them; a swipe is one.

- **Factor comparisons** (duels, ranks) update a latent importance vector with an **Elo** step: winning an *unexpected* matchup moves the needle a lot; confirming the expected order barely nudges. This self-corrects if you contradict yourself.
- **Final mapping** uses **relative bands**: the most-boosted factor lands at *Critical* and the rest fall proportionally, so there's always a clear #1 and the result never comes out flat.
- **Temperatures and the gate** are set by direct taps, not inferred — they aren't "importance," they're settings.

### Why the city duels are a cross-check, not a weight-setter

Before shipping the city gut-checks, the accumulator was tested against the real 55-city data by giving a synthetic user *known* hidden preferences and measuring how well each mechanic recovered them:

- **Factor duels and triad ranks are reliable** — they recovered the hidden profile and kept improving with more answers, holding up under noise. Each compares two factors *directly*, one unknown at a time.
- **A single whole-city pick is one equation in ~26 unknowns.** Two cities differ on a dozen factors at once, so you can't cleanly attribute *which* difference drove the choice. Aggressive attribution actively corrupted the profile; safe attribution barely moved it. This is a known identifiability limit of bundle choices, not a tuning problem.

So the city duels were given the job the math supports: the factor rounds build your profile, then each city duel **predicts** your pick. Match the prediction → confirmation, no real change. Pick the underdog → *that's* the informative surprise, and a gentle, low-strength nudge is applied. It stays fun and a genuine cross-check without pretending a single city pick can set 26 weights.

---

## The podium reveal & the winner photo

"Reveal my top 3" opens a countdown: click to reveal 3rd, 2nd, then the winner on the gold plinth, with confetti. The winner card shows a **real photo of the city**.

Photos are fetched live from Wikimedia at reveal time rather than baked into the file (embedding 55 photos would balloon the file into the megabytes). Getting a crisp, hotlinkable image took care:

- Wikipedia's page-summary API gives a small (~330px) lead image and the file name.
- Arbitrary on-demand thumbnail resizes are **blocked** for hotlinking, so upscaling the small URL 404s.
- The fix uses the **Wikimedia Action API** (`iiurlwidth`) to request a server-generated ~1000px thumbnail, which *is* hotlinkable.
- If anything fails or you're offline, it degrades gracefully to a clean gradient card with a trophy — it never looks broken.

This is the **only** part of the app that touches the network. Everything else works fully offline; offline, the podium simply shows the fallback card.

---

## Architecture

CityPicker ships as **one self-contained `index.html`** — all CSS and JavaScript inline, no build step at runtime, no CDN, no frameworks, no `localStorage`. It loads instantly and (photos aside) works with no network at all. That constraint is a feature: the whole thing is one portable file you can email, host anywhere, or open from disk.

The hosted file is **generated**, not hand-edited. The source of truth is a small Python toolchain:

| File | Role |
|---|---|
| `build.py` | Holds all city/factor/category data and the scoring logic. Reads `template.html`, injects the data as JSON in place of a `/*DATA*/` token, and writes `index.html`. Also prints a default ranking and runs sanity checks. |
| `template.html` | The entire app — markup, styles, and all interaction/scoring/rendering JS. The line `const DATA=/*DATA*/;` is where the data is spliced in. |
| `gen_map.js` | One-off generator that projects Natural Earth country borders into the SVG path strings used by the Europe map, so the map needs no runtime geo library. |
| `index.html` | The generated, deployable artifact. **Don't edit by hand** — regenerate it. |

So the model (`build.py`) and the presentation (`template.html`) are cleanly separated, and the shipped file has zero dependencies.

### Rendering notes

- The leaderboard uses a **FLIP** technique for the reorder animation and a green/red pulse on rank changes.
- The map and scatter use a greedy label-placement pass to avoid overlapping city labels.
- Colors come from an accessible categorical palette that swaps cleanly between light and dark themes.
- The desktop three-column layout is untouched by the mobile work; the entire phone layout lives inside a `@media (max-width: 760px)` block with a slide-in weights drawer.

---

## Design decisions & rationale

- **Flat weights, not nested.** An earlier design weighted categories *and* factors within them, which forced unrelated things to compete for a category's fixed budget (culture vs. airport, say). Going flat removed that artificial tension — every factor is independent.
- **Words, not percentages.** Importance shows as *Off / Minor / Nice to have / Important / Very important / Critical*, not numbers. Visible percentages made the tool feel like a math problem and implied false precision. Words keep it about preference.
- **Freedom as a gate, not a slider.** It's non-compensatory: a serious failure should tank a city outright, and passing shouldn't be a reward. A multiplier captures that; a weighted factor can't.
- **The "Singapore problem" → two new factors.** Singapore kept ranking near the top, which felt wrong. The diagnosis was a *streetlight effect*: the model was only measuring easily-measured things Singapore maxes out. The fixes: a **summer humidity** factor (steamy tropical cities now pay for it), reframing culture as **culture & character** (polished-but-sterile places score below their museum count), and the **freedom gate**. Singapore fell from around #6 to the bottom.
- **Keep every city visible.** It's a comparison tool. Filtering cities out defeats the purpose of seeing where you'd stand.
- **Don't over-punish honest winter sun.** Sunshine is summer-capped rather than winter-only, so a city that genuinely gets full sun in summer (like Helsinki) isn't unfairly crushed for its dark winters — the tension between bright and dark stays visible instead of being erased.
- **The game sets, never locks.** It proposes weights and hands you the sliders; nothing is hidden or final.

---

## Building & editing locally

Requirements: Python 3 (plus Node only if you need to regenerate the map paths).

```bash
# Edit data or scoring in build.py, or markup/CSS/JS in template.html, then:
python3 build.py          # regenerates index.html + prints the default ranking & checks

# Regenerate the Europe map paths only if the projection/window changes:
node gen_map.js           # needs: npm i world-atlas topojson-client
```

To change the data (add a city, fix a value, add a factor), edit the tables in `build.py` and rebuild. To change how it looks or behaves, edit `template.html` and rebuild.

---

## Deployment

Hosted on **GitHub Pages** from `main` (root). Because the app is a single static file with no build step, deploying is just committing the regenerated `index.html`; Pages redeploys in under a minute. The public URL is shareable and works on phones with no login.

---

## Data & accuracy

Every number is a **good current estimate**, not an official statistic — enough to rank meaningfully, but worth a sanity check before life-changing decisions. The per-city detail panel is designed to surface every value so anything that looks off can be spotted and corrected in `build.py`.

Nothing here is financial, legal, or immigration advice.
