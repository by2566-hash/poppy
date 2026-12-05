# M2 human check (blind), built 2026-12-04

The human reference for PREFREEZE.md §2 M2, and the reference for validating scorer g8.4. Bo labels blind, before seeing any g8.3, g8.4, re-judge or LLM label on these items.

**How to label:** open `M2_SHEET.html` in a browser, label all 60 items, press "Download labels" and save the file here as `bo_labels.csv`. The fallback is `M2_SHEET.md` + `labels_template.csv`. Do not open `unblind/` before labelling.

## Sets (10 items each; seed `m2-2026-12-04`; `build_sheet.py`)

| Set | Items | How chosen |
|---|---|---|
| S1 TR01 re-judgement | 8 g8.3 FAIL → re-judged PASS + 2 agreed FAIL | ablation, round 2, round 3 pools |
| S2 TR04/TR06 re-judgement | 7 flips + 3 TR04 passes whose window starts after 2013 | round 2, round 3, earlier-arm pools; the 3 from the round-2 rule arm |
| S3 FACTOR | every g8.3 FAIL in round 2 (10) | |
| S4 DG-1 as labelled | 5 STATED with a window starting after 2013 + 5 random | round 2 |
| S5 question fidelity | the 1 NARROWED_SILENT, 4 NARROWED_DISCLOSED, 5 FULL (≥ 1 TI03) | rounds 2 and 3 |
| S6 other trap families | 5 g8.3 PASS + 5 g8.3 FAIL, spread over families, excluding TR01, TR01C, TR04, TR06 and FACTOR | rounds 2 and 3 |

**Change from the M2 table in PREFREEZE.md.** S6 was "g8.3 verdicts agreed with re-judgement, random". It now samples other trap families, because g8.4 changes the judging of every trap item and needs at least a small check outside the re-judged families. Items where g8.3 and the re-judgement agree are still present: 2 agreed FAILs in S1 and 3 agreed PASSes in S2.

Display order: the 40 trap items (S1, S2, S3, S6) are shuffled together; then DG-1; then fidelity. Items show the written output (declared framing, answer, interpretation) and the first rows of the values table; the grader also sees code and the chart.

## Analysis once `bo_labels.csv` exists (`validate.py`)
- Per set: human vs LLM agreement with a Wilson 95% CI, Cohen's κ and Gwet's AC1.
- Rule fixed in PREFREEZE M2: 2 or more of a set's 10 items disagreeing with the human → extend that set to 20; if it holds, that measure is reported as unvalidated.
- g8.4 validation, on the 40 trap items: g8.3 (single pass) vs g8.4 (majority of 3) against the human labels, plus the pass-to-pass flip rate.
