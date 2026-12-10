*Filled from `report.json` (e012) by `fill_drafts.py`; statement: SUPPORTED.*

# Poster draft (due 12/7): dev numbers final; E012 placeholders filled by script

Layout and figures: `docs/report/poster/build_poster.py` → `poster/poster.pdf` (48 × 36 in). After E012: `bash docs/report/regenerate_all.sh` fills every E012 and M2 placeholder (names in double braces) and picks the headline version. Outward names only: D v2, v3, v4, check before the filter, denominator caution, conclusion guard, recording-change rule, required caveat field, kept base, round-3 candidate (dev numbers), final harness (the round-3 candidate on E012). Every dev number is from `experiments/E011-generalisation/analysis/master_table.md` (one scoring view: g8.3 with TR01, TR04 and TR06 re-judged) or the file named beside it. Tags: [obs], [inf].

---

## Title
**Checking every step: an eval layer that caught our agent getting worse**

## Headline sentence: two versions, fixed before E012 (`docs/report/e012_numbers.py`)
- **If E012 supports generalisation (pre-registered statement SUPPORTED):** Guided by a per-step eval layer, our final harness lowered a data-analysis agent's silent errors on 10 held-out questions (9 in the headline) from 63% to 38% (−25 points [−52, −1]), without the agent going quiet on its answer (direction given over the asked years: 77% vs 87%).
- **If it does not (NOT SHOWN or REFUTED):** A per-step eval layer caught our own "improvement" making a data-analysis agent worse, and guided a rule that cut silent errors on development questions from 76% to 31%; on 10 held-out questions (9 in the headline) the final harness lowered them but narrowed the question more often (63% → 38%, −25 points [−52, −1]), so we do not claim that it generalises.
- Before E012 (current poster): Guided by a per-step eval layer, one general rule lowered a data-analysis agent's silent errors from 76% to 31% in one same-day development test (7 questions × 2 reps; −45 points [−59, −27]) without the agent going quiet on its answer. Held-out test: [E012].
- Chosen automatically: Guided by a per-step eval layer, our final harness lowered a data-analysis agent's silent errors on 10 held-out questions (9 in the headline) from 63% to 38% (−25 points [−52, −1]), without the agent going quiet on its answer (direction given over the asked years: 77% vs 87%).

## Setup strip
Vague newsroom question → agent (GPT-6 Luna, 50 steps) writes several framed options, each a chart + answer → eval layer: gold trap items, machine checks, LLM grader, blind re-judge readers, DG-1 ("did it give the direction?"), question fidelity ("did it answer the years asked?"). NYC crash records 2013–2025.

---

## Finding 1 — Silent errors are common; one general rule removed many (dev)
- A silent error looks fine but fails a check a careful analyst would make: an undisclosed data limit, an unsupported claim, an unsourced number. [definition]
- D v2: 82% of options on the 7 shared dev questions (one run, 12-03). Round-3 candidate: 31% (round 3) and 30% (round 4). These are different runs, so not a same-day comparison. [obs]
- The one same-day test of the last rule: kept base 76% → round-3 candidate 31%, −45 points [−59, −27]; direction over the asked years 79% → 100%. 7 dev questions × 2 reps, the questions the rule was written from. [obs]
- **Figures:** `figs/fig1_silent_error_by_arm.png` (dot + CI per prompt, one view), `figs/fig3_tradeoff.png` (silent-error vs asked-years direction).

## Finding 2 — Our eval caught our own "improvement" making things worse
- v4 added a conclusion guard against overclaiming. Removing it changed silent-error by −4 points [−27, +21]: silent-error could not see what it did. [obs]
- DG-1 could. Answers giving the direction on Time questions: D v2 84%, v4 18% (12-03); same-day ablation 4% with the guard, 96% without. [obs]
- We dropped it. Two later candidates were rejected the same way: a wording that narrowed the years asked (asked-years direction 95% → 30%), and a required caveat field (61% vs 78%, CI −32 to 0; past the pre-registered 10-point limit). [obs]
- **Figure:** `figs/fig2_overcaution_regression.png` (84% → 18%; 4% vs 96%).

## Finding 3 — Measure the measurement
- **Run noise.** The same prompt, simply run again, moved silent-error by up to 14 points (11-19 → 12-03) and asked-years direction by up to 22 (two sessions on 12-04). So every comparison runs side by side in the same blocks. [obs] `figs/fig4_run_noise.png`
- **Grader error.** Of 235 judged recording-change misses, 69 (29%) were the grader's on re-judgement, not the agent's. The re-judges are LLM readers; a blind human check of 60 items found the chosen scorer agreeing on the re-judged recording-change items on 19 of 20 (TR01 10/10, TR04/TR06 9/10; g8.3 alone 6/20). [obs; M2] `figs/fig5_miss_localisation.png`
- **Where agent misses come from.** When the agent found a data problem but did not write it down, the strongest correlate was a rule tying that finding to the conclusion: 73% missed without one, 6% with one (across prompt versions, so not a proven cause). [obs; inf] `figs/fig6_l1b_rule.png`

## Held-out panel — E012
- 10 new questions (9 in the headline) frozen before the last change; D v2, kept base, final harness; 2 reps; same blocks; one scoring view (g8.3 + re-judged recording-change items); rules fixed in advance (`E012-heldout/PREREG.md`).
- Silent-error: D v2 27/43 = 63%, kept base 28/40 = 70%, final 15/40 = 38%. Final − D v2 −25 points [−52, −1]; final − kept base −32 points [−55, −12].
- Direction given over the asked years: D v2 77%, final 87%. Recording-change rule, gate 4: PASS.
- Pre-registered statement "the final harness generalises": **SUPPORTED**. Reported as it is; no re-run.
- **Figure:** `figs/fig7_e012.png` (stub until `regenerate_all.sh`).

## Side boxes
- **The discipline that followed.** Four gates for any change: (1) general wording, no column, year or value; (2) an ablation shows it is needed; (3) no harm to "did it answer"; (4) passes the held-out set. Rules and file hashes registered before every run.
- **What we would tell another team.** Pair every error metric with a metric of whether the question was answered. Fix the success rule before the run, and run what you compare side by side. Check the checker.

## Limits (footer)
One model, one dataset; 7–25 questions per comparison, 1–2 reps; LLM judges with a 60-item human check; dev questions reused across rounds; gold and traps written by us; E012 is the only held-out evidence for the last rule. Full section: `docs/report/limitations.md`.
