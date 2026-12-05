# Poster draft (due 12/7) — dev numbers final, `[E012]` placeholders

Outward names only: D v2, v4, check before the filter, denominator caution, conclusion guard, recording-change rule, required caveat field, kept base, final harness. Every number is from `experiments/E011-generalisation/analysis/master_table.md` (one scoring view) or the file named beside it. Tags: [obs] observation, [inf] inference.

---

## Title
**Checking every step: how an eval layer caught our own agent getting worse, and what it took to make it better**

## Headline claim (one sentence)
Guided by a per-step eval layer, one general rule cut a data-analysis agent's silent errors on development questions from 76% to 31% in a same-day test without the agent going quiet on its answer; on 10 held-out questions, the final harness `[E012: lowered / did not lower]` silent errors against the original (`[E012] points [CI]`).

- Dev part [obs]: kept base 76% → final harness 31%, same day, −45 points [−59, −27] (round 3, 7 questions × 2 reps). Asked-window direction 79% → 100%.
- Held-out part: `[E012]`, reported whatever it shows (protocol fixed before the run).

## Setup strip (one line + small diagram)
Vague newsroom question → agent (GPT-6 Luna, 50 steps) writes several framed options with chart + answer → eval layer: gold trap items, machine checks, LLM grader, blind re-judge readers, "did it answer the direction?" (DG-1), "did it answer the asked window?" (fidelity). NYC crash data 2013–2025.

---

## Finding 1 — Silent errors are common, and specific general rules remove most of them
- D v2: 82% of options on 7 shared questions are silent errors (look fine, fail a check). [obs]
- Adding one general rule at a time, each tested in a same-day ablation, brings the final harness to 31% (round 3) and 30% (a re-run on round 4). [obs]
- Not every gain is kept: a required caveat field reached 21%, but cost answers (below). [obs]
- **Figure plan:** `figs/fig1_silent_error_by_arm.png` — dot + CI per harness, final harness highlighted. `[E012]` panel: the same three arms on held-out questions.

## Finding 2 — Our eval caught our own "improvement" making the agent worse
- v4 added a conclusion guard so the agent would not overclaim. Silent-error barely moved (−4 points [−23, +18]) [obs, `analysis/ablation_report.txt`].
- A second metric showed what it cost: answers that state which way the measure moved fell from 84% (D v2) to 18% (v4) on Time questions; in the ablation, 4% with the guard vs 96% without. [obs]
- We dropped the guard. Later, two more candidates that lowered silent-error were rejected for the same reason: a rule wording that quietly narrowed the years asked about (asked-window direction 95% → 30%), and the required caveat field (78% → 61%). [obs]
- **Figure plan:** `figs/fig2_overcaution_regression.png` (two panels: 84% → 18%; 4% vs 96%) and `figs/fig3_tradeoff.png` (silent-error vs asked-window direction).

## Finding 3 — Measure the measurement: noise, grader error and where misses come from
- **Run noise.** The same prompt on different days moves silent-error by up to 14 points and asked-window direction by up to 22. So every comparison runs in the same blocks on the same day. [obs] `figs/fig4_run_noise.png`
- **Grader error.** Of 235 judged recording-change misses, 69 (29%) were the grader's mistake, not the agent's; blind re-judging and a human check (`[M2]` items, agreement `[M2]`) keep the scorer honest. [obs, `localise/split.txt`] `figs/fig5_miss_localisation.png`
- **Where agent misses come from.** When the agent found a data problem but did not write it down, the deciding factor was whether a rule tied that kind of finding to the conclusion: 73% missed without such a rule, 6% with one. [obs, `analysis/l1b_diagnosis.txt`] `figs/fig6_l1b_rule.png`

## Held-out panel — `[E012]`
- 10 new questions, frozen 12-03; 3 arms (D v2, kept base, final harness) × 2 reps, same blocks; one scoring view; rules fixed before the run.
- Final − D v2 silent-error: `[E012]` [CI `[E012]`]; final − kept base: `[E012]`; asked-window direction: `[E012]`.
- Verdict on "the final harness generalises": `[E012: SUPPORTED / NOT SHOWN / REFUTED]`.
- **Figure plan:** `figs/fig7_e012_stub.png` → replaced by the E012 result.

## The discipline (side box)
Four gates for any change: **(1)** general wording, no column/year/value; **(2)** an ablation shows it is needed; **(3)** no harm to "did it answer"; **(4)** passes the held-out set. Pre-registered rules and file hashes before every run.

## Limits (footer, small)
One model, one dataset; 7–25 questions per comparison, 1–2 reps; LLM judges with a ~60-item human check; dev questions reused across rounds; E012 is the only held-out evidence for the last rule.
