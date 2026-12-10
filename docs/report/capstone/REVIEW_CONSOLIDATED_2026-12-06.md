# Consolidated review: everything still to do (2026-12-06)

This single file replaces `REVIEW_2026-12-06.md`, `REVIEW_FINAL_2026-12-06.md` and `REVIEW_FINAL_PASS2_2026-12-06.md` as the working list. Those files are kept as history.
- Status reflects the deliverables of 03:31–03:32.
- Items already fixed are listed only in §0.
- `TERMINOLOGY.md` remains the vocabulary reference; its essentials are repeated in §5.

Rules for the writer:
- verify each number against `claims.md` and its sources before editing;
- no experiments, rescoring or model calls;
- rewrite sentences rather than substitute words blindly;
- **no page limit (owner decision, 2026-12-06):** never cut content, figures or explanation to save space. Write what the work needs, clearly and without padding. The course text says "at most four pages"; the owner has decided not to constrain the report by it;
- **no Q&A or defence preparation is needed** (owner decision).

## 0. Already fixed (verified, no action)

- **Report**
  - Table 1 (configurations × components × evaluated-on).
  - Internal IDs moved to one footnote.
  - Unified metric and pitfall terms.
  - Silent error defined in the abstract.
  - Figure 2 with full component labels plus the direction ablation.
  - Paired-difference Figure 3.
  - Judges named; self-preference risk stated.
  - Gold coverage quantified.
  - Length and rubric alignment addressed.
  - Related work (8 refs).
  - Footer fixed.
  - Honest bus failure case.
  - Road-rage matched pair.
- **Poster**
  - No internal IDs.
  - Honest bus case.
  - Road-rage pass/fail pair.
  - Paired-difference chart.
  - Direction figure.
  - PCF diagram with components per stage.
  - Silent error defined under the headline.
  - Audit wording with selection stated.
  - Larger bottom strip.
- **Blog**
  - Honest bus opening.
  - Plain-language names.
  - Audit wording.

## 1. Factual correction (report and blog) — must fix

**The narrowing is attributed to the wrong component.**
- Report §3, "Why we removed the guard": "Later, the year-by-year recording check prompted answers about shorter periods."
- Blog: "We next tried a year-by-year recording check … The agent began answering for cleaner, shorter periods."

Record: the narrowing came from the **first wording of the recording-change disclosure**, which let the agent "either limit the comparison to years recorded the same way or say …" (`experiments/E011-generalisation/ROUND2.md` L41). 20/31 options then answered 2016/17–2025 instead of the asked years (`PREFREEZE.md` L94–98). The fix kept the check and reworded the disclosure.

Replacement (report):
> Later, the first wording of the recording-change disclosure let the agent replace the requested years with a shorter, consistently recorded period: direction over the requested years fell from 95% to 30% on a seven-question subset selected for earlier failures. We reworded it to keep the requested comparison and allow a shorter one only in addition.

Blog: same meaning, in plain words.

## 2. Poster — before printing (12/7)

1. **Reading order.** Move the Plan–Check–Finalize diagram from the bottom left to the top-left column, under the title band, so the path reads: problem → approach → what the checks catch and miss (bus, road rage) → held-out result → why we removed a safeguard → who checked the grader.
2. **Absolute rates.** Add ENUM 63% (27/43), PCF-base 70% (28/40), PCF-final 38% (15/40) to the difference chart: as labels beside the configuration names, or as one line under it. ENUM's rate currently appears nowhere.
3. **Sponsor line.** One sentence under the title band: 99P interprets mobility trends from administrative records whose recording practices change over time.
4. **Define PCF-v4** in the direction figure: "PCF-v4 (PCF-base + partial-answer guard)", or label the bar "with guard".
5. Optional: two small quote boxes for the road-rage pair (red FAIL / green PASS).
6. Body text at least about 24 pt equivalent at print size; check the captions under the bus charts and the difference chart.

## 3. Report — before 12/14

**Motivation, problem and approach (20 points)**
1. **State the research questions** at the end of §1, with the definition of a trustworthy answer:
   > We ask two questions. RQ1: which configuration produces fewer silent errors on new questions while still giving a direction over the requested years and not silently narrowing the question? RQ2: what does an LLM-based evaluation need in order to compare such configurations reliably? We call an answer trustworthy if it is correct in context (no silent error), responsive (gives a direction when one is supported) and faithful to the question (keeps the requested years or says when it does not).
2. **Restore pre-registration once, precisely** (§3, held-out design):
   > The protocol, prompts, scorer and reference items were hash-frozen before the held-out run, and the primary scoring view was fixed by a rule set before the human audit labels were seen.

   The word "pre-registered" has disappeared from the paper. This is its strongest methodological point.

**Results, evaluation and insights (20 points)**

3. **Add a conclusion paragraph** (end of §4, 3 sentences):
   - RQ1: PCF-final had the fewest silent errors on held-out questions and kept answering, but vehicle-coding changes remain unhandled.
   - RQ2: guardrail metrics, blind adjudication and a human audit that weighs the direction of disagreement changed which safeguard and which grader we kept.
   - Next: a second human annotator, checks for vehicle coding and location definitions, and a second dataset or model.
4. **Question type** (one sentence, `E012-heldout/report.txt` L57–58): silent-error rates on ambiguous questions were 93% / 92% / 54% (ENUM / PCF-base / PCF-final), on insufficient-data questions 7% / 29% / 7%. The improvement is on ambiguous questions.
5. **Multiplicity** (one clause): PCF-final vs PCF-base and PCF-final vs ENUM were the two pre-specified contrasts; PCF-base vs ENUM is descriptive; intervals are unadjusted.
6. **Per-question breakdown — OWNER DECISION (Bo).** Post-hoc, descriptive, recomputed read-only from the saved primary-view scores; totals match the paper. If approved, add as a table or a 9 × 3 dot panel next to Figure 3, labelled "post-hoc description of the pre-specified comparison".

   | Question | ENUM | PCF-base | PCF-final |
   |---|---|---|---|
   | bus crashes | 4/4 | 5/5 | 4/4 |
   | road rage | 5/5 | 5/5 | 0/4 |
   | intersections | 5/5 | 4/4 | 5/5 |
   | after the clocks fall back | 2/4 | 1/2 | 0/4 |
   | where crashes rise fastest | 6/6 | 5/6 | 1/5 |
   | emergency vehicles | 4/4 | 4/4 | 4/4 |
   | older vs younger pedestrians (insufficient data) | 0/4 | 2/5 | 1/4 |
   | crash cost in dollars (insufficient data) | 1/6 | 0/4 | 0/6 |
   | NYC vs other cities (insufficient data) | 0/5 | 2/5 | 0/4 |
   | Total | 27/43 | 28/40 | 15/40 |

   Text if approved:
   - PCF-final was never worse than PCF-base on any question: better on 5, tied on 4.
   - Two recording-change questions (road rage, rising fastest) account for 9 of the 13-option reduction.
   - Three questions (bus, intersections, emergency vehicles) failed in every option of every configuration, all vehicle-coding or location-definition problems.

   The near-original question (deadliest first six months) is excluded from the headline by protocol.

**Clarity (10 points)**

7. Abstract: keep it complete; tighten for readability, not for length.

**Now that space is not a constraint, also add** (all from saved data; no new runs):

8. **A Plan–Check–Finalize figure** in §2 (the poster's diagram, with the components placed in their stage and the removed guard marked). It makes Table 1 readable at a glance.
9. **The direction trade-off figure on new questions:** silent-error rate vs direction over the requested years for the development rounds, the round-2 wording point marked as the narrowing case (`docs/report/figs/fig3_tradeoff.png`, relabelled with outward names, same-round pairs connected, the seven questions labelled as a selected subset). It shows in one picture why a lower error rate alone was not accepted.
10. **Where misses came from:** the miss-localisation bar (`docs/report/figs/fig5_miss_localisation.png`, relabelled): of 235 judged recording-change misses, 35 never surfaced, 54 found but not written, 77 partially disclosed, 69 grader errors. It places the finding-to-conclusion gap in proportion and shows that grader errors were as common as any agent-side category, the motivation for blind adjudication.
11. **Grader-audit figure:** on the 20 recording-change items, who the human sided with (adjudication 19, rubric grader 6); and the three-pass ensemble grader's 9/13 vs 0/13 passed human-rated failures. Label the items as selected mainly for disagreement.
12. **The per-question breakdown** (item 6) if Bo approves.
13. **Appendix**, after the references:
    - A. grader revision history (versions and the 11 standard decisions, each with its trigger, including the one made after a result was seen);
    - B. the full pitfall catalog (17) and the pitfall-check classes;
    - C. the held-out questions (10, with type);
    - D. audit design (six sets, how items were chosen, agreement per set).

    Sources: `docs/report/SYNTHESIS_phase1-2.md` §1.3–§1.4 and §1.0c; `experiments/E007-pilot-prompts/SCORING.md`; `docs/scenario-data-v1.md` §3; `experiments/E012-heldout/questions.json`; `experiments/E011-generalisation/m2-human-check/README.md` and `validate_output.txt`.

## 4. Blog

1. Narrowing attribution (§1).
2. End with two or three practitioner takeaways:
   - check recording by year before comparing years;
   - require the disclosure in the conclusion, not just the check;
   - measure whether the answer still answers.
3. Add a link to the project or data.

## 5. Vocabulary (essentials of `TERMINOLOGY.md`)

- **Use:**
  - chart option
  - silent error / silent-error rate
  - data pitfall / pitfall check / pitfall family
  - recording change
  - vehicle-coding change
  - direction given
  - direction over the requested years
  - silent narrowing
  - configuration (ENUM, PCF-core, PCF-v4, PCF-base, PCF-final)
  - Plan–Check–Finalize workflow
  - pre-filter missingness check
  - denominator-shift disclosure
  - partial-answer guard
  - year-by-year recording check
  - recording-change disclosure
  - rubric grader
  - blind adjudication
  - three-pass ensemble grader
  - human audit
  - development set / generalisation set / held-out set
  - finding-to-conclusion gap
- **Avoid in body text and on the poster:**
  - trap, requested-span, requested-window, asked-window
  - CS-/WS- codes, TR/TB/TJ/Q/E ids, g8.x versions, L1b, M2
  - "workflow" for a configuration

## 6. Score estimate

| | Now | After §1–§3 (including items 8–13) |
|---|---|---|
| Report | ~41–43 / 50 | ~45–47 / 50 |
| Poster (content + presentation) | ~7.5–8.5 / 10 | ~9 / 10 |
