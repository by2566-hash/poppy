# Coverage check: reverse inference, embedding similarity, rephrasing and the question sets (2026-12-06, versions of 05:02–05:08)

Read-only. Checked against the primary records. No deliverable was edited. No experiments, rescoring or model calls are needed for anything below; all numbers already exist in saved reports.

## 0. Verified in this pass

- **Table 2 is restored in the 4-page report** (`question_rows.tex`, shared with the poster). Every cell and the totals match the read-only recompute (27/43, 28/40, 15/40). The text matches: 5 better and 4 tied versus PCF-base; 9 of the 13-option reduction came from two questions; three questions failed in every option. The report is still 4 pages. ✓
- **Poster per-question strip** uses the same file, carries the post-hoc label, and has a correct headline. ✓
- The three disclosures from the previous pass are unchanged. ✓

## 1. Missing everywhere: reverse inference and embedding similarity

A search of `report.tex`, the extended `main.tex` and `appendix.tex`, `poster.tex`, `blog.md` and `claims.md` finds **no mention** of reverse inference, embedding/cosine similarity, round trips or rephrasing.

This was planned as finding F14 ("what did not work") in the synthesis. It matters for three reasons:
- It is part of the answer to **RQ2**: a reference-free fidelity check did not work.
- It is a large part of a teammate's contribution (11-05 trial, 11-12 similarity, 20-question round trip on 12-04).
- The mentors asked for drift measurement on 11-06 ("explain → measure drift").

### Facts to use (sources)

| Item | Result | Source |
|---|---|---|
| Embedding probe (11-08) | Separates different topics (AUC ≈ 1.0) but not a paraphrase from a question with one field changed: AUC 0.73 (all-mpnet-base-v2), 0.85 (all-MiniLM-L6-v2). MiniLM mean cosine distance: paraphrase 0.057, one-field change 0.126 (similarity ≈ 0.94 vs ≈ 0.87). Failures occur on the cases that matter: killed vs injured, Brooklyn vs Queens, borough vs year. | `experiments/E010-loop/probe/README.md` |
| Chart-only reverse inference, pilot (11-05, 11-12) | 7 pilot charts; a fresh session inferred the question from the image alone (7/7). MiniLM cosine with the asked question ranged from 0.998 (K1, clear) to 0.509 (A2, ambiguous: the chart answered one legitimate reading). | `experiments/E011-question-similarity/REPORT.md` |
| Clear-question round trip (11-20 → 12-04) | 20 SQL-validated clear questions, run on PCF-v4 (**not PCF-final**), one repeat; top chart per question read in 20 isolated sessions, zero tool calls. Mean cosine 0.905, median 0.912, range 0.788–0.981. No threshold, no accuracy label. Titles stay visible, so the question can leak. | `experiments/E011-generalisation/clear-chart-roundtrip-2026-11-20/REPORT.md` |
| The lowest-similarity pair was still faithful | TC08 (0.788): asked "what percentage of crashes in each borough involved at least one person killed …"; inferred "what share of … crash rows in each borough group involved at least one person killed during 2013–2025?" Same quantity; the inferred question only omits the denominator and Unknown-group details. | same REPORT, TC08 row |
| Values-only round trip | Runner built and smoke-tested on 4 options; never run in full. | `experiments/E010-loop/roundtrip/README.md` L3 |

The comparison "0.905 lies between the paraphrase level (≈ 0.94) and the one-field level (≈ 0.87)" is an inference. The probe compared rephrasings of the asked question, not inferred questions. Phrase it as "comparable to", not as a measurement.

### Suggested text

**4-page report:** §4, add to the "Scope and transfer" paragraph, after the 7/10 sentence. About 3 sentences; to make room, fold "Sensitivity to scoring" into the Figure 3 caption.

> We also tried checking fidelity without references. A sentence-embedding probe separated different topics but not a paraphrase from a question with one field changed (AUC 0.73–0.85). When a fresh session inferred the question from an earlier configuration's chart alone, similarity to the asked question averaged 0.905 on 20 clear questions. That is comparable to the gap between paraphrases and one-field changes, and chart titles can reveal the question, so we used similarity only as a coarse drift signal.

**Extended report:** §4, a separate paragraph, "What did not work: checking fidelity without references." Include:
- the probe;
- the pilot and clear-question round trips, saying they ran on PCF-v4;
- the TC08 example: the lowest score belonged to a faithful restatement;
- the values-only runner that was not run in full.

Optional: Appendix E, with a compact table of the 20 cosines and 2–3 example pairs (TC08, TC02, TC12).

**Blog (optional):** two or three plain sentences in "What to check before publishing a trend". For example, the third bullet could add: "Similarity between the asked and the inferred question is not enough: our lowest-scoring pair was a faithful restatement, and a one-word change such as killed → injured scores almost like a paraphrase."

**Poster:** no change needed (word budget).

## 2. Missing: rephrasing the same question (paraphrase robustness)

This was the mentors' 10-27 probe, run as E009-F2 on 11-04/05. Each of the six pilot questions was asked in three phrasings (original, casual, formal), three runs each. The set of readings changed **no more across phrasings than across repeats of the same phrasing**, on all six questions. Mean pairwise Jaccard within vs across phrasings: K1 1.00/1.00, K2 0.81/0.82, K3 0.63/0.59, A1 0.42/0.53, A2 0.56/0.58, I1 0.93/0.93. Source: `experiments/E009-enumerate/ITERATIONS.md` L452–461.

- **Extended report:** one sentence in §4 (reliability), e.g.:
  > Rephrasing a pilot question casually or formally changed the set of readings no more than rerunning the same wording did.
- **4-page report:** optional; space is tight.

## 3. Question sets: present, but the progression is implicit in the 4-page report

The 4-page report mentions all three sets in different places:
- "six pilot questions";
- "21 generalisation questions later used for development";
- "ten team-authored questions".

It never says why a third set was needed. The extended report explains the abbreviations in the Table 1 note, but not the reason either.

One sentence, in §2 of both versions:

> We used three question sets: six pilot questions for development; 21 generalisation questions, first a pre-registered test of new questions and then reused for development; and ten held-out questions whose reference items were written before the final prompt.

If §1 is added, also name the fourth set in the reverse-inference paragraph: 20 clear questions, SQL-validated, used only for the round trip and not graded.

## 4. Remaining small items (unchanged from earlier passes)

1. **4-page conclusion** answers RQ1 only. Add one RQ2 clause: measuring whether the answer still answers exposed the guard's cost, and an audit that separated false passes from false failures decided the grader.
2. **4-page, §1:** "two defensible readings". Prefer "two readings".
3. **Poster ⑥:** the lead-in sentence describes only the 20 recording-change items, but the right-hand bars (9/13 vs 0/13) come from the 40 audited pitfall checks. Add a few words such as "Of 13 failures the human found in 40 checks".
4. **Attribution** of teammate work (rephrasing, reverse inference, `final-code/`) is still pending the team's decision. Covering §1 gives that statement something to point to.
