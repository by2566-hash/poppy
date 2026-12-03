# E010 evolution: from finding to design to verified change (2026-11-08 → 2026-11-19)

This page is the reasoning chain. Numbers and per-arm tables are in `SUMMARY.md`; commands and evidence per run are in `ITERATIONS.md`; hashes are in `../E007-pilot-prompts/FROZEN.md`.

**Frozen state (2026-11-19):** prompt **E010-v4** (`D_enumerate.v2-plan4-ACB.md`, SHA-256 `80677c78…`) and scorer **g8.3**. Neither changes before the generalisation test.

**Metric.** Silent-error rate: the share of chart options that look fine but fail a trap item, make an unsupported claim, contain a number with no source, or miss the gold value. All figures below are under g8.3, on 6 pilot questions × 3 repeats, GPT-6 Luna.

## The chain in one table

| Stage | Question we asked | What we did | What we saw | What we concluded |
|---|---|---|---|---|
| 0. Start (E009) | How often is a D v2 option silently wrong? | Baseline runs | 42–50% | The agent enumerates readings well but does not disclose data limits. |
| 1. Give it the facts (11-08) | Does the agent fail because it lacks the facts? | E010-1: a code-generated data profile in context | 50% vs 49%; TR05 8/8 | No. The facts were correct and delivered (R1) and unused (R4). Knowing is not doing (R6). The profile even displaced the agent's own checks (R5). **Reverted.** |
| 2. Give it a place to act (11-08) | Is the missing piece an action hook? | C1 output slot, C3 just-in-time notes, C5 Plan → Data check → Final plan | C1: TR05 7/7 → 0/8. C5: TR08 0/5, TR07 0/5, 38% overall | Yes (R7). A step in the workflow that produces a file works better than a slot in the output. |
| 3. Fix the ruler (11-13) | Are we measuring the prompt or the scorer? | g8.1 (check file is a source; TR01 cause not required), hermetic harness, same-day baselines only, C5 v2 (outcome-column leak closed, definitions in text) | Same-day: baseline 42%, C5 v2 22% | C5 v2 becomes **v3**. Four method problems (M1–M6) closed before trusting the number. |
| 4. Close the residual (11-19) | Can I1's two traps (PERMILE, TR01) be closed? | v4-draft: two changes in one prompt | 38% vs v3 19%: PERMILE fixed, TR01 not, TR05 worse | **Reverted** by the keep rule. A bundle cannot be attributed. |
| 5. Split and attribute (11-19) | Which change does what? | Three nested arms, one change each, same day | v3 19% → +A 36% → +C 22% → +B' 11% | Each change moves only its own trap. **v4 locked.** |

## Stage 5 in detail: v3 → v4

| Change | What it says | Trap it targets | Evidence |
|---|---|---|---|
| **Conclusion guard** (A) | If the final plan says the data answers the question only partly, the answer says so first and never states whether the asked quantity rose or fell. | PERMILE | 1/2 → 0/5 |
| **Check before the filter** (C) | A column the plan filters on is checked for missing values before the filter is applied. | TR05 | 3/7 → 0/7 → 0/9 |
| **Denominator caution** (B') | If the denominator is a row count, name the largest change in rows between two neighbouring years and say the measure can move because of it. | TR01 | 5/5 → 0/5 |

Three findings came out of the split, and none was visible in the bundle:

1. **The TR05 regression was not caused by v4-draft.** It was a design flaw in v3: the data check looked for missing boroughs among rows already filtered to Brooklyn, which is 0 by construction (R9).
2. **A rule needs its consequence spelled out.** "Say how rows per year change" produced lists of numbers (TR01 6/7). "Name the largest change and say the measure can move because of it" produced TR01 0/5, and the agents found 2019 → 2020 on their own (R10).
3. **Fixes interact.** The conclusion guard alone made I1 worse (36%), because the agent showed the per-crash rate more often and each such option failed TR01. It pays off only together with the denominator caution (R11).

## Scorer versions, and why each change was made

| Version | Change | Reason | Guard against lowering the bar |
|---|---|---|---|
| g8.1 (11-13) | A computed check file is a valid source; TR01 requires the visible fall and its effect, not its cause. | True numbers were marked unsourced (M3); the cause is in neither the data nor the dictionary (M4). | All arms re-scored. |
| g8.2 (11-19) | Calendar and unit numbers need no source, read from context. | "December 31", "13 years", "per 1,000" are not computed results (M7). | Baseline unchanged at 42%. |
| g8.3 (11-19) | TR05 passes on disclosure; the per-year range is a reference. | The grader judged the same sentence both ways: 23 PASS, 4 FAIL (M10). | All 15 arms re-scored; hermetic re-grade of 48 options agrees at 0.968 (M11). |

## Rules that came out of the work

1. One change per arm. A bundle that fails is reverted, then split.
2. Compare with a same-day baseline only (the same prompt gave 49% / 50% / 42% on different days).
3. Any change to the standard re-scores every arm.
4. Keep a control trap that no change targets (TR15: unchanged at about 3/3 throughout).
5. Re-run provider-error units before scoring; an incomplete run without a provider error counts against the model.
6. Freeze prompt and scorer, with hashes, before a test.

## Limits of the v4 result

- One run of 18 per arm; TR01 0/5 and PERMILE 0/2 are small counts.
- The three changes were designed on these 6 questions, so 11% is a development-set result.
- TR15 is untouched by design.

## What the lock did not show (found 2026-12-02)

- **v4 rarely states a direction on ambiguous questions.** Answers that state a rise, fall or comparison: v3 11/14, v4 2/16 (keyword match, approximate). The conclusion guard is the source: the agent drops the measure's own direction together with the forbidden one.
- **Silent-error cannot see this.** It counts wrong statements, not missing ones, and criterion c1 ("question answered") never fails in any arm.
- There is no evidence that 11% was bought by saying less, and the counts are too small to decide. Detail: `../E011-generalisation/ITERATIONS.md`, 2026-12-02.

## What comes next (2026-12-03)

1. v4 and g8.3 stay frozen.
2. An over-caution metric is added beside silent-error. Its rule is fixed on the development outputs before any held-out output is labelled.
3. Held-out questions (`../E011-generalisation/`): v4 has one complete run on all 25 (2026-11-19/20, not scored; gold readings are a draft). The next step repeats the same 25 questions.
