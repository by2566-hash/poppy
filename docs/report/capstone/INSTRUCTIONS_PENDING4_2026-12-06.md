# Four owner-approved additions (Bo, 2026-12-06)

> **Scope note (added later the same day):** Bo has since decided that only the 4-page report matters, and the adjudicator model is known (Claude Opus 5.5). Apply this file as mapped in `WRITER_INSTRUCTIONS_2026-12-06.md` §6, which takes precedence. Also replace "planted" in item 2 with "known": the pitfalls are properties of the data.

These close the four items left pending in `COVERAGE_PHASE1_2026-12-06.md`. Use only the numbers below; each was checked against the source named in its section.

Constraints:
- No experiments, rescoring or model calls.
- Keep Table 2, the three restored disclosures and every existing number unchanged.

## 1. Origin of PCF

**Where:** R4 §2, one sentence. RX §2 "Development", one to two sentences.

Source: `E010-loop/ITERATIONS.md` L48–55 (profile), L49 (traces); `SYNTHESIS.md` §1.1 item 8.

**R4:**
> Event traces from November 8 showed the agent querying missing values yet leaving them out of its conclusion, and adding a data profile to the context did not help (50% versus 49% silent errors), so PCF asks the agent to check the data itself before fixing its plan.

**RX:** the same sentence, plus one more:
> This was the first sighting of the finding-to-conclusion gap that we later counted (Section 3).

## 2. Early problem signal

**Where:** RX §1 only, two to three sentences.

Source: `E003-opencode-smoke` REPORT; `E004-opencode-baseline/REPORT.md` L3–6; `E009-enumerate/ITERATIONS.md` L51–77.

> In early baselines with free OpenCode models, the agents flagged none of four planted data pitfalls, and one model proceeded with a single reading on three of seven questions while making misleading claims. The four approaches we then piloted repeated the same framing failures: the missing-location pitfall went undisclosed in all nine enumerated options. This suggested that the generation strategy was not the bottleneck and that the agent needed to check the data.

## 3. Change-admission rule as a method

**Where:** RX, a short paragraph in the methods (§2).

Source: `SYNTHESIS.md` §2.3 C4; `E011-generalisation/PREFREEZE.md` L581–600; `ITERATIONS.md` L661.

> A component entered the agent only if:
> - it used general wording, not question-specific text;
> - an ablation showed it was needed;
> - it did not reduce direction over the requested years by more than ten points;
> - it passed a held-out set frozen before its design.
>
> We changed one component at a time against same-day baselines. The rule rejected one of our own candidates: a required structured caveat field lowered silent errors in development but reduced direction over the requested years by 17 points [−32, 0] and added a median of 327 words, so we did not adopt it.

## 4. Feedback between system and evaluation

**Where:** RX, in words. No new figure.

**(a)** Reorder RX: move "Why we removed the guard", the trade-off figure, "Finding-to-conclusion gap" and "Tracing recording-change misses" from §3 into §2 (development), before the held-out results. Alternatively, retitle §3 so that it no longer says "on new questions".

**(b)** At each design change, add a short clause naming the measurement that triggered it:

| Change | Clause |
|---|---|
| PCF check step | "after traces showed findings left out of conclusions" (item 1) |
| Partial-answer guard removed | "after direction given exposed over-caution" |
| Recording-change disclosure added | "after recording-change pitfalls remained the main failures on the generalisation set" |
| Disclosure reworded | "after the requested-years measure showed silent narrowing" |
| Caveat field rejected | "under the admission rule" (item 3) |
| Blind adjudication | "after the rubric grader failed disclosures that lacked the reference's exact numbers" |
| Direction measures introduced | "because the silent-error rate cannot see a withheld answer" |

**(c)** Optional appendix table: the 13 feedback arrows in `SYNTHESIS.md` §1.2 ("Feedback between the two lines"), with columns Direction / Finding / Led to. Use outward names.

## Also apply (if not yet applied)

- `INVENTORY_METHODS_2026-12-06.md` D1–D7, especially D1, the ensemble-grader description.
- `REVIEW_COVERAGE_2026-12-06.md` §1–3: reverse inference, embedding, rephrasing, question sets.
