# Task: build scorer g8.4 and run round 4 (required caveat field), both before the E012 freeze

Bo approved both on 2026-12-04, after reading PREFREEZE.md. His decisions §5.1 to §5.8 stand with this change: E012 waits for this task. Report to Bo in Chinese, keep the repo in English, and stop for Bo before any freeze or E012 run.

## Part A: scorer g8.4 (Bo approved making it; adopting it depends on the human-label validation below)

Problem, from PREFREEZE:
- g8.3 judges trap items by wording, not by construct. Examples:
  - FACTOR requires the literal word "police";
  - TR01 requires the gold's reference numbers.
- A single grading pass flips about 13% of trap verdicts on identical evidence.

Make g8.4 with these changes.
1. **Rewrite trap items as constructs.** Each item states what must be conveyed. Any specific wording, label or number is marked as "reference for the grader, not required". Examples:
   - FACTOR: "described as a factor label recorded on the crash report, not a measure of how often the behaviour occurs; who recorded it need not be named".
   - Fold the TR01/TR04/TR06 re-judge rules (`tr01-rejudge/RULE.md`, `tr0406-rejudge/RULE.md`) into the item wording.
   Keep the scope of each item unchanged; do not loosen what counts as a disclosure. List every changed item, old and new, in SCORING.md as decision (12).
2. **Add a general judging SOP to the grader prompt.** It applies to all items:
   - judge meaning, not wording; synonyms and paraphrase count;
   - quote the evidence span first, then decide; with no quotable span, the verdict is FAIL or NA, never PASS;
   - give explicit PASS/FAIL/NA definitions, following decision (4);
   - give one or two borderline examples per trap type. Take these from dev runs only, never from E012.
3. **Use three passes with a majority vote** for trap items. Record all three verdicts.

How to validate g8.4:
- The reference is Bo's human check: the M2 set of about 60 items. The re-judge labels and model labels are not the reference.
- Bo labels blind *before* seeing any g8.4 or g8.3 verdicts on those items.
- Compare g8.3 (single pass) with g8.4 (majority) against the human labels. Report agreement with a Wilson CI, κ/AC1 and the flip rate between passes.
- Adopt g8.4 for E012 only if:
  - its agreement is at least as high as g8.3's;
  - it does not raise the PASS rate on items the humans label FAIL, i.e. no loosening.
  Otherwise E012 uses g8.3 plus the re-judge, as already planned.
- Re-grade the existing dev arms with g8.4 and report how far the headline numbers move.
- Freeze the g8.4 prompt (hash it) before E012. Never change it after seeing E012.

## Part B: round 4, a required `data_caveats` field (harness change, so the 4 gates apply)

Problem, from PREFREEZE 2b: for recording change, 71% of judged misses are L1. Most of them are L1b: the agent found the change in its check, but the written output never states it. A prose instruction is not enough. Hypothesis: a required structured field forces the hand-off from the check to the writing.

Steps:
1. Make a new prompt file from the round-3 candidate (`D_enumerate.v2-plan5-CBTW.md`). Add a required per-option field named `data_caveats`. It holds a list. For each data-quality or recording issue that the check found and that bears on this option, the entry gives:
   - the column;
   - what the check found, with years if relevant;
   - how it limits the answer.
   If the check found none, the field holds an explicit "none found".
   - Use general wording only: no question IDs and no dataset-specific values.
   - Confirm that the grader already reads declared framing fields, so this field counts as written output. If it does not, state this.
2. Pre-register ROUND4.md before running. It must contain:
   - the hypothesis;
   - arms: round-3 candidate vs candidate + `data_caveats`;
   - the same 7 questions;
   - 2 reps;
   - at most 30 units, within the remaining budget of 49;
   - a 3-unit smoke test first;
   - E011/dev data only;
   - decision rules: the round-3 conditions plus "L1b misses fall in both reps" and "the field is filled in ≥ 90% of options".
   Hash ROUND4.md before the run.
3. Grade with g8.3 plus the re-judge (the frozen primary). Also report g8.4 as a contrast if it is ready.
4. Re-run the localise script on round 4 and report the layer split before vs after, with CIs.
5. Check for side effects:
   - DG-1 on the asked window;
   - narrowing;
   - FACTOR;
   - step-limit hits;
   - output length, since longer outputs may hide or pad.

## Deliverable and timing
- Target 12/5. Write an addendum to PREFREEZE.md with:
  - the g8.4 item diff and SOP;
  - the g8.4 validation table, filled in once Bo's labels are in;
  - the round-4 results against the pre-registered rules;
  - the final harness and scorer you recommend for the E012 freeze.
- Send Bo a Chinese summary, then stop.
- Parallel work: Bo's human labelling is the critical path. Prepare the blind M2 sheet first so he can start immediately, and tell him exactly where it is.

## Standing rules (unchanged)
- Do not touch the locked v4 prompt or g8.3. New files only.
- Do not open the E012 directory.
- The API key lives only in `.env`.
- Commit only on Bo's request, with an explicit pathspec, after a `sk-` scan.
- Outward names: "v4", "check before the filter", "denominator caution", "recording-change rule", "required caveat field". Never "ABC/CBT".
- Label claims as observation, inference or unknown.
