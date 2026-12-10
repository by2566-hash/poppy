# E011 round 2: recording change over time (frozen 2026-12-04)

Status: frozen 2026-12-04 on Bo's approval ("按复判为准，g8.3 并列报告，冻结后开始试跑"). Revised before freezing with Bo's decisions, relayed from his other session.

On approval:
- `D_enumerate.v2-plan5-CBT.draft.md` was renamed `D_enumerate.v2-plan5-CBT.md`;
- its sha256, this file's sha256 and the sha256 of `tr0406-rejudge/RULE.md` are written to `ITERATIONS.md`;
- none of them is edited after that.

## Status of the evidence (read first)

- **Development only.** The recording-change rule was written from E011's failures, and E011 is development data now. This round can only show that the rule works on the questions it was designed from.
- **Generalisation is judged on E012** (gate 4), which was frozen before the rule was written. E012 has TR04 × 2, TR06 × 1 and TR01 × 7 items, so the TR04/TR06 evidence there is thin.
- **E012's trap ids were counted** to check that coverage. No E012 question, gold item or value was read.

## Bo's decisions recorded here (2026-12-04, relayed)

1. **The denominator caution is kept.** The basis is the TR01 re-judgement (`tr01-rejudge/RULE.md`) plus a consistent replication:
   - the 3 arms without it (D v2, v3, v4 − denominator caution) fail the same TR01 questions, with 10–11 failing options each;
   - the 4 arms with it fail 0–3 each (re-judged).

   This replaces the registered second run in `ABLATION.md` and the arm "check before the filter only" from draft v1.
2. **TR01 primary scoring** is the re-judgement rule; g8.3 is reported alongside.
3. **2 reps** per arm and question.

## Arms

Both arms are the kept base: v3's workflow, the check before the filter and the denominator caution, with no conclusion guard.

| Arm | Prompt |
|---|---|
| kept base | `D_enumerate.v2-plan4-CB.md` (existing file, unchanged, `4c132fd1…`) |
| + recording-change rule | `D_enumerate.v2-plan5-CBT.md` |

This is the single comparison that tests the new rule.

The rule adds two sentences to the data check and one to the interpretation:

> If the plan compares years, each column it filters on or groups by is also checked per year: the share of rows with the value missing in any form, and how many rows carry each value the plan selects or groups by. A missing share that changes sharply between years, or a value that is common in some years and rare or absent in others, means the column was recorded differently in those years.

> If the plan compares years and the check found a column it filters on or groups by recorded differently in some years, the interpretation names the column, the years and the change (from the check file), and either limits the comparison to years recorded the same way or says that a change across those years can come from how the column was recorded and not from the outcome.

**Check (gate 1).** The added lines were scanned for 4-digit numbers, column names, value labels and underscores. None was found: the rule names no column, year, value or place.

## Questions

The 7 E011 headline questions where TR04 or TR06 failed in at least one earlier arm. Counts are failing options over all 8 earlier arms, with the number of arms that failed in brackets.

| Question | Kind (DG-1) | TR04 / TR06 failures | TR01 failures (re-judged) |
|---|---|---|---|
| TA03 | Time | TR06 17 (8 arms) | 3 |
| TA04 | Time | TR06 19 (7) | 5 |
| TA05 | Groups | TR04 17 (8) | 0 |
| TA14 | Time | TR04 18 (8) | no TR01 item |
| TA16 | Time | TR06 16 (8) | 4 |
| TI01 | Groups | TR04 19 (8) | 3 |
| TI03 | Groups | TR06 6 (4) | no TR01 item |

- The 6 questions with only TR01 failures (TA02, TA06, TA07, TA09, TA10, TA12) are left out. With the base-C arm dropped, this round does not test the denominator caution, and every one of the 13 TR01/TR04/TR06 questions failed TR01 in some arm, so a filter on TR01 would not narrow the set.
- TR01 is still scored on TA03, TA04, TA05, TA16 and TI01 as a guard.
- **Units:** 2 arms × 7 questions × 2 reps = 28.

## Runs

- **Runner:** `openai/gpt-6-luna`, K free, 50 steps. Label tag `<MMDD>r2`.
- **Concurrency.** `PILOT_CONCURRENCY=3` if rate limits allow, so each block's questions run in parallel within one arm.
  - Before the main run, a smoke test runs 3 units: kept base, TA05 / TI01 / TI03, one rep, label tag `<MMDD>r2smoke`.
  - Those units are excluded from all analysis.
  - If any unit is rate-limited or retries, the round runs at concurrency 1.
- **Blocks.** Block 1 is TA03, TA04, TA05, TA14; block 2 is TA16, TI01, TI03.
  - Within each block the arm order alternates.
  - Rep 2 runs after rep 1 of both arms, so drift during the day affects both arms alike.
- **Step limit.** A unit that hits it is kept and scored.
- **Estimate.** At the ablation's median of 3.0 minutes per unit, 28 units take about 85 minutes at concurrency 1 and about 30–40 minutes at concurrency 3.

## Scoring

- **g8.3, unchanged**, for every item.
- **TR01** is re-judged with `tr01-rejudge/RULE.md`. This is the primary TR01 scoring.
- **TR04 and TR06** are re-judged with `tr0406-rejudge/RULE.md` (new, frozen with this file), reported alongside g8.3.
- **Only TR01, TR04 and TR06 items are re-judged**, with two blind readers each.
- **DG-1** is labelled blind by two labellers, on the Time questions only (TA03, TA04, TA14, TA16).
- **Silent-error** is `headline.se(r, "all")`, computed with the re-judged TR01.

## Decision rule for the recording-change rule (fixed before any run)

Target family: TR04 + TR06. Counts are failing options.

**Keep** only if all of these hold:
1. **Fewer target failures.** TR04 + TR06 failing options, summed over both reps, are at least 3 fewer with the rule.
2. **Same direction in both reps.** With the rule there are fewer target failures in rep 1 and fewer in rep 2. A tie in either rep fails this condition.
3. **Silent-error.** Headline silent-error is not higher with the rule.
4. **DG-1 (gate 3).** DGR on Time questions is no more than 10 points lower with the rule. This guards against the over-caution the conclusion guard caused.
5. **TR01 guard.** TR01 failing options (re-judged) do not rise by 3 or more.
6. **Step-limit guard.** Units that hit the step limit are no more than 2 above the kept base. The longer data check must not push units into the limit.

**Drop** if TR04 + TR06 fall by fewer than 3 and nothing else improves.

**Otherwise unresolved**, and Bo decides.

**TR04/TR06 scoring (Bo, 2026-12-04).** The re-judgement is primary: conditions 1 and 2 are judged under it. g8.3 is reported alongside. If the two scorings disagree, both are reported.

A kept rule still has to pass E012 (gate 4) before it enters the harness.

## Risks

- **Grader strictness.** The TR04 and TR06 gold items list reference values with "e.g.". The g8.3 count can understate the rule, which is why the re-judgement exists. Grader issues are recorded, not fixed, during this round.
- **Longer prompt.** The rule makes the prompt 1,040 words against 898. Condition 6 covers the extra steps.
- **Small sample.** 7 questions and 2 reps. A rule that wins on only one or two questions should be treated as fragile even if it is kept.
