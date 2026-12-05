# Our eval caught our own improvement making things worse

*Draft, 2026-12-04. Development results are final; held-out results are marked `[E012]` and will be filled in whatever they show. Every number comes from a saved script; sources are in `experiments/E011-generalisation/analysis/master_table.md` and `docs/report/decision_log.md`.*

## The setup

Ask a data-analysis agent "Are trucks causing more deadly crashes in New York than they used to?" and you will get a chart and a confident sentence. Whether that sentence is right depends on choices the agent makes quietly. Does it count crashes, deaths, or deaths per crash? Does it know that the number of crashes recorded in the city fell sharply in 2020, so any "per crash" rate jumps for reasons that have nothing to do with trucks? Does it notice that the codes used to label vehicle types changed around 2016?

Our capstone with Honda Research Institute's 99P Labs builds a small version of such an agent (one model, GPT-6 Luna, working on NYC crash records from 2013 to 2025) and, around it, an evaluation layer that checks each step. The agent answers a vague question with several framed options, each with a chart, a one-line answer and an interpretation. The eval layer then asks: does each option hide a known pitfall of this data? Is every number traceable to the agent's own output? Does the answer actually say what the data shows?

We call an option a **silent error** when it looks fine but fails one of those checks. With the original prompt (we call it D v2), 82% of options on seven development questions were silent errors. That number is the reason the project exists.

## The improvement that made things worse

Our second revision, v4, added three general rules to the agent's instructions, on top of a plan → data check → final plan workflow (v3). One of them, the **conclusion guard**, told the agent not to state a direction when the data cannot settle the question as asked. It sounded like exactly the right fix for overclaiming.

Silent-error did not move much. In an ablation that removed the guard and kept everything else, the difference was −4 points with a 95% interval from −23 to +18. On that metric alone, the guard looked harmless.

But we had also built a second metric, DG-1, which asks a simpler question: does the answer say which way the measure moved? On questions about change over time, the original prompt stated a direction in 84% of answers. v4 stated one in 18%. In the same-day ablation, v4 with the guard stated a direction in 1 of 23 answers; without the guard, 22 of 23.

The agent had learned to say less. It no longer made the mistakes silent-error looks for, partly because it no longer made claims at all. A reader asking "are truck crashes getting worse?" got a careful paragraph and no answer.

We dropped the guard. More useful than the fix was the lesson: **any single error metric rewards saying less**. A metric of mistakes needs a partner that measures whether the question was answered.

## The discipline that followed

After that, we stopped accepting changes because they lowered silent-error. Every change to the agent's instructions had to pass four gates:

1. **General wording.** The rule must name no column, year, value or place. A rule that says "watch out for 2020" is overfitting to this dataset.
2. **An ablation shows it is needed.** Remove it, keep everything else, run the same questions the same day, and the problem it targets must come back.
3. **No harm to the answer.** DG-1 must not drop.
4. **It passes a held-out set** of questions that no prompt was designed on.

We also wrote down the decision rule and the file hashes before each run, and we stopped comparing runs from different days. The reason for the last rule is that the same prompt, run on two different days, moved silent-error by up to 14 points and the "did it answer" rate by up to 22 points. Most differences we might have celebrated were smaller than that.

The gates rejected more than they accepted.

- **A recording-change rule, first wording.** We asked the agent to check whether the data's recording changed over time before comparing years. Silent-error fell from 81% to 45%. But a new metric for question fidelity showed the cost: the agent had started to answer about a shorter, cleaner window of years than the question asked about. The share of answers giving the direction over the asked years fell from 95% to 30%. Rejected.
- **The same rule, second wording.** Keep the comparison the question asks for, and show the consistent-years view only as an extra. Same-day test: silent-error 76% → 31% (−45 points, interval −59 to −27), and the direction over the asked years 79% → 100%. Kept. This is our final candidate.
- **A required caveat field.** Every option had to list the data problems its check had found. Silent-error went from 30% to 21% (−9 points, interval −18 to 0), and each option grew by a median of 327 words. The direction over the asked years fell from 78% to 61%, failing the condition we had written down in advance. Rejected.

## Checking the checker

An eval that judges an agent can also be wrong. We split every judged miss on the recording-change pitfalls by where it arose. Of 235 such misses across ten runs of the agent, 69 (29%) were grader errors: the agent had disclosed the problem, and the LLM grader wanted different words. We now re-judge those pitfalls with two blind readers working from a written rule. A human check of about 60 items, labelled without seeing any machine verdict, decides which scorer we use on the held-out set: agreement `[M2]`.

The same split explained a stubborn failure. Often the agent *found* the data problem in its own check and still left it out of the conclusion. That happened in 73% of cases when no rule tied that kind of finding to the conclusion, and in 6% when one did. Distance in the context window, the step limit and "never saw it" were each tested and ruled out. Under the final candidate, this failure is down to about one in thirty options.

## What the held-out test says

The final test runs the original prompt, the kept base, and the final candidate side by side, the same day, on ten new questions that were frozen before the last change and have never been used to design a prompt. The scoring view, the metrics and the rule for "the final harness generalises" were written down before the run.

- Silent-error, final vs original: `[E012]` points `[CI]`.
- Final vs kept base (the effect of the recording-change rule alone): `[E012]`.
- Direction given over the asked years: `[E012]`.
- Verdict: `[E012: supported / not shown / refuted]`.

We will report this result whatever it shows.

## What this does not show

- **One model, one dataset.** Everything here is GPT-6 Luna on NYC crash records. The rules are written to be general; whether they transfer is untested.
- **Small samples.** Comparisons use 7 to 25 questions with one or two repeats. Most intervals are wide, and a 14-point day-to-day swing is real.
- **Model judges.** The grader and the re-judge readers are LLMs. The human check covers about 60 items.
- **Development reuse.** The questions behind most of the numbers above were used across several rounds of changes. Only the held-out set is clean, and even there the question texts were read once while writing the protocol, after the final prompt was hashed.

## What we would tell another team

Pair every error metric with a metric of whether the question was answered, and watch both. Decide what would count as success before you run anything, and run the things you compare on the same day. Check the checker: some of what looks like agent failure is grader failure. And keep the ideas that did not work in the write-up. Three rejected changes taught us more about this agent than the one we kept.
