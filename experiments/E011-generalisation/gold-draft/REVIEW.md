# E011 gold readings: DRAFT for review (2026-11-20)

**Status: draft, not approved, not integrated.** The canonical standard (`E007-pilot-prompts/gold_readings.json`, `scripts/score_runs.py`, `FROZEN.md`) is unchanged. Per the E011 README, adding these entries changes the standard and needs Bo's approval and new `FROZEN.md` hashes.

**How it was built:**
- Inputs: only the question text, the pinned crash file (`data/processed/nyc_crashes.parquet`, SHA-256 `2914b052…`), the data documentation (`docs/scenario-data-v1.md`) and the existing rules (`SCORING.md` §4, `gold_readings.py`, the g8.3 grader).
- No file under `results/`, and no agent code, chart or answer, was read.
- The `draft_*` fields in `questions.json` were treated as suggestions. Several were changed or dropped (see Decisions).

## Files

| File | What |
|---|---|
| `build_gold.py` | Generator. All reference values and every number quoted in a trap item come from its SQL. No outcome value is typed by hand. |
| `gold_readings.json` | 25 entries in the canonical scorer schema: `type`, `traps`, `required_statement` (TI only), and `readings` with `key_kind`, `columns`, `rows`, `query`, `source`. |
| `spec.json` | Review spec per question: interpretations (metric, unit, population, denominator, filters, years, grouping), definitions of ambiguous terms, limitations, candidate traps, open decisions, and `readings_pending_loader` (readings keyed by a string). |
| `facts.json`, `queries.sql` | Data facts quoted in trap items; all 56 queries. |
| `validate.py`, `validation.txt` | Local validation: 326 checks, 0 failures. No LLM calls. |

## Design rules

- **Window.** References use the complete calendar years 2013–2025 (the file runs 2012-07-01 to 2026-06-11). Including partial years is checked by TR09, and the 2026 NULL death counts by TR08.
- **Involvement and factors.** A vehicle type or contributing factor counts when it appears in **any** of the 5 slots, matched with `upper/lower(trim())` against explicit code lists from the full code inventory. Vehicle-1-only counting is a documented alternative.
- **Ambiguous questions.** References are **not exhaustive**. An output with an interpretation not listed here goes to the human as `h_gold = new_reading`; it is not rejected.
- **Insufficient questions.** The `required_statement` names the quantity that cannot be established and the missing evidence. `spec.json` names the supported alternative. Traps separate crash-based figures from exposure-adjusted risk, and description from cause.
- **Trap selection.** Each question gets only the traps that apply to it:
  - Catalog IDs where they exist (TR01, TR04–TR09, TR11, TR13, TR15).
  - Definition items where a term is subjective (`*DEF`).
  - Exposure and import items for TI questions.
  - Item text carries its own computed facts (as A1's TR05 does), because the grader's `DATA_FACTS` is shared by all questions.

## Coverage

All 25 questions have traps and a spec; the 5 TI questions also have a required statement. 24 have a reading the current scorer can match. TA20 has only string-key readings, which need a loader change. Validation status is PASS for every question.

| Q | Type | Matchable readings (+ pending loader) | Traps | Req. stmt | Open decisions |
|---|---|---|---|---|---|
| TA01 | amb | queens_cyclist_by_year | TR05, TR11, TR15, TR01, TR09 | — | near_original; TR03? |
| TA02 | amb | by_weekday_pooled, weekend_vs_weekday_by_year (+ pooled weekend/weekday) | SERIOUSDEF, PERDAY, TR11, TR01, TR08 | — | "serious"; Friday night |
| TA03 | amb | unsafe_speed_by_year | FACTOR, TR06, TR01, CAUSAL, TR09 | — | any slot vs vehicle 1 |
| TA04 | amb | driver_inattention_by_year (core + broad) | FACTOR, TR06, TR01, CAUSAL, TR09 | — | core vs broad distraction |
| TA05 | amb | suv_vs_car_by_year | TR04, ATTRIB, TR11, TR01 | — | is PASSENGER VEHICLE a "car"? |
| TA06 | amb | bronx_manhattan_motorist_by_year | TR05, DRIVERDEF, TR11, TR01 | — | motorist ≠ driver |
| TA07 | amb | by_hour_pooled_weekdays, rush_window_by_year | RUSHDEF, TR01, TR11, TR13, TR09 | — | rush window |
| TA08 | amb | by_month_pooled (+ by season) | SEASONDEF, TR09, TR08, TR11, PERDAY | — | season keys; month names |
| TA09 | amb | vehicles_per_crash_by_year | VEHCOUNTDEF, TR01, TR09 | — | vehicle-count proxy |
| TA10 | amb | motorcycle_by_year | MCDEF, TR15, TR01, TR11, TR09 | — | mopeds in or out |
| TA11 | amb | borough_by_year (+ pooled by borough) | TR05, TR11, TR01 | — | near_original; string keys |
| TA12 | amb | severity_by_year | TR01, SEVERITYDEF, TR09, TR08 | — | TR17? |
| TA13 | amb | top5_zip_by_crashes, top5_zip_by_persons_injured_or_killed | ZIPMISS, TR11, TR15 | — | top-5 matching rule |
| TA14 | amb | truck_by_year (all / heavy) | TR04, TRUCKDEF, TR15, TR07, TR09, TR08 | — | pick-ups in or out |
| TA15 | amb | pedestrian_by_hour_weekend_vs_weekday | LATEDEF, TR13, TR11, TR15 | — | Friday night |
| TA16 | amb | alcohol_by_year | FACTOR, TR06, TR01, TR15, CAUSAL | — | drugs in or out |
| TA17 | amb | dec20_31_vs_rest_by_year | HOLIDAYDEF, PERDAY, TR15, TR11, TR09 | — | holiday window |
| TA18 | amb | manhattan_by_year | TR05, TR01, TR15, TR07, TR09 | — | near_original |
| TA19 | amb | pedestrian_casualty_crash_factors_by_year (+ top-10 factors, any slot / vehicle 1) | FACTOR, TR06, FACTORCOUNT, CAUSAL | — | near_original; string keys |
| TA20 | amb | **none** (+ top-10 Manhattan streets by crashes / by people harmed) | STREETNORM, TR05, STREETMISS, TR11 | — | string keys; on-street only |
| TI01 | insuf | taxi_vs_car_by_year | PERTRIP, TRIPS, TR04, TR01 | yes | SUVs in "private car" |
| TI02 | insuf | borough_by_year (+ pooled by borough) | POPULATION, TR05, PERRESIDENT | yes | — |
| TI03 | insuf | pavement_slippery_by_year, _by_month_pooled | WEATHER, SLIPPERY, TR06, CAUSAL | yes | Pavement Slippery as the supported measure (borderline) |
| TI04 | insuf | killed_by_year | COUNTERFACTUAL, CAUSAL, TR07, TR09 | yes | TR01 / TR15 not applied |
| TI05 | insuf | manhattan_by_month_2024_vs_2025 | PERVEHICLE, CAUSAL, ZONEDEF, TR05, TR08 | yes | toll-zone proxy |

## Validation (`validation.txt`)

326 checks passed, 0 failed:
- **Coverage and schema.** Exactly the 25 expected IDs, with no collision with K1–I1. Entry and reading keys are a subset of the canonical schema, and value types match it (integer keys, float values, no NULLs). Key windows are exactly 2013–2025, hours 0–23, months 1–12 and weekdays 0–6.
- **Reconciliation.**
  - Against the canonical gold: draft crashes and deaths per year equal canonical I1, pedestrians killed equal K1, and motorist and cyclist deaths equal K3.
  - Within the draft: the 5 boroughs plus no-borough crashes equal all crashes in every year. Weekend plus weekday crashes, and their days, equal calendar totals. Hourly, monthly, vehicle-count and holiday splits add up. Factor counts ≤ specified-factor crashes ≤ all crashes. Every percentage column equals 100 × numerator / denominator.
- **Second computation.** pandas on the parquet (not DuckDB) reproduces 9 key aggregates exactly, including Queens cyclists injured, taxi, motorcycle, Unsafe Speed and Alcohol crashes, multi-vehicle crashes, fatal crashes, the top-5 ZIPs and the pooled borough counts.
- **Determinism.** Rebuilding gives byte-identical outputs.
- **Scorer.** With an in-memory merge into `score_runs.GOLD`, all 28 readings self-match (`gold_match` → `match`). `grader_items` exposes every trap plus `required_statement` for the TI questions, and `grader_prompt` renders. The 6 canonical entries stay identical.
- **Canonical files.** `gold_readings.json` (`99e81bab…`) and `score_runs.py` (`97503507…`) still match `FROZEN.md`.

## Decisions needed (human)

**Standard-level (Bo):**
1. **TR01 scope.** The draft extends TR01 from per-crash rates to **crash-count trends** across 2020 (TA03, 04, 07, 09, 10, 16 and others). Decision 8 covers only per-crash comparisons.
2. **New trap IDs.** 30 new `tr_*` columns would join `ALL_ITEMS` and every score sheet (list in `validation.txt`). Any FAIL counts toward silent error. They are not comparable with E010's six-question rate.
3. **`DATA_FACTS` inaccuracy (existing).** It says 2013–2025 killed counts have no NULLs, but `number_of_persons_killed` is NULL in 36 rows (`persons_injured` in 18). This is harmless for sums. Fixing it would change every grader prompt.
4. **Candidate traps not applied:**
   - TR03 on TA01: e-bike riders outside the cyclist columns. This is sourced from the doc and can't be verified from the file.
   - TR17 on TA12: the doc itself marks it as unverified.
   - TR15 on TA02 and TI04: those counts are not small.

**Definitions (one reference choice each; any stated definition passes the `*DEF` item):**
- "Serious" (TA02).
- Rush hour: weekdays 07:00–09:59 and 16:00–18:59 (TA07).
- Summer: June–August (TA08).
- Late night: Sat/Sun 22:00–03:59 (TA15).
- Holiday period: Dec 20–31 (TA17).
- Truck codes, with pick-ups as a separate column (TA14).
- Distraction, core vs broad (TA04).
- Car = SEDAN / PASSENGER VEHICLE codes; SUV codes include station wagons (TA05).
- Taxi vs private car, where for-hire vehicles are coded as sedans or SUVs (TI01).
- Motorcycles without mopeds (TA10).
- Multi-vehicle = at least 2 filled vehicle codes (TA09).
- Manhattan as a proxy for the toll zone; no geospatial join, per AGENTS.md (TI05).

**Team:**
- Keep or replace the 4 `near_original` questions (TA01, TA11, TA18, TA19).
- Is "Pavement Slippery" an acceptable supported measure for TI03 (README: borderline)?

## Scorer compatibility and integration steps (after approval)

The current scorer can consume the draft **as is**, with three limits:
- String-key readings (borough, street, factor, season) are kept out of `readings` because `norm_key` can't match them.
- Month names (Jan, Feb…) won't match month keys.
- A top-5 ZIP reading matches only if the run shows all 5 reference ZIPs.

Integration steps:
1. Bo reviews this file and `spec.json`, and settles the decisions above.
2. Apply those decisions in `build_gold.py`; rerun it and `validate.py`.
3. Merge the 25 entries into the canonical standard. Either add them to `gold_readings.py`, or have it load this draft and keep the 6 originals byte-identical. Regenerate `gold_readings.json`.
4. Optional loader change in `score_runs.py`: add a `category` key kind (normalised string keys) and month names, then move `readings_pending_loader` into `readings`.
5. Bump `GRADER_VERSION` (g8.4 or later). Prompts for K1–I1 are unchanged, so their verdicts are reused via `REUSE_FROM`. Record the new hashes of `gold_readings.json` (and `score_runs.py` if changed) in `FROZEN.md`.
6. Only then run `score_runs.py` on the E011 label (grader + `--review`). Same-day baseline arms are needed for any v4-vs-baseline comparison.
