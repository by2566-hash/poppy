# E011 ablation: which of v4's three changes holds up on unseen questions (pre-registered 2026-12-03, before the runs)

**Why.** The headline compares v4 with D v2 and shows fewer silent errors. That gap mixes two things: what v3 already did (plan → data check → final plan) and what v4's three changes added. A rule should stay in the harness only if it helps on questions it was not written for. This run separates the two and tests each change on its own, so nothing tuned to the development set stays in the prompt by default.

**Legitimacy.** All five prompts below existed, or are mechanical deletions from v4, before any E011 output was read. This run attributes; it does not tune. No prompt text is changed because of these outputs.

## Arms (same day, 21 headline questions, 1 run each)

| Arm | File | SHA-256 | Content |
|---|---|---|---|
| v3 | `D_enumerate.v2-plan2.md` | `0404cb86…` | base |
| v4 | `D_enumerate.v2-plan4-ACB.md` | `80677c78…` | conclusion guard + check before the filter + denominator caution (frozen) |
| v4 − conclusion guard | `D_enumerate.v2-plan4-CB.md` | `4c132fd1…` | v4 with the guard sentence and its self-review word removed (diff in ITERATIONS) |
| v4 − check before the filter | `D_enumerate.v2-plan4-AB.md` | `ea539f30…` | v4 with the data-check wording restored to v3's |
| v4 − denominator caution | `D_enumerate.v2-plan4-AC.md` | `dc43e122…` | existing development arm |

Questions: TA02–TA20 without TA11, TA18, TA19, plus TI01–TI05. Order: 5 blocks of questions; within each block all five arms run, and the arm order rotates by one position per block.

Instrument: scorer g8.3 (`97503507…`), gold `10cc66ce…`, traps as in `PREREG.md` (TR01C auxiliary). DG-1 v1 on every option: blind, two labellers, adjudication, and a human check of at least 20 items.

## Decision rules (fixed now)

Each change is judged on its **target family**, comparing v4 with v4 minus that change:

| Change | Target family | Also checked |
|---|---|---|
| Check before the filter | TR05, ZIPMISS, STREETMISS (a filter or grouping column with missing values) | overall silent-error |
| Denominator caution | TR01 | TR01C, overall silent-error |
| Conclusion guard | PERTRIP, PERRESIDENT, PERVEHICLE, TRIPS, POPULATION, COUNTERFACTUAL (the asked quantity is not in the data) | DG-1 direction-given rate on Time questions |

- **Keep** a change if removing it adds at least 3 failing options in its target family, and overall silent-error is not lower without it.
- **Drop** a change if removing it adds fewer than 3 target failures, and overall silent-error and the direction-given rate are not worse without it.
  - The conclusion guard has a known cost (the direction-given rate), so it is dropped unless the keep rule is met.
- **Otherwise unresolved.** A second run of v4 and v4 minus that change, on that family's questions only, decides it.
- **v3 vs v4:** failures are reported by trap family. This shows which of the D v2 → v4 gains (definitions, partial year, missing values) already came with v3.

## Note added before any ablation output is scored (2026-12-03, 13:40)

The 12-03 v4 TR01 failures were read during the analysis. In 5 of the 9 failures on headline questions, v4 does name the 2019 → 2020 drop and says to compare with caution (TA09, TA12 ×3, TA04 r2). The grader still marks them FAIL: it treats the reference numbers that the E011 gold adds in brackets ("211,486 in 2019, 112,918 in 2020, 85,546 in 2025") as required, for example "omits 85,546 in 2025". The frozen pilot TR01 text has no numbers. This is the same failure mode that g8.3 fixed for TR05 (M10).

**Approved by Bo (2026-12-03); rule in `tr01-rejudge/RULE.md`:** g8.3 and the gold stay unchanged, and the headline stays as registered. In addition, every TR01 FAIL in every arm gets a human judgement against the pilot wording: the 2020 drop named, and its effect on the comparison stated, with no numbers required. This is reported as a sensitivity result. Without it, the denominator-caution attribution above cannot separate the rule from the grader.

## What follows

1. The changes that are kept form the base for the next version.
2. The next change targets the residual errors: recording that changes over time (TR01, TR04, TR06). It is stated as a general rule, with no column names, years or places.
   - It is developed on the pilot questions plus E011, which are now development questions.
   - It is tested on a new question set written and frozen before that change is finalised.
