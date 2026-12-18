# E011 round 3: recording-change rule, asked-window wording (pre-registered 2026-12-04, before any run)

Part of the pre-freeze review (`PREFREEZE.md`, requested by Bo via his other session: `docs/prompts/prefreeze-review-prompt.md`). Development data only (E011); E012 is not touched. Budget: 3 smoke units + 28 units, within the review's limit of ≤30 per run and ≤80 in total.

## Why

- **Round 2 result.** The recording-change rule kept every condition registered in `ROUND2.md` as labelled. But 20 of 31 options in the rule arm moved the comparison window to 2016/2017–2025; none did in the base arm.
- **DG-1 under its own definition.** Read by `metric-dg1/RULE.md` §2, the Time comparison is between the first and last year of the asked window, 2013 vs 2025 in `metric-dg1/e011/TRUTH_TABLE.md`. On that reading the rule arm's direction-given rate on Time questions is 30%, against 95% for base: rule − base = −0.65 [−0.81, −0.44] (`analysis/prefreeze_stats.txt`). That breaks the 10-point DG-1 condition (gate 3).
- **Where the narrowing comes from.** The rule's interpretation sentence offers "either limits the comparison to years recorded the same way or says …". Limiting the years was taken as a replacement for the asked comparison.

## Arms

| Arm | Prompt | sha256 |
|---|---|---|
| base | `D_enumerate.v2-plan4-CB.md` (unchanged) | `4c132fd1…` |
| asked-window rule | `D_enumerate.v2-plan5-CBTW.md` (new) | `7ff11fa9…` |

The asked-window rule is the round-2 rule with one sentence changed:

| | Interpretation sentence |
|---|---|
| Round 2 | "… names the column, the years and the change (from the check file), and either limits the comparison to years recorded the same way or says that a change across those years can come from how the column was recorded and not from the outcome." |
| Round 3 | "… names the column, the years and the change (from the check file) and says that a change across those years can come from how the column was recorded and not from the outcome. The answer still compares the years the question asks about; a comparison limited to years recorded the same way may be added to it, never put in its place." |

- The data-check sentences are unchanged.
- **Gate 1.** A scan of the changed lines finds no column names, years, values or places.

## Questions, runs

- **Questions.** The same 7 as round 2: TA03, TA04, TA05, TA14, TA16, TI01, TI03.
- **Reps.** 2 per arm: 2 × 7 × 2 = 28 units. Label tag `1204r3`.
- **Smoke test.** 3 units of the asked-window rule (TA05, TI01, TI03; tag `1204r3smoke`), excluded from analysis.
- **Runner.** Same settings, blocks and rotation as round 2: concurrency 3; block 1 is TA03, TA04, TA05, TA14; block 2 is TA16, TI01, TI03. Arm order alternates within blocks and between reps; rep 2 runs after rep 1.

## Scoring

- **g8.3, unchanged.**
- **TR01 re-judged** with `tr01-rejudge/RULE.md`, and **TR04/TR06 re-judged** with `tr0406-rejudge/RULE.md`. Both are primary, as in round 2. Two blind readers each.
- **DG-1 as labelled**, with `metric-dg1/RULE.md` and two blind labellers, on the Time questions TA03, TA04, TA14, TA16.
- **Question fidelity and full-span direction**, with `metric-fidelity/RULE.md` v0 and two blind labellers, on all options.
  - `direction_full_span` is the asked-window DG-1. "Full span" means from the year the question names, or from 2013 if it names none, to 2025, which matches the frozen truth table.
- **Gold-check coverage** (share of options with `no_key`) is reported per arm.

## Decision rule (fixed before any run)

The asked-window rule is the candidate for the final harness only if all of these hold against base in this run:

1. **Target family.** TR04 + TR06 failing options (re-judged) are at least 3 fewer, summed over both reps.
2. **Same direction in both reps.** There are fewer target failures in each rep; a tie in either rep fails.
3. **Silent-error.** Headline silent-error, with TR01 re-judged, is not higher than base.
4. **DG-1 (gate 3).** Time-question DGR under the asked-window reading (`direction_full_span`) is no more than 10 points below base. DG-1 as labelled is also reported.
5. **Fidelity.** NARROWED_SILENT options are no more than base + 1.
6. **TR01.** Failing options (re-judged) do not rise by 3 or more.
7. **Steps.** Step-limit hits are no more than base + 2.
8. **FACTOR.** Failing options under g8.3 do not rise by 3 or more. If this guard is tripped, those items go to the human check before any decision, because the round-2 diagnosis found that g8.3's FACTOR verdict tracks the literal word "police".

How the results are read:
- **Conditions 2–8 hold but 1 fails.** The round-2 gain depended on narrowing the window. This is reported, and Bo decides.
- **Condition 4 fails.** The rule still lowers the direction-given rate even with the asked-window wording. It does not enter the harness, and Bo decides.
- **All hold.** The asked-window rule replaces the round-2 wording as the candidate. It enters the harness only after it passes E012 (gate 4).

## What this run cannot show

- **Development evidence only.** The rule and its rewording were both written from E011 outputs.
- **Small and noisy.** There are 7 questions and 2 reps. Between its two reps in round 2, the rule arm moved from 65% to 43% silent-error.
- **The judges are LLMs.** Human checks are pending (`PREFREEZE.md`).
