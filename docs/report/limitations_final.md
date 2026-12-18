*Filled from `report.json` (e012) by `fill_drafts.py`; statement: SUPPORTED.*

# Limitations and threats to validity (report §9, full draft)

Draft 2026-12-05. Tags: **[obs]** observation from a saved file (source given), **[inf]** inference, **[unk]** unknown. E012 and M2 numbers are placeholders until they exist. Each threat says what it could do to our conclusions and what we did about it.

## 1. One model, one dataset, one harness (external validity)

- **What.** Every result is one agent model (GPT-6 Luna, through the OpenCode harness, 50-step limit, enumerate mode) on one dataset (NYC motor-vehicle crash records, 2013–2025). [obs, `run_pilot.py`, `PROTOCOL.md` §1]
- **Threat.** The rules we kept (check before the filter, denominator caution, recording-change rule) may fix habits of this model on this data rather than general habits. Gate 1 (no column, year, value or place in a rule's wording) lowers this risk but cannot remove it. [inf]
- **What we did.** Gate 1 for every rule; a held-out set (E012) frozen before the last change. Transfer to other models and datasets is untested. [unk]

## 2. Small n and wide intervals (statistical conclusion validity)

- **What.** Development comparisons use 7 questions × 2 reps (rounds 2–4, about 30 options per arm) or 21 questions × 1 rep (E011 runs, about 50 options per arm). E012 has 9 headline questions × 2 reps × 3 arms. [obs, `analysis/master_table.md`]
- **Threat.** Single-arm intervals are wide: the round-3 candidate is 31% [7%, 59%] on round 3. Options from one run, and runs of one question, are not independent, so we use question-cluster bootstrap intervals, which are wider than option-level ones. With 7–9 clusters, the bootstrap itself is rough. [obs; inf]
- **What we did.** Claims of "lower" only when the CI excludes 0; decision rules written before each run; the same view for every arm. Several dev differences (e.g. the conclusion guard on silent-error, −4 points [−23, +18]) are reported as no evidence of an effect, not as no effect. [obs, `analysis/ablation_report.txt`]

## 3. Model judges and their agreement (measurement validity)

- **What.** The per-option grader (g8.3) is an LLM (GPT-6 Luna). The re-judge readers, DG-1 labellers and fidelity labellers are LLM sub-agents (Claude) reading a written rule, two per set, blind to the arm. [obs]
- **Agreement we have.**
  - Two readers agreed on every item in every set: TR01 re-judge 123/123; TR04/TR06 earlier arms 118 items; round-4 sets 100%; DG-1 192/192. [obs, `E011-generalisation/ITERATIONS.md`]
  - That shows the rules are clear to the same model family, not that the labels are right. [inf, PREFREEZE M2]
  - The grader, re-run on byte-identical evidence, changed 21 of 156 trap verdicts (13%) on a subset enriched with borderline items. [obs, `localise/regrade_report.txt`; the rate across all options is lower, inf]
  - A manager spot-check of the grader on E011 agreed on 27/29 trap verdicts (93%); the manager is also an LLM. [obs, ITERATIONS 12-03]
- **Human check (M2, 2026-12-05).** One labeller (Bo), blind, 60 items in 6 sets of 10, chosen to be hard. [obs, `m2-human-check/validate_output.txt`]
  - Validated: TR01 re-judge 10/10 (g8.3 2/10); TR04/TR06 re-judge 9/10 (g8.3 4/10); DG-1 as labelled 10/10; asked-window and full-span direction 10/10. [obs]
  - **Unvalidated** (≥ 2 of 10 disagreements, no extension by Bo's decision): FACTOR under g8.3 (7/10), question-fidelity FULL/NARROWED labels (7/10), other trap families under g8.3 (8/10). E012 reports these with an "unvalidated" tag. [obs]
  - Bo marked 21 of 60 labels unsure (S1 5, S2 5, S3 7, S5 3, S6 1); all 7 FACTOR items on which g8.4 loosened are among them. So the human reference itself is uncertain where the scorers disagree most. [obs; inf]
  - g8.4 agreed with Bo more often than g8.3 (27/40 vs 21/40) but passed 9 of 13 items Bo failed (g8.3: 0/13), so it was not adopted; it was not tuned on these labels. [obs]
- **What we did.** Blind readers with written rules; two readers plus settlement; the M2 human check decided the E012 scorer mechanically (`validate.py`, rule fixed before labels): g8.3 + re-judge.

## 4. Run-to-run noise (internal validity of comparisons across runs)

- **What.** The same prompt on the same questions, simply run again, moved silent-error by up to 14 points (11-19 → 12-03) and the asked-window direction rate by up to 22 points (round 3 → round 4, two sessions on the same day, 12-04). Three of the five same-prompt pairs ran on the same day. [obs, `master_table.md`, noise table]
- **Threat.** Any difference of that size or smaller between arms that did not run side by side can be noise, even within a day. Some development comparisons (e.g. D v2 on 12-03 vs the round-3 candidate on 12-04) are across runs. [obs]
- **What we did.** From round 2 on, arms that are compared run in the same rotated blocks; E012 runs all three arms that way. Comparisons across runs are labelled as such. [obs, `ROUND2–4.md`, `PROTOCOL.md` §2]

## 5. E011 reused as development data (overfitting to the dev set)

- **What.** E011 (25 questions) was held out for v4 on 12-03. It then served the ablation (12-03) and rounds 2–4 (12-04, 7 of its questions). [obs, ITERATIONS]
- **Threat.** The recording-change rule and its asked-window wording were designed after seeing E011 failures. Their dev gains (round 3: −45 points [−59, −27]) are optimistic for unseen questions. [inf]
- **What we did.** Every E011 number after 12-03 is labelled dev. E012 is the only held-out evidence for the recording-change rule. [obs, `PROTOCOL.md` §4.3]

## 6. E012 question texts seen once (held-out contamination)

- **What.** Recorded in `E011-generalisation/ITERATIONS.md` (E012 provenance):
  - 12-04 about 12:30: a script loaded the E012 gold files and printed only the counts of TR01/TR04/TR06 items (7 / 2 / 1). [obs]
  - 12-04 about 15:5x: the 10 question texts in `E012-heldout/README.md` were read while drafting the protocol, after the round-3 prompt (`7ff11fa9…`) and `ROUND3.md` were hashed. [obs]
  - 12-04 night: the DG-1 truth-table CC kinds were drafted from those texts; TB06 was classified by Bo's wording rule. No gold item, reference value or trap text was read. [obs]
- **Threat.** Small. No prompt changed after the read; but the reader knows the topics. [inf]
- **What we did.** Hash checks of all E012 files; no prompt or scorer change after 12-04 15:5x; the gold is merged only after the freeze. [obs]

## 7. Gold and traps written by us (construct validity)

- **What.** The gold readings and trap items come from our team and our sub-agents, built from SQL before any output was read. E012's set was written by a sub-agent that saw no run output and no prompt. [obs, `E011-generalisation/gold-draft/REVIEW.md`, `E012-heldout/README.md`]
- **Threats.**
  - Silent-error is relative to our trap catalog: a pitfall we did not think of is invisible, so "31%" is a lower bound on how often outputs fail a careful analyst. [inf]
  - Some options use readings the gold has no key for (round 4: 8 of 30 options `no_key`); their values are not checked against gold. [obs, `round4/report.txt`]
  - Our prompts and our traps come from the same people, so rules can teach to the test. Gate 1 and held-out questions reduce this; they do not remove it. [inf]

## 8. Scorer strictness: wording vs construct (measurement validity)

- **What.** g8.3 items often quote the gold's wording and numbers. Of 235 judged recording-change misses, 69 (29%) were grader errors on re-judgement (TR01 alone: 56%). [obs, `localise/split.txt`]
- **Threats.**
  - Wording-strict items under-credit real disclosures, which inflates silent-error, most for arms that disclose in their own words. [obs; inf]
  - The fix can overshoot. Construct items (g8.4) or re-judge rules could accept vague disclosures. [inf]
  - g8.4 is not one-way on dev: fewer FACTOR and TR01 failures, more TR11 and TR15. [obs, A2]
  - M2 showed the overshoot is real: g8.4 passed 9 of 13 items Bo failed, 7 of them FACTOR items where Bo's standard requires the source to be named. The owner's standard, not a scorer's wording, decides; a FACTOR-neutral g8.5 is future work needing fresh labels. [obs; Bo 12-05]
- **What we did.**
  - One primary view for every number.
  - g8.4 is adopted only if it agrees with Bo at least as well as g8.3 and is not looser on his FAIL items. [obs, A6]
  - The other scorer's view is always reported beside the primary one.

## 9. Other threats, briefly

- **Metric gaming by silence.** An agent that says less fails fewer checks. This happened with the conclusion guard. We now pair silent-error with DG-1 and question fidelity in every decision. [obs, `metric-dg1/RULE.md`; decision_log H5]
- **Rule versions not all hashed.** The DG-1 asked-window reading (RULE v1.1) rests on PREFREEZE §5.2, with no hashed file. E012 uses the fidelity rule's `direction_full_span`, which is hashed. [obs]
- **Prompt-only interventions.** All harness changes are instructions. Code gates (F1) were researched, not tested. [obs, `analysis/l1b_research.md`]
- **Budget-limited replication.** Rounds 2–4 were the 62 of 80 pre-freeze units; E012 has its own 60 units. No result was replicated on a second day except the noise pairs above. [obs]
