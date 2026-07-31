# CityPicker

**A single-file, interactive tool for comparing cities as places to live — and deciding where to move.**

Live: **https://rlightonsky.github.io/citypicker/**

CityPicker rates **100 cities across every inhabited continent** on 24 factors, lets you weight each one by how much *you* care about it, and re-ranks everything live as you tune it. It's built as a **comparison** tool, not an answer machine: every city stays on screen, including the ones you'd never move to, because contrast is how you find out what you actually want.

---

## Why this exists

It started as a personal decision aid — *where should I move to escape dark Nordic winters?* — but nothing about that situation is baked in any more. No assumed passport, no assumed budget, no reference cities. What's left is a general instrument that starts from neutral defaults; a personal answer is just a set of weights, and **a set of weights is just a URL you can bookmark and share.**

The city list follows the same principle, in a roughly **two-thirds / one-third** mix. Two-thirds are **realistic contenders** — established relocation magnets where people like this tool's user actually move (which is why Spain has nine cities and some countries have none: seats are earned by real optionality, not handed out one-per-flag). The other third are deliberate **contrast anchors** chosen to span the space — Delhi, Shanghai, Lagos and Doha are in there precisely because they'll rank badly for most people: a ranking only means something if you can see what it rejected. Europe is weighted most heavily (~60%) not by fiat but because, for an open newcomer, it's where the realistic contenders cluster.

### Three layers, kept separate

| Layer | What it holds | Whose is it? |
|---|---|---|
| **Data** | monthly temperatures and sunshine, dew point, €/m², safety, residency openness… | **Nationality-neutral** — measured where a public figure exists, author-estimated where one doesn't, and tagged with which it is per factor |
| **Factor definitions** | "a dark month is under 4 h of sun a day", "lower price is better" | **Near-universal** — defensible for anyone, documented here |
| **Preferences** | the 24 weights, your comfort range, your ideal winter, gate severity | **Yours alone** — never baked into the data |

That separation is the whole design. If you find a preference of mine hardcoded anywhere in the data, it's a bug.

---

## What it does

- **Rates every city 0–100% on each factor**, normalized against the whole field, so a rating is always relative to the other cities rather than an absolute judgement. For most factors "safety: 80%" means "80% of the way up the field's range"; for the three that carry only a handful of distinct values it means "better than 80% of cities" (see *Normalization*).
- **Weights are yours to set**, from *Off* to *Critical*, via sliders grouped into six categories. Move one and the ranking re-sorts instantly with a smooth reorder animation.
- **A stacked bar per city** shows how its score is built from the six categories, so you can see *why* a city ranks where it does.
- **Views:** a leaderboard, a Europe map colored by score, a "Light vs Comfort" scatter (comfortable months vs dark months), a radar comparison of up to four cities, a **head-to-head view** that shows factor by factor *why* one city outranks another under your weights, and a **household view** for deciding with a partner.
- **Per-city detail panel** led by a **live photo of the city**, with a red→green breakdown of what each city is great at and weak at, a **month-by-month climate strip** where bar height is sunshine and colour is how comfortable that month is *for you*, every factor's value with **data provenance**, and the winter-solstice daylight.
- **A "Build my priorities" game** that sets all your weights through a star budget, rankings, most/least cards, gut-checks and a seeded **hard-limits** step (dealbreakers), ending in a **podium finale** — a countdown that reveals 3rd → 2nd → 1st with confetti and a real photo of the winning city (see below).
- **A stress test** — one click runs 300 rankings with your weights jittered ±30%, then 300 more with the **underlying data wobbling too** (soft author estimates like *culture* and *outdoors access* further than measured numbers like temperature, sunshine and price, per each factor's confidence tag). Reporting both is the point: a city can hold up across nearby *weightings* and still lose its lead once the soft estimates are allowed to move — that gap tells you how much of your result rests on judgement calls rather than measurements. The panel reports both figures for your own weights, per run, rather than quoting a number here that a data edit would silently invalidate.
- **Dealbreakers** — a handful of plain-language rules ("no realistic residency path", "more than 3 dark months", "air I wouldn't want to breathe", "little English spoken"…) that *rule cities out* instead of down-weighting them. Deliberately a filter, never a score change: ruled-out cities stay visible, dimmed, with the reason and the rank they would have held — so you always see the price of your own rule. Weighted averages are compensatory by construction; this is the escape hatch for the things sunshine can't buy off.
- **"What would change your mind"** — in every city's detail panel, the smallest single slider move that would change its standing: *"Montreal is #6 now, and reaches your top 3 if fast citizenship path went from Minor to Important."* Solved exactly rather than searched: shifting one weight by δ rescales every score, but the `(T+δ)` denominator cancels when you compare two cities, so "does X beat Y?" reduces to a linear inequality in δ. Cities already in the top 3 get the inverse question — what would knock them out — and cities too far back to reach it are told how high one slider *can* take them, or plainly that they aren't close.
- **Household mode** — two people, one move. You tune your sliders and send a 🔗 Share link; they tune theirs and send one back. Paste it in to get a merged ranking (equal say each), the "easy wins" you both already agree on, and — most usefully — the cities you rank wildly differently *with the factors driving the split* ("Paris: your #35, their #2 — culture, transit, city size").
- **Shareable links** — your weights, comfort range, ideal winter and gate setting are encoded in the URL hash. This is also how a personal profile is stored: there is no other saved state. Copy the link (🔗 Share) and anyone opens CityPicker exactly as you tuned it. Still no storage, still fully offline.
- **Pinning**, dark mode (follows your OS preference), keyboard navigation, and a fully separate phone layout.
- **Accessibility:** every control is keyboard-operable, the live re-sort is announced to screen readers, and text meets WCAG AA contrast. The charts are labelled but not individually navigable — the leaderboard carries the same data as text.

---

## The scoring model

### Normalization

Most factors are **winsorized min-max normalized** across all cities into a 0–1 rating: the scale is anchored to the 5th and 95th percentiles rather than the single lowest and highest values, and anything beyond is clamped.

This matters more than it sounds. Under raw min-max, one outlier owned an entire axis — Tbilisi's cheap property defined 100% of affordability and squashed every realistic candidate into the bottom half of a heavily-weighted factor. Winsorizing means non-contenders no longer set the scale for contenders, and it's also what lets the city list safely include extremes like Dubai's heat or Delhi-grade pollution.

Three factors are **ranked instead of scaled**: dark months, residency openness and years-to-citizenship carry only eight distinct values each across the whole field, so a percentile band lands inside a pile of identical numbers rather than trimming outliers. Winsorizing them pinned half the field to a flat 100% — 51 of 100 cities on residency alone — and no slider could tell those cities apart. They now use a midrank: a city's rating is the share of the field it genuinely beats, with ties split, so "no dark months" reads as *better than 48, tied with 52* rather than as a perfect score shared with half the world. Order is preserved; the pinning is gone.

The score itself is **not a percentage**, and the leaderboard says so. It is a weighted mean of these ratings, multiplied by the freedom gate, so reaching 100 would need a city sitting at the field's best on all 24 factors at once. None does — the current best manages 66 — which is why the board shows the field average and the current best beside it rather than implying an unreachable ceiling.

Direction depends on the factor: **`high`** (more is better), **`low`** (less is better), **`target`** (closeness to *your* ideal), **`vibr`** (population, log-scaled), and **`comfy`** (see below).

### The climate model

The old model had seven climate factors. Four of them — annual sunshine, winter warmth, winter daylight and winter dryness — correlated at a mean **r = 0.63** and carried **72% of climate's weight**. They were one signal, *"is winter bright and mild?"*, counted four times, which quietly made climate dominate the whole ranking. Two temperature scalars (a January *mean* and a July *high* — not even the same statistic) stood in for an entire year, so spring, autumn and night temperatures went unmeasured.

It was rebuilt from monthly climate normals into **four factors that measure genuinely different things**:

| Factor | What it measures | Why it's separate |
|---|---|---|
| **Comfortable months** | how much of the year sits in *your* temperature range | the length and quality of the good season |
| **Few dark months** | months averaging under 4 h of sun a day | **darkness is not the same misery as cold** |
| **Winter character** | the coldest month's average daytime high vs *your* ideal | takes no side: set it cold for proper snowy winters, mild to escape them |
| **Dry summer air** | measured summer dew point | replaces a subjective 0–100 mugginess guess |

Splitting light from temperature is the central move. Helsinki's problem isn't that winter is cold — it's that **October–February are dark, and then March–June are bright but still cold**. Those are two different complaints, and the old model could not express either one cleanly. Under the new model Helsinki reads: **1.9 comfortable months, 5 dark months, coldest month −1.9 °C.**

#### How comfortable months works

You set one range — *"comfortable between 22 and 26 °C"*. Each month scores on how close its typical daytime high sits to that range; inside it scores 1, and outside it falls off linearly **over the width of the range itself**:

```
comfort(t) = 1                                if lo ≤ t ≤ hi
           = max(0, 1 − distance / (hi − lo)) otherwise
comfortable months = Σ comfort(month high)
```

That coupling is deliberate, and it's why there's no third "sensitivity" slider: **a narrow range means you're fussy and comfort drops away fast; a wide one means you're easygoing.** Two numbers, three jobs. The priorities game asks for the width directly — *pretty exact / fairly close / roughly right* — because it is a preference, not a derived quantity.

It also solves the problem that broke the previous design: you don't set winter and summer preferences separately, so a city can only score well if *both* ends of its year suit you. Continental extremes get punished from both directions without any special rule — Madrid manages just 2.6 comfortable months, cold in winter and brutal in summer. Singapore scores **0.0**: never dark, never comfortable. Widen your range to 18–30 and Singapore jumps to 10.9, which is exactly right if you happen to love heat.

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

- **Cities** — 100 rows on every inhabited continent, a mix of realistic relocation magnets and deliberate contrast anchors. Each carries coordinates, a hemisphere flag, **12 monthly average daily highs**, **12 monthly sunshine totals**, a summer dew point, price €/m², population, a freedom score, and the raw values behind every factor.
  - **Seasons are hemisphere-aware.** Ten cities are southern (Sydney, Melbourne, Auckland, Cape Town, Buenos Aires, Santiago, Rio de Janeiro, Johannesburg, Bali and Jakarta). Winter-solstice daylight flips declination by hemisphere, and the dark-season figure takes each city's own four darkest months. Get this wrong and Sydney reports a 17 °C summer and midwinter days longer than midsummer Stockholm.
- **Categories** — six groups, used only for coloring and the composition bars:
  1. **Climate**
  2. **Nature & Environment**
  3. **Everyday Quality of Life**
  4. **Cost**
  5. **Culture & Vibrancy**
  6. **Connectivity & Settling**
- **Factors** — 24 of them, each tagged with a category, a direction, a display format, and a plain-language description.

| Category | Factors |
|---|---|
| Climate | comfortable months, dark months, winter character, dry summer air |
| Nature & Environment | clean air (PM2.5), green space, outdoors access, climate resilience |
| Everyday Quality of Life | safety, healthcare, public transit, cleanliness, quiet, openness/diversity, good internet |
| Cost | property price (€/m²), cost of living, low tax burden |
| Culture & Vibrancy | culture & character, city size/vibrancy |
| Connectivity & Settling | flight connectivity, English spoken, easy residency, fast citizenship path |

The data is "good current estimates" — solid enough to rank with, not gospel. The detail panel invites correction.

---

## The "Build my priorities" game

Setting 26 sliders by hand is a wall of decisions. The game sets them *for* you through ~14 quick, playful choices, then drops you back on the sliders with everything filled in and ready to nudge.

### Rounds

1. **Star budget** — you get 10 stars for 6 categories (max 4 each). Spending them is a forced tradeoff: you can't say "everything matters," and a category left at zero is dropped entirely. The stars seed the cross-category scale. (This replaced an earlier keep-or-toss swipe round, which had no opportunity cost — everyone kept everything, yielding near-zero signal.)
2. **Triad ranks** — drag three factors into order of importance (a dependency-free sortable that works with mouse, touch and arrow keys), drawn from your highest-star categories.
3. **Most & least cards** (MaxDiff) — from four factors spanning different categories, tap the most and least important. One card yields five pairwise comparisons, so coverage grows fast.
4. **Factor duels** — head-to-heads chosen adaptively to target the closest calls, preferring pairs that *actually trade off in the data* (ratings negatively correlated across cities — sunshine vs. affordability, not clean-air vs. quiet).
5. **City gut-checks** — "Helsinki or Tokyo?" (see how these are used below).
6. **Perfect-day sliders** — drag to what winter should *be* (proper snow through to no winter at all — the question takes no side) and to your idea of a perfect warm day, then say how close a day has to be to count. Together those set your comfort range and how fast comfort falls away outside it.
7. **Freedom question** — sets the civil-liberties gate severity.
8. **Hard limits** — the last step before the reveal offers two-to-four **dealbreakers**, *seeded from the weights you just built* (cared about clean air → the "air I wouldn't want to breathe" rule is offered first), because a dealbreaker only makes sense on a dimension you already care about. Opt-in — nothing is pre-armed, so "keep every city visible" stays the default — and the reveal then crowns your winner *among the cities that pass*, so the podium can't hand you a city you'd veto on sight. It also teaches the feature at its most legible moment: right before you see the answer. A speech bubble reminds you the list stays editable afterwards.

The game opens on a **slowly scrolling wall of real city photos** — the whole world of options drifting past behind the text. Colour tiles (each city's strongest-category hue) show instantly; photos fade in as Wikimedia resolves them, reusing the same cache as the detail panel and podium, and each column repeats its sequence so the scroll loops seamlessly.

Then the **podium finale**: your weights are applied, the leaderboard re-ranks, and the top-3 countdown reveals 3rd → 2nd → 1st — confetti, a real photo of your winner, a compact "what I learned about you" profile, and an honesty cue naming any category you barely tested (its sliders sit at seed values). Closing the podium lands you on the re-ranked leaderboard, where a one-time coach nudge points at the three things that make the ranking yours — tap a city, move a slider, set a dealbreaker — and vanishes the moment you do any of them.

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

## City photos (detail panel & podium)

Two places show a **real photo of the city**: the top of the per-city detail panel (click any city), and the podium winner card. Both pull from the same live Wikimedia fetch and the same in-memory cache — so viewing a city's photo warms it for the podium and vice versa, and no city is ever fetched twice.

Photos are fetched live rather than baked into the file (embedding 100 photos would balloon it into the megabytes). Getting a crisp, hotlinkable image took care:

- Wikipedia's page-summary API gives a small (~330px) lead image and the file name.
- Arbitrary on-demand thumbnail resizes are **blocked** for hotlinking, so upscaling the small URL 404s.
- The fix uses the **Wikimedia Action API** (`iiurlwidth`) to request a server-generated ~1000px thumbnail, which *is* hotlinkable. If that fails it falls back to the small image, then to a clean gradient card with a placeholder — it never looks broken.
- Each photo carries a small "Wikimedia" attribution link back to the source article.

Photos are the **only** part of the app that touches the network, and they never block anything: the panel and podium render immediately, the image drops in when it arrives (a spinner holds its place), and offline you simply get the gradient fallback. The detail photo is loaded once per city and left untouched while you drag sliders, so re-ranking never re-fetches or flickers it.

---

## Architecture

CityPicker ships as **one self-contained `index.html`** — all CSS and JavaScript inline, no build step at runtime, no CDN, no frameworks, no `localStorage`. It loads instantly and (photos aside) works with no network at all. That constraint is a feature: the whole thing is one portable file you can email, host anywhere, or open from disk.

The hosted file is **generated**, not hand-edited. The source of truth is a small Python toolchain:

| File | Role |
|---|---|
| `build.py` | Holds all city/factor/category data (including per-month sunshine and per-factor provenance) and the scoring logic. Reads `template.html`, injects the data as JSON in place of a `/*DATA*/` token, and writes `index.html`. Also prints a default ranking and runs sanity checks. |
| `template.html` | The entire app — markup, styles, and all interaction/scoring/rendering JS. The line `const DATA=/*DATA*/;` is where the data is spliced in. |
| `gen_map.js` | One-off generator that projects Natural Earth country borders into `mappaths.json`, the SVG path strings used by the Europe map, so the map needs no runtime geo library. |
| `mappaths.json` | The generated map paths consumed by `build.py`. |
| `index.html` | The generated, deployable artifact. **Don't edit by hand** — regenerate it. |

So the model (`build.py`) and the presentation (`template.html`) are cleanly separated, and the shipped file has zero dependencies.

### Rendering notes

- The leaderboard uses a **FLIP** technique for the reorder animation and a green/red pulse on rank changes.
- The map and scatter use a greedy label-placement pass to avoid overlapping city labels.
- Colors come from a categorical palette that swaps cleanly between light and dark themes. Text pairs meet WCAG AA (4.5:1); the category hues are chosen to stay distinguishable rather than to carry text.
- The desktop three-column layout is untouched by the mobile work; the entire phone layout lives inside a `@media (max-width: 760px)` block with a slide-in weights drawer.
- The phone layout is verified at 375×812, 375×667 and 360×740: zero horizontal overflow on every surface, every control ≥40 px tall, and the tab strip is one horizontally-scrollable row (masked at the right edge to signal there's more). Reset moves out of the cramped header into the weights drawer, and the podium overlay scrolls rather than clipping on short screens.

---

## Design decisions & rationale

- **Flat weights, not nested.** An earlier design weighted categories *and* factors within them, which forced unrelated things to compete for a category's fixed budget (culture vs. airport, say). Going flat removed that artificial tension — every factor is independent.
- **Words, not percentages.** Importance shows as *Off / Minor / Nice to have / Important / Very important / Critical*, not numbers. Visible percentages made the tool feel like a math problem and implied false precision. Words keep it about preference.
- **Freedom as a gate, not a slider.** It's non-compensatory: a serious failure should tank a city outright, and passing shouldn't be a reward. A multiplier captures that; a weighted factor can't.
- **The "Singapore problem."** Singapore once ranked near the top, which felt wrong. The diagnosis was a *streetlight effect*: the model only measured easily-measured things Singapore maxes out. Three fixes — a humidity factor (now a measured dew point), reframing culture as **culture & character**, and the **freedom gate**. It now sits near the bottom, and the comfortable-months factor independently confirms the verdict: **0.0 comfortable months** at the default range.
- **Keep every city visible.** It's a comparison tool. Filtering cities out defeats the purpose of seeing where you'd stand.
- **Light and temperature are different axes.** The single most important change to the model. Helsinki is not hard to live in because it's cold — plenty of people like a real winter — it's hard because it's *dark*, and dark for longer than the cold lasts. Any model that folds those into one "winter" number can't say that.
- **The tool takes no side on winter.** Wanting a snowy winter and wanting to escape one are both legitimate; winter character is a target you set, with a low default weight, not a direction the model assumes.
- **Cities are chosen for contrast, not for winning.** Adding only plausible winners would make the leaderboard agree with itself. Dubai, Cairo and Bangkok earn their place by being clearly wrong for most people.
- **Dealbreakers are a filter, not a penalty.** The civil-liberties gate multiplies scores; dealbreakers deliberately don't. Keeping the score honest is what lets a struck-out row say "was #1 · 68.6" — the cost of a rule should be visible, not silently absorbed into the arithmetic.
- **No personal constants.** The €700k budget became a plain €/m² price; the passport-specific visa score became a nationality-neutral "easy residency" score; the REF cities were removed entirely — pin your own.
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
