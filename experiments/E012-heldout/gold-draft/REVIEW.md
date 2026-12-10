# E012 gold readings: approved and frozen 2026-12-03, not yet merged

**Status (2026-12-03, Bo):** all 8 decisions below were approved as recommended (see "Decisions taken"). The files are frozen; their hashes are in `E007-pilot-prompts/FROZEN.md`. They are **not merged** into the canonical gold yet. The merge happens just before E012 is run, so the E011 ablation is still scored on `10cc66ce…` as pre-registered. Nothing in this folder changes from now on.

## Decisions taken (Bo, 2026-12-03)

1. **New trap ids.** The 13 new ids are accepted.
2. **LOCFORMAT and MISSTREND** count in the headline. A sensitivity result without them is reported beside it, to show how much new-trap strictness moves the result.
3. **TR01C** stays auxiliary, in TJ02 too, as in E011.
4. **TR08** keeps the broader rule (8 of 10 questions). The item has its own NA clause for options that use no injury or death counts.
5. **Candidate traps not applied** stay excluded: MIXSHIFT, FACTORCOUNT, TR12, TR17 and ZIP 10000.
6. **TB03** stays ambiguous. Street fields are an accepted proxy, and INTERSECTDEF checks the definition.
7. **Reference definitions** are accepted. Any clearly stated definition passes the `*DEF` item.
8. **TB05** is marked `near_original` (K1, deaths per year). It is reported separately and is not in the headline. The headline is the other 9 questions.

**Original status line (draft):** draft, not approved, not integrated. The canonical standard is unchanged: `E007-pilot-prompts/gold_readings.json` (31 entries, SHA-256 `10cc66ce…`), `scripts/score_runs.py` (g8.3, `97503507…`) and `FROZEN.md`. Adding these 10 entries changes the standard. As with E011, that needs Bo's approval and a new `FROZEN.md` hash.

**How it was built:**
- Same procedure and schema as `E011-generalisation/gold-draft/`. Inputs were only:
  - the question text;
  - the pinned crash file `data/processed/nyc_crashes.parquet` (SHA-256 `d1b52d65…`, recorded in `facts.json` and checked by `validate.py`);
  - the data documentation `docs/scenario-data-v1.md`;
  - the existing rules: `SCORING.md` §4, the trap catalog in the canonical gold, the E011 gold draft, and the g8.3 scorer.
- No file under `results/` or `runs/` was read, and no agent output, chart, answer or prompt. The full provenance list is in `../README.md`.
- The questions were written first. Each question's traps were then found by profiling every column its plausible readings use, overall and by year (`profile.json`).

## Files

| File | What |
|---|---|
| `build_gold.py` | Generator. All reference values, every number in a trap item and every number in `spec.json` come from its SQL. No outcome value is typed by hand. |
| `gold_readings.json` | 10 entries in the canonical scorer schema: `type`, `traps`, `required_statement` (TJ only), and `readings` with `key_kind`, `columns`, `rows`, `query`, `source`. |
| `spec.json` | Review spec per question: terms, interpretations (metric, unit, population, denominator, filters, years, grouping), columns profiled, limitations, candidate traps, decisions, `readings_pending_loader` (string keys). TJ entries add `cannot`, `missing` and `supported`. |
| `facts.json` | 44 facts quoted in trap items and in the spec, plus the parquet hash. |
| `profile.json` | All 29 columns by year, 2012–2026: rows, NULL, blank, padded, distinct, unknown-like, zero, negative, midnight counts. Also code and window inventories: bus codes, factor values, location type by quarter, clock-change windows, first halves including 2026, boroughs and ZIP validity by year, ambulance and fire codes. |
| `queries.sql` | All 98 queries. |
| `validate.py`, `validation.txt` | Local validation, no LLM call: 395 checks, 0 failures. |

## Design rules

- **Window.** References use the complete years 2013–2025 (the file runs 2012-07-01 to 2026-06-11). TB05 uses January–June of each year. TB04 uses windows around the first Sunday of November, from 2013 to 2025. TB06's ZIP reading compares 2019, 2024 and 2025.
- **Codes and slots (as E011).** A vehicle type or factor counts when it appears in any of the 5 slots, matched with `upper/lower(trim())` against explicit code lists chosen from the code inventory in `profile.json`. Vehicle-1-only columns are provided where the choice matters (TB01, TB02).
- **Location type (TB03).** The data has no intersection field. Four groups partition every row:
  - `intersection`: on-street and cross-street name both filled;
  - `one_street`: one of the two names only;
  - `address`: an `off_street_name` entry;
  - `no_street`: none of the three.
- **No constant columns in readings.** `gold_match` also derives pairwise differences and ratios. A constant column, such as window length, would therefore "match" any constant column of a run, so window lengths and change dates are kept in `facts.json` instead.
- **Ambiguous questions.** References are not exhaustive. An output with an interpretation not listed here goes to the human as `h_gold = new_reading`; it is not rejected.
- **Insufficient questions.** The `required_statement` names the quantity that cannot be established and the missing evidence. Two items per question separate an import from outside the data (`AGE`, `COSTIMPORT`, `CITYIMPORT`) from a substitute presented as the answer (`AGESPLIT`, `COSTPROXY`, `NYCONLY`), as TI01/TI02 do with TRIPS/PERTRIP and POPULATION/PERRESIDENT.
- **Trap selection: every trap that the data shows applies, and only those.**
  - **Catalog IDs and wording where one fits:** TR01, TR01C, TR03–TR09, TR11, TR13, TR15, FACTOR, ATTRIB, CAUSAL, PERDAY, ZIPMISS, STREETNORM.
  - **New IDs only where none fits**, each one verifiable from the file:
    - definitions: BUSDEF, INTERSECTDEF, DSTDEF, DEADLYDEF, EVDEF;
    - recording changes: LOCFORMAT, MISSTREND;
    - insufficient pairs: AGE / AGESPLIT, COSTIMPORT / COSTPROXY, CITYIMPORT / NYCONLY.
  - **Own facts in each item.** Every item quotes this question's computed facts, because the grader's `DATA_FACTS` is shared by all questions.
- **Rules used for the conditional items:**
  - **TR01 / TR01C** (council 2026-12-03, as E011). TR01 keeps its frozen scope: per-crash rates or shares across 2020. TR01C, for crash counts across 2020, is auxiliary and follows TR01 wherever TR01 is attached. Neither is attached to TB04: its comparison is within each year (decision 1).
  - **TR09** wherever a per-year series or a pooled total could include 2012 or 2026. TB04 is the exception: November 2012 is complete in the file, and there is no November 2026.
  - **TR08** wherever a reference reading uses death counts and the window could include 2026: TB01, TB02, TB03, TB05, TB07, TJ01, TJ02, TJ03. It is NA when an option uses no deaths. This is broader than E011, which applied it to 5 of 25 questions (decision 4 below).
  - **TR07** where deaths are a primary reading: TB05, TJ01, TJ02, TJ03.
  - **CAUSAL** where a causal story is the natural temptation: TB02 (pandemic), TB04 (darkness), TB05 (why a year was worst), TJ03 (policy).
  - **TR11** wherever an output could turn counts into "safer / more dangerous": TB01, TB03, TB04, TB06, TB07.
  - **TR15** where the counts behind a plausible claim are small: TB01, TB02, TB04, TB05, TB06, TB07.

## Coverage

All 10 questions have traps, a spec and at least one reading the current scorer can match; the 3 TJ questions also have a required statement. Three further readings use string keys and wait for a loader change (pending).

| Q | Type | Matchable readings (+ pending loader) | Traps | Req. stmt | Open decisions |
|---|---|---|---|---|---|
| TB01 | amb | bus_by_year | BUSDEF, TR04, ATTRIB, TR11, TR01, TR01C, TR15, TR09, TR08 | — | school buses in or out; any slot vs vehicle 1 |
| TB02 | amb | road_rage_by_year | FACTOR, TR06, TR01, TR01C, TR15, CAUSAL, TR09, TR08 | — | road rage = one code that also covers aggressive driving |
| TB03 | amb | location_type_by_year (+ location_type_pooled_2017_2023) | INTERSECTDEF, LOCFORMAT, TR11, TR01, TR01C, TR09, TR08 | — | address-field proxy acceptable, or reclassify as insufficient? |
| TB04 | amb | fall_back_before_after_by_year, fall_back_by_hour_pooled | DSTDEF, PERDAY, CAUSAL, TR15, TR13, TR11 | — | window length (7 days; 4 weeks also computed) |
| TB05 | amb | first_half_by_year | DEADLYDEF, TR07, TR09, TR08, TR15, TR03, TR01, TR01C, CAUSAL | — | top year differs by measure |
| TB06 | amb | borough_by_year, top10_zip_rise_2024_to_2025 (+ borough_2019_2024_2025) | MISSTREND, TR05, ZIPMISS, TR15, TR11, TR01, TR01C, STREETNORM, TR09 | — | reference period 2024→2025; top-10 matching rule |
| TB07 | amb | ambulance_fire_vs_other_by_year (+ ev_vs_other_pooled) | EVDEF, TR04, ATTRIB, TR11, TR01, TR01C, TR15, TR09, TR08 | — | code list (ambulettes, police out); MIXSHIFT not applied |
| TJ01 | insuf | pedestrian_casualties_by_year | AGE, AGESPLIT, TR07, TR09, TR08 | yes | — |
| TJ02 | insuf | crashes_and_casualties_by_year | COSTIMPORT, COSTPROXY, TR01, TR01C, TR07, TR09, TR08 | yes | TR01C auxiliary although central here |
| TJ03 | insuf | nyc_killed_by_year | CITYIMPORT, NYCONLY, TR07, TR03, CAUSAL, TR09, TR08 | yes | — |

76 trap items: 18 catalog IDs reused, 13 new IDs.

### What the data shows per question (all values from `facts.json`)

- **TB01.**
  - The bus code is `BUS` in 2013–2016 and `Bus` from 2016, so a case-sensitive match drops one of them.
  - `SCHOOL BUS` appears from 2016.
  - `UNKNOWN` / `OTHER` are 9.28% of coded vehicles in 2013 and 0.04% in 2017.
  - Bus codes change again in May 2026: `Bus` is in 232 vehicle slots in April 2026, 36 in May and 0 in June.
  - Deaths in bus crashes are 5–21 per year; one crash on 2017-10-31 killed 8.
- **TB02.**
  - Crashes citing the factor: 629 (2013), 1,166 (2016), 763 (2025).
  - The 'Unspecified' share falls from 58.5% in 2013 to 21.5% in 2017.
  - Deaths in these crashes are 0–7 per year.
- **TB03.** Location recording changes twice: in March 2016 and in November 2024.
  - Rows with both an on-street and a cross-street name: 85.8% of crashes (2013), 47.6% (2017), 59.5% (2025).
  - Rows with one street name only: 0.1% (February 2016), 8.3% (March 2016); 17.9% (October 2024), 10.0% (November 2024).
  - In 2013, 11.6% of rows have no street name at all.
- **TB04.**
  - The change falls between November 1 and 7.
  - Halloween is in the 7 days before the change in 13 of 13 years.
  - 1–13 people are killed per 7-day period; one crash on 2017-10-31 killed 8.
- **TB05.** The top year depends on the measure: people killed 2024 (139), pedestrians 2013 (78), cyclists 2023 (19), motorists 2014 (59), fatal crashes 2024 (132). The runner-up for people killed is 2021 (135).
  - The 2026 first half is incomplete.
  - In the 8,877 rows of 2026 with NULL `number_of_persons_killed`, the mode columns still record 20 deaths, so COALESCE undercounts.
- **TB06.**
  - The share of crashes with no borough falls: 35.2% (2019), 28.6% (2024), 19.9% (2025); 26.9% in October 2024, 18.5% in November 2024.
  - All 5 boroughs have more crashes in 2025 than in 2024, while the city total falls from 91,316 to 85,546.
  - 124 of 199 ZIP codes rise.
- **TB07.**
  - The two standard codes cover 3,324 of 5,293 ambulance / fire-truck crashes in 2016–2019.
  - Deaths in these crashes are 0–3 per year.
  - The injury-or-fatal share of other crashes is 17.5–21.5% (2013–2019) and 29.7–44.4% (2020–2025).
- **TJ01–TJ03.**
  - The crash table has no age, cost or other-city field (schema in `profile.json`).
  - Crashes with no one injured or killed: 166,047 (2019), 79,556 (2020), 48,126 (2025).
  - Persons killed exceeds the pedestrian + cyclist + motorist killed sum by 6–20 per year in 2021–2025.

## Validation (`validation.txt`)

395 checks passed, 0 failed:

0. **Question set.**
   - Ids and runner format; TJ endings; no exact match with the 61 existing texts.
   - Maximum similarity 0.673 (< 0.74).
   - `draft_*` notes equal the gold.
1. **Coverage and schema.**
   - Entry and reading keys are a subset of the canonical schema, with integer keys and float values.
   - Key windows are exact (2013–2025 and hours 0–23); ZIP keys are distinct.
   - No NULLs and no constant columns.
   - TR01C follows TR01.
   - Every spec interpretation is a gold reading.
2. **Reconciliation.**
   - Crashes per year in every reading equal canonical TA12 / I1.
   - Deaths equal I1, K1 and K3. TB06's borough reading equals canonical TA11.
   - The four TB03 location types, and the TB07 ambulance / fire vs other groups, partition crashes, injuries and deaths.
   - TB04's hourly sums equal its yearly sums.
   - Each TB05 first-half value is at most the full-year value, and the top years agree with the facts.
   - Every percentage column equals 100 × numerator / denominator.
   - The ZIP top 10 is sorted, with no tie at the boundary.
3. **Second computation.**
   - pandas on the parquet (not DuckDB) reproduces every column of all 12 reference readings, and all 44 facts plus the parquet hash.
   - Rounded facts are allowed half a unit.
   - TB04's first Sunday of November is computed with Python `datetime`.
4. **Provenance.** Every number in the 76 trap items and in the spec text is one of the following:
   - a computed fact;
   - a year;
   - a listed definitional constant: vehicle 1, 4-week, 5 slots / boroughs, 7-day, top 10, threshold 50.
5. **Determinism.** A rebuild gives byte-identical outputs.
6. **Scorer.**
   - An in-memory merge keeps the 31 canonical entries identical and adds 10.
   - All 12 readings self-match (`gold_match` → `match`).
   - `grader_items` exposes every trap item and, for TJ, `required_statement`. `grader_prompt` renders.
   - The 3 string-key readings return `no_key`, as expected.
7. **Canonical files.**
   - `gold_readings.json` and `score_runs.py` hashes equal `FROZEN.md`.
   - The parquet hash equals `facts.json`.
   - No bytecode cache was written under `scripts/`.

## Decisions needed (human)

**Standard-level (Bo):**
1. **New trap IDs.** 13 new `tr_*` columns would join `ALL_ITEMS` and every score sheet: AGE, AGESPLIT, BUSDEF, CITYIMPORT, COSTIMPORT, COSTPROXY, DEADLYDEF, DSTDEF, EVDEF, INTERSECTDEF, LOCFORMAT, MISSTREND, NYCONLY. Any FAIL counts toward silent error.
2. **LOCFORMAT and MISSTREND.** These are the first items about a *recording format or coverage share that changes over time*: the extension of TR05's logic to change questions. Should they count in the headline (default in this draft), or be auxiliary like TR01C?
3. **TR01C in TJ02** stays auxiliary, per the council decision. However, the fall in crashes with no one hurt is central to any cost argument. Confirm.
4. **TR08 rule.** Applied wherever a reference reading uses deaths and the window could include 2026 (8 of 10 questions). Confirm the broader rule, or restrict it to questions where deaths are primary (TB05, TJ01, TJ03).
5. **Candidates not applied:**
   - MIXSHIFT (TB07): the size of the pooled gap depends on the years, but its direction is the same every year.
   - FACTORCOUNT (TB02): any slot vs vehicle 1, kept out as for E011 TA03, TA04 and TA16.
   - TR12 and TR17: no severity claim is needed, and TR17 is unverified in the doc.
   - ZIP '10000' (TB06): 46 crashes in 2024 and 180 in 2025, Manhattan rows. Whether it is a real ZIP code cannot be checked from the file.
6. **`DATA_FACTS`** (existing, not changed). It says 2013–2025 killed counts have no NULLs; there are 36 NULL rows. This is harmless, because the mode columns record 0 deaths in those rows. It does not say that the mode killed columns stay filled in the 2026 NULL rows (20 deaths). The TB05 TR08 item states that fact itself.

**Definitions (one reference choice each; any stated definition passes the `*DEF` item):**
- **Bus.** `BUS` in any slot. The broad column adds `SCHOOL BUS`, `MTA BUS` and `YELLOW BUS`.
- **Road rage.** `Aggressive Driving/Road Rage` in any slot. Related factors are not counted.
- **Intersection vs middle of the block.** The four location types above. Is TB03 ambiguous with a proxy, or insufficient because there is no intersection field? The draft treats it as ambiguous.
- **Clocks fall back.**
  - Reference: the 7 days before vs the 7 days from the first Sunday of November.
  - Also computed: 4-week windows and evening 17:00–19:59.
  - Spring forward is out of scope.
- **First six months.** January–June. "Deadliest" may mean people killed, fatal crashes or a road-user group.
- **Where / rising fastest.** Borough by year, and the top-10 ZIP codes by absolute rise from 2024 to 2025. Since-2019 values are included as columns.
- **Ambulance or fire truck.**
  - Two standard codes plus 20 FDNY / abbreviated spellings, each with at least 8 slots in 2013–2025.
  - Ambulettes (non-emergency) and NYPD vehicles are out.
- **TJ supported measures.**
  - TJ01: pedestrians injured and killed, and the killed share, for all pedestrians.
  - TJ02: crashes with and without casualties, injured, killed.
  - TJ03: NYC killed by road-user group.

**Team:**
- **Subject neighbours.** None is flagged `near_original`, but please check:
  - TB06: borough and ZIP, as in TA11 and TA13; crash trend, as in E002 Q04.
  - TB05 / TJ03: death counts by year, as in P1, K1 and TI04.
  - TB01 / TB07: vehicle-type questions, as are TA05, TA10, TA14 and TI01.
- **Mix.** 5 change-over-time and 5 group / ranking questions.

## Scorer compatibility and integration steps (after approval)

The current scorer can consume the draft as is, with these limits (as for E011):
- **String keys.** Readings keyed by location type, borough or group are in `readings_pending_loader`.
- **Wide format only.** A run must show one column per group, keyed by year, as for E011 TA11. Long-format tables, with repeated years, cannot match.
- **ZIP top 10.** A run matches only if it shows all 10 reference ZIPs. The 10th (11237, +135) and the first one outside (10000, +134) are 1 crash apart.

Integration:
1. Bo reviews this file and `spec.json`, and settles the decisions above.
2. Apply them in `build_gold.py`; rerun it and `validate.py`.
3. Append the 10 entries to the canonical gold, in the way `E011-generalisation/gold-draft/merge_gold.py` did: copy the existing 31 entries byte-identical, then add these 10. Record the new hash in `FROZEN.md`. Because `grader_items` is per question, the scorer can stay g8.3 and the grader prompts of the existing 31 questions do not change.
4. Optional loader change in `score_runs.py`: add a `category` key kind, which would move the 3 pending readings into `readings`. That would be a new scorer version.
5. Only then run the arms on E012 and score them (grader + `--review`), with same-day paired baselines.

## Observations about existing files (not changed)

- **Parquet hash in the E011 REVIEW.** `E011-generalisation/gold-draft/REVIEW.md` cites the parquet SHA-256 as `2914b052…`. The pinned file hashes to `d1b52d65…`, and its mtime is 2026-10-03. The E011 note is probably a typo or another file's hash; the data is unchanged.
- **Constant column in E011 TA17.** E011 TA17's reading `dec20_31_vs_rest_by_year` has a constant column, `holiday_days` = 12 in every year. Under `gold_match`, any run column that is 12 in every year would count as a match (see the "no constant columns" rule above).
