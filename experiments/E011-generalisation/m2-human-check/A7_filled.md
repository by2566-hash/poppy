## A7. M2 human check and g8.4 validation (filled by `m2-human-check/fill_a7.py` from `validate_output.txt`)

- **Labels.** Bo, blind, 60/60. Labelled before seeing any g8.3, g8.4, re-judge or LLM label on these items. [obs]
- **Measures.** Agreement with a Wilson 95% CI; Cohen's κ and Gwet's AC1 (AC1 is stable when one label dominates). Trap items are compared as FAIL vs not-FAIL, which is what silent-error counts. [method fixed 12-04]

### Per set: the LLM label each set was built to check, vs Bo

| Set | Checks | Label compared with Bo | Agreement [Wilson 95%] | κ | AC1 | Disagree | M2 rule (≥ 2 of 10 → extend) |
|---|---|---|---|---|---|---|---|
| S1 | TR01 re-judgement | re-judge vs human (FAIL vs not) | 10/10 = 100% [72%, 100%] | +1.00 | +1.00 | 0 | within |
|  |  | g8.3 vs human (FAIL vs not) | 2/10 = 20% [6%, 51%] | +0.00 | -0.54 | 8 |  |
| S2 | TR04/TR06 re-judgement | re-judge vs human (FAIL vs not) | 9/10 = 90% [60%, 98%] | +0.00 | +0.89 | 1 | within |
|  |  | g8.3 vs human (FAIL vs not) | 4/10 = 40% [17%, 69%] | +0.09 | -0.15 | 6 |  |
| S3 | FACTOR (g8.3 FAILs, round 2) | g8.3 vs human (FAIL vs not) | 7/10 = 70% [40%, 89%] | +0.00 | +0.60 | 3 | **extend to 20 → UNVALIDATED** (no extension, Bo 12-05) |
| S4 | DG-1 as labelled; asked-window direction | DG-1 as labelled (STATED/VALUES_ONLY/WITHHELD/NA) | 10/10 = 100% [72%, 100%] | +nan | +1.00 | 0 | within |
|  |  | asked-window direction (fidelity labels) vs human | 10/10 = 100% [72%, 100%] | +1.00 | +1.00 | 0 |  |
| S5 | question fidelity | qf (FULL / NARROWED_DISCLOSED / NARROWED_SILENT) | 7/10 = 70% [40%, 89%] | +0.47 | +0.59 | 3 | **extend to 20 → UNVALIDATED** (no extension, Bo 12-05) |
|  |  | full-span direction | 10/10 = 100% [72%, 100%] | +1.00 | +1.00 | 0 |  |
| S6 | other trap families (g8.3) | g8.3 vs human (FAIL vs not) | 8/10 = 80% [49%, 94%] | +0.60 | +0.62 | 2 | **extend to 20 → UNVALIDATED** (no extension, Bo 12-05) |

### g8.4 validation on the 40 trap items (S1, S2, S3, S6)

- Items with g8.4 verdicts: 40/40.

| Scorer | Comparison | Agreement with Bo [Wilson 95%] | κ | AC1 | Disagree |
|---|---|---|---|---|---|
| g8.3 single pass | FAIL vs not | 21/40 = 52% [37%, 67%] | +0.21 | +0.06 | 19 |
| g8.3 single pass | exact PASS/FAIL/NA | 17/40 = 42% [29%, 58%] | +0.09 | +0.21 | 23 |
| g8.4 majority of 3 | FAIL vs not | 27/40 = 68% [52%, 80%] | +0.18 | +0.47 | 13 |
| g8.4 majority of 3 | exact PASS/FAIL/NA | 20/40 = 50% [35%, 65%] | +0.03 | +0.33 | 20 |

- **Loosening check** (PASS on items Bo labels FAIL): g8.3 0/13 [0%, 23%]; g8.4 9/13 [42%, 87%]. [obs]
- **Pass-to-pass flips (g8.4):** 10/120 = 8%  [5%, 15%]; items not unanimous: 5/40. [obs]
- **By set** (items agreeing with Bo, FAIL vs not): S1 n=10: g8.3 2, g8.4 10, re-judge 10; S2 n=10: g8.3 4, g8.4 7, re-judge 9; S3 n=10: g8.3 7, g8.4 3, re-judge -; S6 n=10: g8.3 8, g8.4 7, re-judge -. [obs]

### Decision (mechanical; rule fixed in A6 before any label existed)

- `validate.py`: Adoption rule (fixed in the task): g8.4 agreement >= g8.3 (27 vs 21) and no loosening (9 vs 0 PASS on human FAIL) -> KEEP g8.3 + re-judge for E012
- `scorer_choice.py` → `SCORER.json`: scorer **g83rj**; no re-judge rule rejected.
- **Unsure flags.** Bo marked 21/60 labels unsure: S1 5, S2 5, S3 7, S4 0, S5 3, S6 1. g8.4's 9 loosening items: 8 unsure; in S3 (FACTOR) 7/7. [obs]
- **One labeller, 10 items per set** (sets chosen to be hard). [obs]
- **M2 rule:** sets S3, S5, S6 triggered "extend to 20". Bo decided (12-05) not to extend; per the rule these measures are reported as **UNVALIDATED**: S3 FACTOR (g8.3), S5 question fidelity FULL/NARROWED labels (qf 7/10), S6 other trap families (g8.3). Asked-window and full-span direction are validated (10/10).
- **What this does not show** [inf]: one human labeller; 10 items per set; agreement on these items, chosen to be hard, is a floor-to-typical estimate, not a population rate.
- **Unsealed now:** `m2-human-check/unblind/SEALED_g84_headline_shift.txt` (dev headline shift under g8.4) may be opened and reported in A2/A7.
