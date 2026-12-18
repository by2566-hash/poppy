# E011 round 4: required caveat field (pre-registered 2026-12-04, before any run)

Requested by Bo (via his other session) in `docs/prompts/g84-and-round4-prompt.md`, after the pre-freeze review (`PREFREEZE.md`). Development data only (E011); E012 is not touched. Budget: 3 smoke units + 28 units. Pre-freeze runs used so far: 31 of 80; after this round, 62.

## Hypothesis

- **Observation (PREFREEZE §2b).** For recording change, about 71% of judged misses are agent behaviour (L1). Most are L1b: the agent's check found the change, but the written output does not state it.
- **H4.** A required, structured per-option field, filled from the check, carries what the check found into the written output. Prose instructions alone have not done this reliably.
- **H4b (secondary).** The field also makes the answer and interpretation state the issue more often.

## Arms

| Arm | Prompt | sha256 |
|---|---|---|
| base (round-3 candidate) | `D_enumerate.v2-plan5-CBTW.md` (unchanged) | `7ff11fa9…` |
| + required caveat field | `D_enumerate.v2-plan6-CBTWdc.md` (new) | `f011ca52…` |

The new prompt is the base with two changes:
- one added passage after the recording-change sentences: "Each framing also lists its data caveats in options.json (field data_caveats, below): every data-quality or recording issue that its data check found and that bears on this framing's answer, each with the column, what the check found (with the years when it differs between years, from the check file) and how it limits the answer. If the check found none, the list is ["none found"]."
- one added field in the options.json template: `"data_caveats": [{"column": …, "found": …, "limits": …}, …] or ["none found"]`.

**Gate 1.** A scan of the added lines finds no question ID, year, column name, value or place. The only underscore is the field's own name.

## Does the grader see the field? No, not without a wrapper

- **Observation.** g8.3 (`scripts/score_runs.py`, `load_units`) passes only fixed fields to the grader: `metric`, `denominator`, `grouping`, `chart_type` and `probability` as DECLARED FRAMING, plus `answer` and `interpretation`.
- The runner (`run_pilot.py`, `parse_options`) also keeps only those fields in `meta.json`. `data_caveats` survives only in `out/options.json`.
- So under unchanged g8.3, the new field is invisible.

**Scoring views (both pre-registered):**
- **Primary: field visible.** `round4/score_dc.py` reads `data_caveats` from `out/options.json` and passes it to g8.3 as one more DECLARED FRAMING line.
  - `score_runs.py`, the grader template, the items, the model and the rule "The DECLARED FRAMING fields are part of the output" are all unchanged.
  - Records go to `grader/g8.3dc-p1/` and `scores_dc.csv`.
  - Base-arm options have no field, so their prompt is byte-identical to g8.3 and the g8.3 verdict is reused.
  - This view treats the field as part of the option a reader sees. Whether the product shows it is Bo's call [unknown].
- **Alongside: field hidden.** Plain g8.3 (`scores.csv`). This tests H4b: did the prose change?
- **Re-judgement.** TR01 (`tr01-rejudge/RULE.md`) and TR04/TR06 (`tr0406-rejudge/RULE.md`), two blind readers each. Items show the field when the option has one (primary view).
- **DG-1 as labelled** on the Time questions, and **question fidelity with full-span direction** on all options. Two blind labellers each, as in round 3.
- **g8.4**, if frozen before grading, as a contrast only.

## Questions, runs

- **Questions.** The same 7 as rounds 2 and 3: TA03, TA04, TA05, TA14, TA16, TI01, TI03.
- **Reps.** 2 per arm: 2 × 7 × 2 = 28 units. Label tag `1204r4`.
- **Smoke test.** 3 units of the new arm (TA05, TI01, TI03; tag `1204r4smoke`), excluded from analysis.
  - Any rate limit, retry or incomplete unit → concurrency 1.
  - If no smoke option has a `data_caveats` field, the main run does not start and Bo is told.
- **Runner.** Same settings, blocks and rotation as rounds 2 and 3. Concurrency 3. Block 1 is TA03, TA04, TA05, TA14; block 2 is TA16, TI01, TI03. Arm order alternates within blocks and between reps.

## Decision rule (fixed before any run)

All counts are over headline options; "re-judged" means the TR01 and TR04/TR06 rules replace g8.3 on their items. Primary view unless stated.

The round-3 conditions, applied to the new arm against base:
1. **Target family.** TR04 + TR06 failing options (re-judged) are at least 3 fewer, summed over both reps.
2. **Both reps.** Fewer target failures in each rep; a tie fails.
3. **Silent-error.** Headline silent-error (TR01 re-judged) is not higher.
4. **DG-1 (gate 3).** Asked-window DGR on Time questions (`direction_full_span`) is no more than 10 points below base. DG-1 as labelled is reported.
5. **Fidelity.** NARROWED_SILENT ≤ base + 1.
6. **TR01.** Failing options (re-judged) do not rise by 3 or more.
7. **Steps.** Step-limit hits ≤ base + 2.
8. **FACTOR.** Failing options (g8.3) do not rise by 3 or more. If this guard trips, those items go to the human check.

Added for this round:

9. **L1b.** Judged recording-change misses (TR01, TR04 and TR06; re-judged) localised to L1b by `round4/localise_r4.py` are fewer in the new arm in each rep. These are misses where the signal is in the agent's values, code, check or plan but not in the written output.
10. **Field filled.** At least 90% of the new arm's options have a well-formed `data_caveats`. Well-formed means a non-empty list whose entries are either "none found" or have non-empty column, found and limits.

**How the results are read:**
- **All hold.** The required caveat field becomes the candidate. It enters the harness only after E012 (gate 4) and Bo's decision on showing the field.
- **Floor.** The base arm's TR04 + TR06 failures fell to 5 in round 3. If base has 4 or fewer here, condition 1 cannot be met. Conditions 1–2 are then reported as "no room"; the decision rests on 3–10 and goes to Bo.
- **Floor for condition 9.** If base has 0 L1b misses in a rep, condition 9 is "not testable" for that rep and the decision goes to Bo.
- **Condition 9 holds only in the primary view, with the prose unchanged in the hidden view.** The disclosure lives only in the field. That is reported as such; H4b is not supported.
- **Any of 3–8 fails.** The field does not enter the harness.

**Also reported, with no decision attached:**
- the field-hidden view of conditions 1, 3 and 9;
- the layer split (L1a, L1b, L1c, L3) of judged misses per arm, with question-cluster bootstrap CIs;
- output length per arm (median words of answer, interpretation and field);
- gold `no_key` coverage;
- the share of field entries that name a recording change across years.

## What this run cannot show

- **Development evidence only.** It uses the questions the recording-change rule was built from.
- **Small and noisy.** There are 7 questions and 2 reps, with single-pass g8.3 noise of about 10% on borderline items.
- **LLM judges.** The M2 human check is pending.
