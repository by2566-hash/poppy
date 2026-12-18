*Filled from `report.json` (e012) by `fill_drafts.py`; statement: SUPPORTED.*

# Our eval caught our own improvement making things worse

*Draft, 2026-12-04. Development results are final; held-out results are placeholders (E012 and M2 names in double braces) filled by `docs/report/fill_drafts.py` from the E012 report, whatever it shows. Every number comes from a saved script; sources are in `experiments/E011-generalisation/analysis/master_table.md` and `docs/report/decision_log.md`.*

## The setup

Ask a data-analysis agent "Are trucks causing more deadly crashes in New York than they used to?" and you will get a chart and a confident sentence. Whether that sentence is right depends on choices the agent makes quietly. Does it count crashes, deaths, or deaths per crash? Does it know that the number of crashes recorded in the city fell sharply in 2020, so any "per crash" rate jumps for reasons that have nothing to do with trucks? Does it notice that the codes used to label vehicle types changed around 2016?

Our capstone with Honda Research Institute's 99P Labs builds a small version of such an agent (GPT-6 Luna on NYC crash records, 2013–2025) and, around it, an evaluation layer that checks each step. For each framed option the agent writes (a chart, a one-line answer, an interpretation), the eval layer asks: does it hide a known pitfall of this data? Is every number traceable? Does the answer say what the data shows?

We call an option a **silent error** when it looks fine but fails one of those checks. With the original prompt (we call it D v2), 82% of options on seven development questions were silent errors in one run on 12-03 (42–50% on the six pilot questions in November).

## The improvement that made things worse

Our second revision, v4, added three general rules on top of a plan → data check → final plan workflow (v3). One, the **conclusion guard**, told the agent not to state a direction when the data cannot settle the question as asked: a natural fix for overclaiming.

In an ablation that removed the guard and kept everything else, silent-error moved −4 points (95% interval −27 to +21). On that metric, the guard looked harmless.

A second metric, DG-1, asks a simpler question: does the answer say which way the measure moved? On questions about change over time, the original prompt stated a direction in 84% of answers; v4 in 18%. In the same-day ablation, v4 with the guard stated a direction in 1 of 23 answers; without the guard, 22 of 23.

The agent had learned to say less, and silent-error could not see it: an answer that states no direction has nothing in it to be wrong, so it fails no check. A reader asking "are truck crashes getting worse?" got a careful paragraph and no answer.

We dropped the guard. The lesson: **an error metric is blind to saying less**, so it needs a partner that measures whether the question was answered.

## The discipline that followed

After that, we stopped accepting changes because they lowered silent-error. Every change to the agent's instructions had to pass four gates:

1. **General wording.** No column, year, value or place: "watch out for 2020" would overfit this dataset.
2. **An ablation shows it is needed.** Remove it, keep everything else, run side by side: the problem it targets must come back.
3. **No harm to the answer.** DG-1 must not drop.
4. **It passes a held-out set** of questions that no prompt was designed on.

We also wrote down the decision rule and the file hashes before each run, and we stopped comparing arms that did not run side by side. The reason for the last rule is that the same prompt, simply run again, moved silent-error by up to 14 points, and the "did it answer" rate by up to 22 points between two sessions on the same day. Many differences we might have celebrated were smaller than that.

Of the six changes we ran through the gates, three were rejected. Three examples from the last week:

- **A recording-change rule, first wording.** We asked the agent to check whether the data's recording changed over time before comparing years. In a same-day test, silent-error fell from 81% to 45%. But a new metric for question fidelity showed the cost: the agent had started to answer about a shorter, cleaner window of years than the question asked about. The share of answers giving the direction over the asked years fell from 95% to 30%. Rejected.
- **The same rule, second wording.** Keep the comparison the question asks for, and show the consistent-years view only as an extra. Same-day test on the seven development questions it was written from: silent-error 76% → 31% (−45 points, interval −59 to −27), and the direction over the asked years 79% → 100%. Kept, pending the held-out test. This is our final candidate.
- **A required caveat field.** Every option had to list the data problems its check had found. Silent-error was 21% against 30% (−9 points, interval −18 to 0, so not clearly lower), and each option grew by a median of 327 words. The direction over the asked years was 61% against 78% (interval −32 to 0): a drop larger than the 10 points our pre-written condition allowed. Rejected.

## Checking the checker

An eval can also be wrong. We split every judged miss on the recording-change pitfalls by where it arose. Of 235 such misses across ten arms (prompt versions and runs), 69 (29%) were grader errors on re-judgement: the agent had disclosed the problem, and the LLM grader wanted different words. We now re-judge those pitfalls with two blind readers and a written rule. A blind human check of 60 items chose the scorer for the held-out set; the chosen scorer agreed with the human on the re-judged recording-change items on 19 of 20 (TR01 10/10, TR04/TR06 9/10; g8.3 alone 6/20).

The same split pointed at a stubborn failure. Often the agent *found* the data problem in its own check and still left it out of the conclusion. That happened in 73% of cases when no rule tied that kind of finding to the conclusion, and in 6% when one did. This compares prompt versions, so the rule is the strongest correlate, not a proven cause; context distance and the step limit did not explain the misses. Under the final candidate, the failure is down to about one in thirty options.

## What the held-out test says

The final test runs the original prompt, the kept base, and the final candidate side by side, in the same blocks, on ten new questions (nine count in the headline) that were frozen before the last change and have never been used to design a prompt. The scoring view, metrics and success rule were registered before the run.

In one sentence: Guided by a per-step eval layer, our final harness lowered a data-analysis agent's silent errors on 10 held-out questions (9 in the headline) from 63% to 38% (−25 points [−52, −1]), without the agent going quiet on its answer (direction given over the asked years: 77% vs 87%).

- Silent-error, final vs original: 63% → 38% (−25 points [−52, −1]).
- Final vs kept base (the effect of the recording-change rule alone): −32 points [−55, −12].
- Direction given over the asked years: original 77%, final 87% (+10 points [+0, +28]).
- Pre-registered verdict: SUPPORTED.

We will report this result whatever it shows.

## What this does not show

- **One model, one dataset.** The rules are written to be general; whether they transfer is untested.
- **Small samples.** Comparisons use 7 to 25 questions with one or two repeats. Most intervals are wide, and the same prompt can move 14 points between runs.
- **Model judges.** The grader and re-judge readers are LLMs; the human check covers 60 items.
- **Development reuse.** The questions behind most of the numbers above were used across several rounds of changes. Only the held-out set is clean, and even there the question texts were read once while writing the protocol, after the final prompt was hashed, and a script once printed how many of its trap items fell in each family.

## What we would tell another team

Pair every error metric with a metric of whether the question was answered. Decide what counts as success before you run anything, and run what you compare side by side. Check the checker: some of what looks like agent failure is grader failure. And keep the ideas that did not work in the write-up. Three rejected changes taught us more about this agent than the one we kept.
