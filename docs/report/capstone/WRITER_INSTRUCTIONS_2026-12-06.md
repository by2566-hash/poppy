# Writer instructions, round 3 (owner decisions of 2026-12-06)

For the writing agent. This file turns Bo's decisions on `INVENTORY_METHODS_2026-12-06.md` into edits.

Rules, unchanged:
- verify every number against the source named beside it before editing;
- no experiments, rescoring or model calls;
- keep Table 2, the three disclosures (abstract, Figure 2 caption, held-out exposure) and all existing numbers.

## 0. Owner decisions

| Item | Decision |
|---|---|
| Which version matters | **The 4-page `report.tex` only.** The extended version is no longer maintained; its title and author order do not need aligning. |
| D1 ensemble grader misdescribed | Fix. Full and precise in the report; short in the poster and blog. |
| D2 blind adjudication under-described | Fix. Name the model: **Claude Opus 5.5**. Full in the report; short in the poster and blog. |
| D3 "version not logged" | Do not mention. (The model is now known, see §1.) |
| D5 generalisation test was pre-registered | Add. |
| D6 six gate conditions | Not needed. |
| D7 Wilson intervals, κ, AC1 | Add. |
| Three "change the question" designs + the clear-question set | Add; placement in §2 below. |
| Models | Add the embedding models and mimo. Do **not** add nemotron, big-pickle, Codex, VisJudge-7B, OpenCode or DuckDB. |
| Statistics | Add **all** of them: cosine similarity, AUC, Jaccard, Wilson, κ, AC1, bootstrap. |
| Experiments and methods | Add **all** of them: number-derivability scorer, grader re-grading flips, the hypothesis tests for the finding-to-conclusion gap, the fixes considered, the demo code. |

## 1. Verified facts to use

| Fact | Value | Source |
|---|---|---|
| Model behind blind adjudication, direction labels and scope labels | `claude-opus-5-5` for every reader and labeller on 12-03, 12-04 and 12-05 (re-judge readers 3 + 28 + 22 sub-agent sessions; direction 8 + 14 + 8; scope 8 + 8) | Session transcripts (outside the repo); checked 2026-12-06 |
| Adjudication procedure | Two independent readers; each sees only the item file and the written rule; disagreements settled against the rule (a third reader if unsure); rule hash-frozen before use | `experiments/E011-generalisation/tr01-rejudge/RULE.md` L46–48; `experiments/E012-heldout/pipeline/READERS.md` L3–5 |
| Revised (ensemble) grader | Restated 76 development items (44 distinct texts, 13 families) as "what must be conveyed"; added a judging procedure (quote the deciding span; no span → never PASS); majority of three passes; with no majority, FAIL if any pass says FAIL | `experiments/E011-generalisation/PREFREEZE.md` L494–512 |
| Audit agreement, 40 pitfall checks (FAIL vs not) | Rubric grader 21/40 = 52% [Wilson 37, 67], κ 0.21, AC1 0.06. Revised grader 27/40 = 68% [52, 80], κ 0.18, AC1 0.47 | `m2-human-check/validate_output.txt` |
| Passed human-rated failures | Rubric grader 0/13 [0, 23%]; revised grader 9/13 [42, 87%] | same |
| Per set (Wilson 95%) | Recording-policy set: adjudication 10/10 [72, 100], rubric 2/10 [6, 51]. Vehicle-coding and contributing-factor set: 9/10 [60, 98] vs 4/10 [17, 69]. Direction 10/10 [72, 100]. Scope 7/10 [40, 89], κ 0.47, AC1 0.59. Contributing-factor rubric 7/10 [40, 89]. Other families 8/10 [49, 94] | same |
| κ caveat | κ is unstable when one label dominates (adjudication 9/10 has κ 0.00 and AC1 0.89), which is why AC1 is reported beside it | `PREFREEZE.md` L642 |
| Generalisation test was pre-registered; the direction rule was frozen before labelling | — | `experiments/E011-generalisation/PREREG.md`; `metric-dg1/RULE.md` |
| mimo vs Luna, pilot completion | mimo-v2.6-flash: direct 5/6, critique-and-revise 5/6, self-check 2/6. GPT-6 Luna: 6/6 under each | `docs/phase1-summary.md` L22–28 |
| Number-derivability scorer | 307 numbers checked; 99% derivable; 4 flags, all false positives; the three known errors were not flagged because their numbers are derivable with the wrong base or label | `docs/eval-layer-deep-dive-2026-10-21.md` L65, L117 |
| Re-grading the same evidence | 21 of 156 pitfall verdicts (13%) changed; the sample is enriched with borderline items, so this overstates the overall rate | `PREFREEZE.md` L301–302 |
| Miss localisation | 235 failed recording-change checks: 35 never surfaced / 54 found but not written / 77 partial / 69 grader errors overturned | `PREFREEZE.md` §2b |
| Gap hypothesis tests (54 gap cases vs 133 matched answers that disclosed) | Distance: rejected (median 5 events in both groups). Step pressure: rejected (1/54 hit the limit; gap runs shorter, median 23 vs 32 steps). Never seen: rejected (seen in 51/54 vs 131/133). No rule asks for it: supported, 46/63 = 73% [61, 82] without a rule vs 8/124 = 6% [3, 12] with one | `PREFREEZE.md` L534–552 |
| Fixes considered | Required caveat field: tested, rejected (direction over requested years −17 [−32, 0]). Re-injecting the check summary: rejected (distance hypothesis rejected). Same-model critic: rejected (flip and hedging risk). Code check that re-asks once: not run, future work | `PREFREEZE.md` L566–578, L581–600 |
| Rephrasing | 6 pilot questions × 3 phrasings (original, casual, formal) × 3 runs. Mean pairwise Jaccard of the sets of readings, within / across phrasings: 1.00/1.00, 0.81/0.82, 0.63/0.59, 0.42/0.53, 0.56/0.58, 0.93/0.93 | `experiments/E009-enumerate/ITERATIONS.md` L452–461 |
| Embedding probe | Models all-MiniLM-L6-v2 and all-mpnet-base-v2, offline. 18 paraphrase pairs, 57 one-field pairs (19 hand-written neighbours), 135 unrelated pairs. Cosine distance. AUC paraphrase vs unrelated 1.000 for both. AUC paraphrase vs one-field: 0.853 [0.75, 0.97] MiniLM, 0.729 [0.69, 0.79] mpnet; cluster bootstrap over the 6 base questions, 2,000 draws | `experiments/E010-loop/probe/README.md`, `probe_embedding.py` |
| Chart-only reverse inference | 20 clear questions (SQL-validated, no pitfall items, not graded), generated by PCF-v4, one run each. A fresh GPT-6 Luna session inferred the question from the top chart image, zero tool calls. MiniLM cosine with the asked question: mean 0.905, median 0.912, range 0.788–0.981. Titles visible. No threshold. The lowest pair (0.788) is a faithful restatement | `experiments/E011-generalisation/clear-chart-roundtrip-2026-11-20/REPORT.md` |
| Demo code | `final-code/` runs PCF-final on one question. Offline replay of the 20 held-out PCF-final runs: prompts byte-identical, all 44 chart PNGs reproduced | `final-code/VALIDATION.md` L6 |

## 2. Where each item goes in the 4-page report

The report has two method layers, and each added item answers one of them:
- **§2 answers "how was it built and tested".** Items that are *design*: mimo, question sets, pre-registration of the generalisation test, why a disclosure and not only a check.
- **§4 answers "how far can the measurement be trusted" (RQ2).** Items that are *checks on the instrument*: adjudication procedure, revised grader, agreement statistics, rephrasing, re-grading flips, embedding probe, reverse inference.

The three "change the question" designs are split on that basis:

| Design | Section | Reason |
|---|---|---|
| New questions (development → generalisation → held-out) | §2, new sentence "Question sets" | It is the test design. It also explains why a third set was needed. |
| Rephrasing the same question | §4, robustness paragraph | It tests whether a result is stable to wording: a reliability check. |
| One-field change, with the clear-question round trip | §4, same paragraph, right after the scope-label sentence (7/10) | It is an attempt to measure question fidelity without references. The 7/10 sentence shows fidelity is the weakest-validated measure; this says what else was tried and why it was not adopted. |

### Edit list (suggested text; tighten freely, keep the numbers)

**E1. §2, first paragraph. Replace the sentences from "Following work on iterative feedback…" to "…blind."**

> Following work on iterative feedback and tool-assisted critique [4,5], we compared direct generation, critique and revision, self-checking and enumeration on six pilot questions. The pilot began on a free model, mimo-v2.6-flash, which completed 5/6, 5/6 and 2/6 questions under the first three approaches. GPT-6 Luna completed 6/6 under each, so all later work used Luna. Team review favored enumeration because it preserved competing readings; we did not rank the approaches blind. An early scorer tested whether each number in an answer could be derived from the chart's values. Among 307 numbers it flagged none of three known errors, because those numbers were correct but attached to the wrong base or label. We therefore score claims and pitfall checks, not numbers.

**E2. §2, new sentence before "Pre-registered held-out test".**

> We used three question sets: six pilot questions for development; 21 generalisation questions, first a pre-registered test of new questions and then reused for development; and, because that reuse left no untouched test, ten held-out questions whose reference items were written before the final prompt.

Then shorten the held-out paragraph ("Of the ten, one was designated near-original…").

**E3. §2, "Why we removed the guard". Add D5.**

> On 21 generalisation questions, in a pre-registered comparison whose direction rule was frozen before labelling, the plain rubric grader found …

**E4. §2, new paragraph after the narrowing paragraph.**

> **Why a disclosure, not only a check.** We traced 235 failed recording-change checks on development data through each run's saved tool outputs and plan files. In 35 the issue never surfaced, in 54 the agent found it but did not write it, in 77 the disclosure was partial, and 69 were grader errors that adjudication overturned. For the 54, the finding was no further back in context than in 133 matched answers that disclosed it, the runs were not near the step limit, and the agent had seen the finding in 51. What differed was the instruction: the gap occurred in 46/63 cases (73% [61, 82]) when no rule asked for that disclosure and in 8/124 (6% [3, 12]) when one did. A required caveat field lowered direction over the requested years by 17 points [−32, 0] and was rejected. Re-injecting the check summary and a same-model critic were not adopted; a code check that asks once for a missing disclosure remains future work.

**E5. §4, first paragraph. Replace the adjudication sentence (D2).**

> … It selected one rubric pass, with blind adjudication for three recording-change families: two Claude Opus 5.5 readers judged each check independently, seeing only the item and a written rule; disagreements were settled against that rule, and each rule was hash-frozen before use.

**E6. §4, "The direction of disagreement changed our choice". Replace from "Across 40 audited pitfall checks…" (D1, D7).**

> We also built a revised grader. It restated each reference item as what the answer must convey, added a judging procedure (quote the deciding passage; without one, no pass) and took the majority of three passes. Across 40 audited pitfall checks it agreed with the human more often than the single-pass rubric grader: 27/40 (68%, Wilson 95% interval 52–80; Gwet's AC1 0.47) versus 21/40 (52%, 37–67; AC1 0.06). But it passed nine of the 13 checks the human had failed (42–87%), against zero (0–23%). Our adoption rule allowed no added leniency, so we kept the rubric grader with blind adjudication. We cannot separate the effect of the restated items from that of voting.

**E7. §4, "Scope and transfer". After the 7/10 sentence, add the robustness paragraph.**

> **Robustness checks, including two that failed.** Rephrasing each pilot question casually and formally changed the set of readings no more than repeating one phrasing (mean pairwise Jaccard overlap 0.42–1.00 within a phrasing, 0.53–1.00 across). Re-grading identical evidence changed 21 of 156 pitfall verdicts (13%) in a sample enriched with borderline items, which motivated the revised grader above. To measure fidelity without references, we embedded questions with all-MiniLM-L6-v2 and all-mpnet-base-v2. Cosine distance separated unrelated questions (AUC 1.00) but not a paraphrase from a question with one field changed, such as killed versus injured (AUC 0.85 and 0.73). In a round trip on 20 clear, SQL-validated questions, a fresh GPT-6 Luna session inferred the question from an earlier configuration's chart alone. Similarity to the asked question averaged 0.905 (range 0.79–0.98), yet the lowest-scoring pair was a faithful restatement. We therefore treat similarity as a coarse drift signal, not a verdict.

**E8. Footnote in §4 (extend the existing `claims.md` footnote).**

> … The package also includes a runnable demo of PCF-final; an offline replay reproduces the prompts and all 44 charts of the 20 held-out PCF-final runs.

### Space plan

The four pages are full (free space on pages 1–4: about 19, 5, 33 and 0 pt). E1–E8 add roughly 420 words. To fit, in this order:

1. Remove the three `\clearpage` commands so text flows across pages.
2. Figure 1 (bus example): width `.88\linewidth` → about `.60`.
3. References: `\footnotesize`.
4. Fold "Sensitivity to scoring" into the Figure 3 caption.
5. Shorten the exposure paragraph to two sentences, keeping the counts 7 / 2 / 1 and "read once, after the final prompt was hashed; prompt designers read no reference items".
6. Table 2: `\footnotesize`; Figure 3 width → about `.75`.
7. If it still overflows: shorten E4's last two sentences and E7's first two, and move the detail to the appendix below.

### Appendix A (one page, after the references): "Methods, statistics and models"

This follows the usual convention that an appendix after the references is outside the page limit. **Bo to confirm with the course rule.** If the appendix counts, ship it as a separate supplementary PDF and keep the footnote pointing to it.

One table, three blocks:
1. **Models.**
   - GPT-6 Luna: generator, rubric grader, revised grader, reverse-inference reader.
   - mimo-v2.6-flash: pilot.
   - Claude Opus 5.5: adjudication, direction and scope labels.
   - all-MiniLM-L6-v2 and all-mpnet-base-v2: embedding probe; MiniLM also scored the round trip.
2. **Statistics.**
   - Question-cluster percentile bootstrap: 4,000 draws, pooled option rate.
   - Wilson 95% intervals, Cohen's κ, Gwet's AC1: per-set values from §1, with the κ caveat.
   - AUC with ties counted ½; cluster bootstrap over 6 base questions, 2,000 draws.
   - Cosine similarity.
   - Mean pairwise Jaccard: the six within/across pairs.
   - Majority-of-three rule, with its tie-break.
3. **Question sets and side experiments.**
   - 6 pilot questions; 6 × 3 rephrasings; 19 one-field neighbours; 21 generalisation questions and the selected 7; 20 clear questions; 10 held-out questions.
   - Number-derivability scorer.
   - The four gap hypotheses with their numbers.
   - Fixes considered.

## 3. Poster (short versions only)

- ⑥ Relabel "Three votes" → "Revised grader (3 passes)".
- ⑥ "Blind review" → "Blind review (two Claude Opus readers)".
- ⑥ Lead-in: say that the right-hand bars count the 13 failures the human found among 40 checks.
- No other additions (word budget).

## 4. Blog (short versions only)

- Audit paragraph: describe the three-pass grader as "a revised grader that also restated the checks and took a majority vote across three passes".
- "Two blinded model readers" → "two blinded Claude Opus readers".
- Generalisation paragraph: add "in a pre-registered comparison".
- Add two or three plain sentences in the closing checklist, third bullet: similarity between the asked and inferred question is not enough; a one-word change such as killed → injured scores almost like a paraphrase, and our lowest-scoring pair was a faithful restatement.

## 5. Former open items, now approved

The four items are now approved ("按建议"); see §6 for how to apply them.

## 6. Reconciliation with `INSTRUCTIONS_PENDING4_2026-12-06.md` (written in a parallel session)

That file was written before two owner decisions it does not reflect:
- only the 4-page report matters;
- the adjudicator model is known (Claude Opus 5.5).

**This file takes precedence where they differ.** Apply PENDING4 as follows.

| PENDING4 item | Apply as |
|---|---|
| "Also apply D1–D7" | Apply D1, D2, D5 and D7 only (§0). **Skip D3** ("version not logged"): write Claude Opus 5.5. **Skip D4** (RX title/author) and **skip D6** (six gate conditions). |
| 1. Origin of PCF | **R4 §2, one sentence, as written in PENDING4.** Place it right after Table 1. It precedes E4 ("Why a disclosure, not only a check"): item 1 is the first sighting; E4 is the count. |
| 2. Early problem signal | Not in the R4 body (space). Put it in **Appendix A, block 3**, as one row: "Early baselines". **Fix the wording:** the pitfalls were not "planted"; they are properties of the data. Write "flagged none of four known data pitfalls". |
| 3. Change-admission rule | **R4: one sentence** in the "Why we removed the guard" paragraph, or in E4 where the caveat field is rejected: "A component entered the agent only if its wording was general, an ablation showed it was needed, it cost no more than ten points of direction over the requested years, and it later passed a held-out set frozen before its design." Keep the caveat-field numbers in E4; do not repeat them. Full four-gate list in Appendix A. |
| 4a. Reorder RX §3 | Not applicable (R4 already places the development rationale in §2). |
| 4b. Trigger clauses | **Apply in R4** wherever a design change is described. Most already exist (guard; disclosure rewording). Add two short clauses: "after recording-change pitfalls remained the main failures on the generalisation set" (where the year-by-year check is introduced), and "after the rubric grader failed disclosures that lacked the reference's exact numbers" (where blind adjudication is introduced, E5). |
| 4c. 13-arrow table | **Appendix A, a fourth block** "Design-change log": Direction / Finding / Led to, outward names, from `SYNTHESIS.md` §1.2. |

**Space.** Items 1, 3 and 4b add about 70 words to R4. Use the same space plan as §2, steps 1–7.

**Appendix A** now has four blocks:
1. Models.
2. Statistics.
3. Question sets and side experiments, including the early-baselines row.
4. Design-change log.

If it exceeds one page, two pages are fine. Bo still needs to confirm that the course rule excludes an appendix after the references.

**Verified:** every number in PENDING4 matches its source (`ROUND4.md` L58 for the ten-point condition; `E004-opencode-baseline/REPORT.md` L3; `E009-enumerate/ITERATIONS.md`, nine enumerated options; `claims.md`, 50% vs 49%). The only correction is "planted".
