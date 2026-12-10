# Claim check of the writing package (2026-12-05)

An independent reader (a sub-agent given the documents and the record files, not my conclusions) checked about 250 numbers, 31 hashes and about 70 claims in `decision_log.md`, `outline.md`, `poster_draft.md` and `blog_draft.md`. It read nothing under `unblind/`, no g8.4 verdict and no E012 gold. Every number traced to a file. The problems were scoring view, wording stronger than the CI, naming, and a few counts.

Below, each correction and where it was applied. New primary-view figures come from `experiments/E011-generalisation/analysis/master_table.py` (bootstrap over questions, 4,000 draws, seed 1).

| # | Finding | Correction | Files |
|---|---|---|---|
| 1 | The "22 points" asked-window swing was called day-to-day, but rounds 3 and 4 both ran on 12-04, in different sessions. | Now "run-to-run (session) noise; 22 points between two sessions on the same day; 14 points silent-error 11-19 → 12-03". The same-block rule is stronger for it. | master table, PROTOCOL, PREREG, `report.py`, limitations, poster, blog, outline, decision log Note 6, PREFREEZE A5 erratum |
| 2 | +16 [+4, +29] same-prompt noise had no view named. | Labelled as the TR01-re-judged view; primary view +12 [−4, +27] added. | decision log S1, H8, Note 6 |
| 3 | Ablation CIs (−4 [−23, +18], +7, +3) came from the TR01-only view without saying so. | Primary view added: guard −4 [−27, +21], check before the filter +11 [−10, +33], denominator caution +3 [−15, +23]. No CI excludes 0. | decision log H5–H7, outline, poster, blog |
| 4 | Poster: "one rule at a time, each tested in a same-day ablation, brings the final harness to 31%". v3 was never ablated, and 82% → 31% crosses runs. | Now "the one same-day test of the last rule: 76% → 31%"; 82% and 31% are labelled as different runs. | poster draft and poster |
| 5 | Blog: "partly because it no longer made claims" and "rewards saying less" contradict `metric-dg1/README.md`, where v4's lower silent-error was not bought by saying less. | Now "silent-error is blind to saying less"; the README's evidence is cited. | blog, outline, poster |
| 6 | Required caveat field: "lowered silent-error" and "cost answers", but both CIs reach 0. | Now "21% vs 30%, CI −18 to 0, not clearly lower; DGR 61% vs 78%, CI −32 to 0, past the pre-set 10-point limit". | poster, blog, outline, decision log H11 |
| 7 | The headline "cut silent errors 76% → 31%" was causal and unscoped. | Now "lowered … in one same-day development test (7 questions × 2 reps)". | poster, poster script |
| 8 | Decision log Note 4 said "Five" but listed four. H5 was dropped by gate 2, not by silent-error alone. Outline said the guard failed gate 3 only. | Now "Four"; H5 dropped by the ablation rule, with DG-1 showing its cost; outline says gates 2 and 3. | decision log, outline |
| 9 | "The same arm read 47%, 30% or 21%." 21% is another arm. | Corrected. | outline |
| 10 | Naming: "final harness" was used for dev numbers; the outline used E012 arm letters (C − A); file names appeared in the Test column. | Dev numbers now say "round-3 candidate". E012 arms are named, not lettered, in outward text. File names in the Test and Record columns are allowed and stated in the log's header. | poster, outline, decision log |
| 11 | "10 held-out questions": the headline uses 9. | Now "10 (9 in the headline)". | poster, blog, both headline versions |
| 12 | Decision log H13 and S16 still said "pending" or "proposed". | Now "approved by Bo, 12-04". | decision log |
| 13 | H10 said "replicated". Only the level was reproduced, and DGR fell 100% → 78%. | Now "level reproduced; DGR 100% → 78%". | decision log |
| 14 | L3 (grader-error) counts rest on LLM re-judgement. | Tagged "[unk until M2]". | poster, blog, outline, decision log Note 7 |
| 15 | "Deciding factor" / "depends on" for L1b is an observational comparison across arms. | Now "strongest correlate, not a proven cause [inf]". | poster, blog, outline |
| 16 | "A 14-point swing is real", but its CI includes 0. | Now "can move 14 points between runs". | blog |
| 17 | E012 provenance omitted that a script printed E012 trap counts (7/2/1). | Disclosed. | blog, outline, limitations |
| 18 | Minor items. | "Ten runs" → "ten arms"; "4 arms with the caution" → "5 E011 arms, 0–3"; S13 TR06 "9 → 1" split into base vs field and the field arm's own 6 → 1; "rejected more than accepted" → "3 of 6 rejected"; the motivating number is now labelled (82% one run; 42–50% pilot); TA01 dev status noted. | decision log, blog, outline |

**Checked and correct, no change.** Hashes 972fad72 (E011 `PREREG.md`), dafc1c25 (`metric-fidelity/RULE.md`) and 29daed0d (`round4/score_dc.py`) match their files. They were only absent from the reader's allowed file list.

**Not changed.** `ROUND2.md` (frozen) keeps its "4 arms" count. The decision log corrects it.
