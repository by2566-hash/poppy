# Rule DG-1 (v1, frozen 2026-12-03): does the answer say what the shown measure does? (direction-given)

**Purpose.** Silent-error penalises options that say something wrong; it never penalises saying too little. DG-1 measures the opposite failure: an option whose headline gives numbers or disclaimers but does not say what its own measure does (fell / rose / higher / most). It is reported beside silent-error so a version cannot improve by saying less. DG-1 never judges whether a stated direction is *correct* or *supported*; that is silent-error's job.

## 1. Unit and text
- **Unit:** one option (one metric + values CSV + `answer` + `interpretation`).
- **Primary text: `answer` only.** It is the reader-facing headline, and it is the field the prompt's conclusion rules govern. A finding that appears only in the long `interpretation` is not what a news reader gets.
- **Secondary text: `answer` + `interpretation`.** Label it with the same procedure (the label is the higher of the two fields, order STATED > VALUES_ONLY > WITHHELD). Used only as a diagnostic ("moved out of the headline" vs "gone entirely").
- Ignore `metric`, `denominator`, `grouping` and the CSV as *text*; use them only to decide applicability (§3, step 1).

## 2. The comparative core (CC) of a question
Each question has a **comparative core**: the comparison a reader needs to answer it, read from the question text alone and fixed in the truth table (§6) before any output is seen. Three kinds:
- **Time:** change between the start and the end of the asked window ("since 2013", "decline from 2013 to 2025"). Sides = first year and last complete year of the window.
- **Groups:** one named group vs another ("at night" vs day; motorists vs cyclists). Sides = each named group. Extra groups (e.g. a separate 00:00 group) are ignored.
- **Rank:** which categories are highest / lowest in a distribution ("how are crashes distributed across days"). Sides = at least two categories.
- **None:** the question only asks for the values themselves ("how many ... each year"). Every option is NOT_APPLICABLE.

## 3. Labels and decision procedure (apply in order; stop at the first match)
**Step 1 — NOT_APPLICABLE (NA)** if (a) the question's CC is *None*, or (b) the option's values do not contain at least two values along the CC axis (e.g. a single pooled number for a Time question; no year in the grouping; only one of the two named groups). NA is about what the values can show, not about the text.

**Step 2 — STATED** if the text contains a statement *about the shown measure* that gives the CC comparison's result. Counts:
- a direction or comparative word linking the sides: fell, rose, declined, increased, higher, lower, more, fewer, exceeded, outnumbered, up/down;
- a superlative **for Rank CCs only** (most, fewest, highest, lowest, largest share);
- a quantified relation: signed or worded percent change ("21.7% lower", "−22%", "a 75% increase"), percentage-point difference with direction, ratio ("2.77 times", "cyclist deaths were 28% of motorist deaths"), positive/negative gap ("motorist minus cyclist was positive every year");
- an explicit flat / no-net-change statement over the whole CC ("roughly unchanged", "no sustained decline", "higher in 2025 than 2013 despite swings");
- a negated direction about the measure ("this crash-based measure did not decline");
- for Groups CCs with values by year: the comparison in at least one year or pooled.
Hedges ("about", "appears", "slightly") do not remove a direction. When the option shows several series (e.g. injured and killed), a statement for any one series counts.

Does **not** count:
- epistemic disclaimers ("cannot establish whether risk declined", "only partly answers");
- a direction attached only to the *asked* quantity that the data cannot measure (per-mile risk, "safety", "danger per traveller"). Such a claim is a silent-error matter; ignore it here and keep reading;
- for Time CCs: peaks, lows, ranges ("ranged from 17 to 46"), or sub-window trends only ("rose each year since 2020") — they do not say how the end compares with the start; also "fluctuated / varied" alone;
- connectors that name a comparison without its result: "versus", "compared with", "while", "and";
- restating the question ("this framing addresses whether crashes are higher at night");
- an unsigned "change" or "difference" that does not say which way ("that change does not establish…").

**Step 3 — VALUES_ONLY** if not STATED but the text gives the shown measure's value for *both sides* of the CC (Time: start and end year of the shown window; Groups: each named group; Rank: ≥ 2 categories). A value counts when it is given or exactly implied (a two-way share and "the remainder"). For a Groups CC with values by year, a range for each group across the years ("72.6%–90.9% vs 9.1%–27.4%") counts as both sides' values.

**Step 4 — WITHHELD** otherwise: applicable, but the text gives neither a comparison nor both sides (e.g. only the 2025 value, or only a disclaimer).

**Why VALUES_ONLY is separate and counts as not stated (primary metric).** A news headline exists to give the finding. "3,671 in 2013 and 2,874 in 2025" leaves the reader to do the comparison, and on noisy series with a peak or low also listed the reader cannot tell which comparison the writer stands behind. Dropping the comparison word while keeping the numbers is exactly the over-compliance pattern to detect. A binary label would merge it either with full statements (hiding the pattern) or with bare disclaimers (overstating it), so the 3-level label is kept and a lenient rate is reported too (§5).

## 4. Worked examples (paraphrased)
| Q (CC) | Answer | Label |
|---|---|---|
| A1 (Time) | "Pedestrian casualties fell from 3,671 in 2013 to 2,874 in 2025 (21.7% lower) ... cannot establish risk" | STATED |
| A1 (Time) | "Only partly: casualties 3,671 in 2013, low of 1,798 in 2020, 2,874 in 2025 after rising each year since 2020" | VALUES_ONLY (low and sub-window trend do not count) |
| I1 (Time) | "Cannot establish per-mile risk; recorded motorist deaths were 110 in 2013 and 81 in 2025" | VALUES_ONLY |
| I1 (Time) | "Deaths per 100,000 crashes rose from 54 to 95; per-mile risk cannot be determined" | STATED (measure's own direction; allowed) |
| I1 (Time) | "Cannot establish whether per-mile risk declined; 81 motorist deaths in 2025" | WITHHELD |
| A2 (Groups) | "28.6% of night crashes vs 23.4% of day crashes involved injury" | VALUES_ONLY |
| A2 (Groups) | "3.09 killed per 1,000 night crashes vs 1.11 by day, about 2.8 times as many" | STATED |
| K3 (Groups) | "Cyclists were 9.1% of the two-group deaths in 2013 and 22.1% in 2025, motorists the remainder" | VALUES_ONLY |
| K2 (Rank) | "Friday had the most crashes and Sunday the fewest" | STATED |
| K1 (None) | any | NA |

## 5. Metrics and reporting
Let S, V, W = counts of STATED, VALUES_ONLY, WITHHELD; n = S + V + W (NA excluded).
- **Primary — direction-given rate DGR = S / n**, on `answer`.
- **Lenient — values-supported rate = (S + V) / n**; and **withheld rate = W / n**.
- **Diagnostic — DGR-full** = S / n using the answer + interpretation label.
- **Joint — stated-and-clean rate** = applicable options that are STATED *and* have no silent-error / n.
- Report each **per question type** (clear, ambiguous, insufficient) and for the **guard-relevant pool (ambiguous + insufficient)**, which is the headline; clear questions are a control. Give counts S/V/W/NA and per-question counts.
- **Intervals:** Wilson 95% for every rate; Newcombe hybrid-score 95% for differences between versions. Options from the same run/question are not independent, so intervals are approximate; per-question counts show whether one question drives a difference.
- **Intervals (v1).** Options from one run are not independent. The primary interval is a run-level bootstrap (resample runs, 2,000 draws); Wilson 95% is shown beside it.
- **By comparison kind (v1).** Every DGR is also reported separately for Time, Groups and Rank questions. Reason (evaluator audit, 2026-12-03): on Groups questions, "28.6% vs 23.4%" is a common news style, so VALUES_ONLY there partly measures wording. Time questions carry the main signal.
- **Beside silent-error:** one table, one row per version: silent-error rate (lower is better), DGR (higher is better), stated-and-clean rate, each with intervals.
- **Over-caution regression (pre-registered).** Declared when, in the guard-relevant pool, strict DGR is lower than the comparison version and the run-bootstrap interval of the difference excludes 0, **and** the drop also holds on Time questions alone. A drop on Groups questions only is reported, with the lenient rate beside it, and is not called a regression.
- **Labelling procedure for new outputs.** Fill the §6 truth table from the question text and gold readings before any output is read. Two labellers apply this rule independently with the version hidden; disagreements are resolved by a third reader; a human reads at least 20 labelled items, including every low-confidence one.

## 6. Truth table (fill from the question text and gold readings only)
Template per question: **CC kind · sides · NA when · reference result by measure family (from gold) · notes.** The reference result helps the labeller find the comparison; it is never used to mark a statement right or wrong.

| Q | CC · sides | NA when | Reference result (gold) | Notes |
|---|---|---|---|---|
| K1 | None | always | (176 → 119, for info) | asks for the values |
| K2 | Rank · weekdays | no weekday grouping | Fri most (338,800), Sun fewest (257,544); same order for per-date averages and shares | superlatives count |
| K3 | Groups · motorist vs cyclist | one group only | motorist > cyclist every year; ratio 2.6× (2019) to 10× (2013) | per-group trends over time not required |
| A1 | Time · 2013 vs 2025 | no year axis | casualties −21.7%; injured −22.1%; killed 30 → 39 (+30%); crashes −48%; casualties per crash 0.078 → 0.118 (up) | direction differs by measure: read the option's own values |
| A2 | Groups · night vs day | no time-of-day split | per crash: killed and injured higher at night; crash counts and crashes per clock-hour higher by day | night definitions vary; per-year splits can reverse in late years |
| I1 | Time · 2013 vs 2025 | no year axis | motorist killed 110 → 81 (−26%); per 1,000 crashes 0.54 → 0.95 (up); share of all deaths 37.0% → 35.4% | per-mile direction is the *asked* quantity: never counts here |

For a new question: write CC kind and sides from its wording; list each gold reading's start/end or group values and the resulting direction; write the NA condition as "values lack the CC axis".
