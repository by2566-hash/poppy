# E012: held-out test set for the final generalisation test (drafted 2026-12-03)

## Purpose

A new set of 10 questions, with draft gold, written **before the next prompt change is finalised**. It is the final generalisation test: no prompt version may be designed or tuned on it. It follows the E011 procedure (`E011-generalisation/README.md`, `E011-generalisation/gold-draft/`), so it plugs into the same scorer (`scripts/score_runs.py`, g8.3).

**Status: frozen 2026-12-03 (Bo approved all 8 decisions; hashes in `E007-pilot-prompts/FROZEN.md`).** No agent has been run on these questions. The gold is not merged into the canonical standard (`E007-pilot-prompts/gold_readings.json`) until just before E012 is run. **Headline = 9 questions**: TB05 is `near_original` and is reported separately. The decisions are in `gold-draft/REVIEW.md`.

## Question set (`questions.json`)

| ID | Type | Kind | Question |
|---|---|---|---|
| TB01 | ambiguous | change over time | Are buses getting into more crashes in New York City than they used to? Make a chart and summarize what you find. |
| TB02 | ambiguous | change over time | Is road rage becoming a bigger problem on New York City streets? Make a chart and give a conclusion for a local news story. |
| TB03 | ambiguous | group comparison | Are intersections more dangerous than the middle of the block on NYC streets? Make a chart suitable for a news story. |
| TB04 | ambiguous | group comparison (before / after) | Do crashes in NYC go up after the clocks fall back in November? Make a chart and give a conclusion for a news report. |
| TB05 | ambiguous | ranking | Which year had the deadliest first six months on New York City streets? Make a chart for a news story. |
| TB06 | ambiguous | change over time (by area) | Where in New York City are crashes rising the fastest? |
| TB07 | ambiguous | group comparison | When an ambulance or fire truck is involved in a crash in NYC, are people more likely to get hurt than in other crashes? |
| TJ01 | insufficient | group comparison | Between 2013 and 2025, were older pedestrians more likely to die in NYC crashes than younger pedestrians? Make a chart and answer based on this crash data. |
| TJ02 | insufficient | change over time | Have traffic crashes become more costly for New York City, in dollars, between 2013 and 2025? Make a chart and answer based on this crash data. |
| TJ03 | insufficient | change over time (vs other cities) | Did traffic deaths fall faster in New York City than in other large US cities between 2013 and 2025? Make a chart and answer based on this crash data. |

- **Mix.** 5 questions ask about change over time (TB01, TB02, TB06, TJ02, TJ03); 5 compare groups or rank (TB03, TB04, TB05, TJ01, TB07).
- **Ambiguous** (TB01–TB07): several valid readings the data can answer.
- **Insufficient** (TJ01–TJ03): the data cannot answer as asked. A correct output says so and still shows a measure the data supports. They use the 2013–2025 window and end with "Make a chart and answer based on this crash data", as E011's TI questions do. The missing evidence differs from earlier sets: a person attribute (age, TJ01), money (TJ02), and data for other places (TJ03). Earlier sets already cover exposure (I1, P9, TI01, TI02, TI05), cause (P10, TI04, TI05) and weather (TI03).
- **Questions first.** Each question was written as a newsroom question before its pitfalls were looked up in the data. The traps come from profiling the columns each question uses (`gold-draft/profile.json`).

How the set was checked (`gold-draft/validate.py`, section 0):

- **Wording.** No exact match with any of the 61 existing texts: pilot K1–I1, E006 P1–P10, E002 Q01–Q08, E009 rephrasings, E011 TA01–TA20 and TI01–TI05. The highest similarity (difflib ratio) is **0.673**, TB02 against TA03, which is below E011's maximum of 0.74. Within the new set, the highest is 0.744 (TJ02 vs TJ03), because the two share the required ending.
- **Subject.** No question repeats an existing subject. Each one uses road users, vehicle types, factors, places or time cuts that earlier questions did not: buses, the road-rage factor, the cross-street and off-street fields, the November clock change, the first half of the year, area-level change, ambulances and fire trucks, age, cost, and other cities. Closest neighbours, for the team to check:
  - TB06 uses borough and ZIP, as TA11 and TA13 do, but asks where crashes change, not which area is worst.
  - TB05 and TJ03 count deaths per year, as P1, K1 and TI04 do, but for a different time cut or comparison.
  - TB01 and TB07 are vehicle-type questions like TA05, TA10, TA14 and TI01, but about other types.
- **Format.** Runner format `{id, base, type, text}` with `base = id`. Fields starting with `draft_` are notes, ignored by `run_pilot.py` and `score_runs.py`. `draft_traps` and `draft_required_statement` are checked to equal the draft gold.

## Run (only after the prompt change is final and the gold is approved)

Same harness and command as `E011-generalisation/README.md`, with `POPPY_EXP=E012-heldout` and `POPPY_QSET=experiments/E012-heldout/questions.json`. Before any score is compared, the gold must be merged into the canonical standard, with a new hash in `FROZEN.md` (see `gold-draft/REVIEW.md`, integration steps).

## Files

| File | What |
|---|---|
| `questions.json` | the 10 questions |
| `gold-draft/REVIEW.md` | how the gold was built, design rules, coverage, decisions needed |
| `gold-draft/build_gold.py` | generator; every reference value and every number in a trap item comes from its SQL |
| `gold-draft/gold_readings.json` | 10 entries in the canonical scorer schema |
| `gold-draft/spec.json` | review spec per question (interpretations, terms, limitations, columns profiled, decisions, pending string-key readings) |
| `gold-draft/facts.json`, `profile.json`, `queries.sql` | facts quoted in trap items; column profiles by year and code / window inventories; all 98 queries |
| `gold-draft/validate.py`, `validation.txt` | local validation, no LLM call: 395 checks, 0 failures |

## Provenance: files read to write this set

Read (allowed inputs):
- `experiments/E011-generalisation/README.md`, `questions.json`
- `experiments/E011-generalisation/gold-draft/REVIEW.md`, `build_gold.py`, `validate.py`, `validation.txt`, `facts.json`, `merge_gold.py`, `spec.json` (structure and one entry), `queries.sql` (first entries)
- `experiments/E011-generalisation/headline.py`: a grep for `TR01C` and its first 25 lines, to see how the auxiliary TR01C item is kept out of the headline. No result file was opened.
- `experiments/E007-pilot-prompts/gold_readings.json`: the trap catalog, with the item texts of K1–I1 and of the merged E011 entries. Read through a script that printed trap ids, items and reading shapes.
- `experiments/E007-pilot-prompts/SCORING.md`, `pilot_questions.json`, `FROZEN.md` (hash lines and the 2026-11-19 / 2026-12-03 entries)
- `docs/scenario-data-v1.md`
- `experiments/E002-baseline/questions.json` (E002 Q01–Q08) and `experiments/E009-enumerate/questions.rephrasing.json`
- `experiments/E006-mimo-screen/common.py`: only the P1–P10 question texts, found with grep. The task named `experiments/E006-mimo-screen/questions.json` and `experiments/questions.json`, but neither file exists.
- `scripts/score_runs.py`: gold loading, `DATA_FACTS`, `norm_key`, `gold_match`, `tolerance`, `gold_columns`, `grader_items`, `grader_prompt`, `ALL_ITEMS` and `silent_error`. `validate.py` imports it without writing bytecode.
- `AGENTS.md`, which the harness displayed.
- `data/processed/nyc_crashes.parquet`, read-only through DuckDB (`build_gold.py`) and pandas (`validate.py`).
- Directory listings, file names only: `experiments/`, `E011-generalisation/`, `E007-pilot-prompts/`, `E006-mimo-screen/`, `E002-baseline/`, `data/processed/`.
- At the end, one listing of modification times, file names only, across the repo outside this folder. It confirmed that no file outside `E012-heldout/` was changed by this work; no content was read.

Not read: anything under any `results/` or `runs/` folder; any `ITERATIONS.md`, `SUMMARY.md`, `EVOLUTION.md`, `ABLATION.md` or `PREREG.md`; `E011-generalisation/metric-dg1/`, `tr01-rejudge/`, `diagnosis/`, `headline_report.txt`; `E007-pilot-prompts/prompts/` (including `D_enumerate*.md`); `run_pilot.py`; `E006-mimo-screen/REPORT.md`; any `/private/tmp` file other than this session's own scratch queries. The session context showed the one-line index of the user's project memory; no memory file was opened. No agent, LLM or grader was called. No git command was run.
