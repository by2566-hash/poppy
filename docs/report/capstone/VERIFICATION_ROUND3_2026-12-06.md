# Verification of round 3 (report 14:26, poster 14:25, blog 14:23, methods supplement 14:25)

Read-only. Every new number was checked against its source in `WRITER_INSTRUCTIONS_2026-12-06.md` §1. No deliverable was edited.

## Verified

- **Report: 4 pages.** Text stays inside the margins. Table 2 and Figures 1–3 are intact.
- **Disclosures and numbers unchanged:**
  - The abstract, the Figure 2 caption (41% → 22%; ENUM 42%; post-result decision) and the exposure paragraph (7 / 2 / 1; read once after hashing) are unchanged.
  - All existing numbers are unchanged.
- **Ensemble grader (D1), correct everywhere:**
  - The report gives the 76 items, 44 texts and 13 families; the quotation requirement; the majority of three with the FAIL tie-break; and "restatement and voting changed together".
  - Poster: "Revised grader (3 passes)". Blog: "restated the checks and took a majority vote".
- **Blind adjudication (D2):**
  - Two Claude Opus 5.5 readers, each seeing only the item and the hash-frozen rule.
  - Disagreements settled against the rule, with a third reader if unsure.
- **Generalisation test (D5):** it is called pre-registered with the direction rule frozen before labelling, in both the report and the blog.
- **Agreement statistics (D7):** every Wilson interval, κ and AC1 matches `validate_output.txt`.
- **Development methods:**
  - mimo 5/6, 5/6, 2/6 versus Luna 6/6;
  - number derivability (307 numbers; three known errors missed);
  - PCF origin (50% vs 49%);
  - trigger clauses;
  - admission rule;
  - gap hypotheses (235 = 35/54/77/69; 51/54 seen; 46/63 vs 8/124 with CIs);
  - question sets.
- **Robustness checks:**
  - Jaccard 0.42–1.00 within and 0.53–1.00 across phrasings;
  - 21/156 grader flips;
  - AUC 1.00, 0.85 and 0.73 (MiniLM, mpnet);
  - round trip mean 0.905, range 0.788–0.981, run on PCF-v4 with titles visible.
- **Supplement:**
  - every model, statistic and side-experiment number matches its source;
  - E003 "two agents each 0/4" is correct;
  - all 13 rows of the design-change log match SYNTHESIS §1.2.
- **Poster:** the ⑥ labels are fixed. The denominator note (13 failures among 40 checks) is present.

## Fix before submission

1. **Report, "Why require disclosure?", last two sentences: ungrammatical, and the wrong term.** "We dropped it, reinsertion and same-model critique." Replace with:
   > We rejected it, as well as re-injecting the check summary before writing and a same-model critic; a code check that asks once for a missing disclosure remains untested.

   In the same paragraph, change "an informative ablation" to "an ablation showing it was needed".

2. **Report, "Robustness": the Jaccard sentence gives ranges but no conclusion.** The ranges overlap, so the reader cannot tell what they show. Add:
   > Per question, overlap across phrasings matched overlap within one phrasing, so rephrasing changed the readings no more than repetition did.

3. **Report, Conclusion: answers RQ1 only.** RQ2 is half the paper. Add one sentence:
   > Two evaluation checks changed the design: measuring direction given exposed a guard that withheld supported answers, and an audit that counted passed failures rejected a grader with higher agreement.

   To make room, shorten the transfer sentence.

## Minor

4. Report §4: "A manager resolved disagreements" → "The coordinating session resolved disagreements". "Manager" is undefined.
5. Report §1: "the school-bus label introduced in 2016" → "school-bus labels that first appeared in 2016". This matches the poster and the record ("began appearing around 2016").
6. Supplement, "Early baselines": "in the pilot location case" → "on the Brooklyn pilot question".
