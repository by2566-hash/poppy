# Second-pass review of the final poster, report and blog (2026-12-06, versions of 03:31–03:32)

Read-only. Checked against `REVIEW_FINAL_2026-12-06.md`, `TERMINOLOGY.md` and the primary records.

## 1. Verified as fixed

**Report**
- Table 1 (configurations × components × evaluated-on) is present and correct.
- Internal IDs moved to one footnote.
- One name for each metric ("direction over the requested years", "pitfall check").
- "Silent error" is defined in the abstract.
- Figure 2 has full component labels plus the direction ablation.
- Judges are named.
- Gold coverage is quantified.
- Length and rubric alignment are addressed.

**Poster**
- No internal IDs.
- The road-rage pass/fail pair is in place.
- The paired-difference chart is in place.
- The direction figure is in place.
- The PCF diagram shows components per stage.
- Silent error is defined under the headline.
- The bottom strip is larger.

**Blog**
- The opening now states that both bus charts missed the vehicle-coding change.
- Plain-language names, glossed once.

## 2. New factual error (fix in report and blog)

**The narrowing is attributed to the wrong component.**
- Report §3, "Why we removed the guard": "Later, the year-by-year recording check prompted answers about shorter periods."
- Blog: "We next tried a year-by-year recording check … The agent began answering for cleaner, shorter periods."

The record says the narrowing came from the **first wording of the disclosure rule**, which offered the agent a choice to "either limit the comparison to years recorded the same way or say …" (`experiments/E011-generalisation/ROUND2.md` L41; `PREFREEZE.md` L94–98: 20/31 options answered 2016/17–2025 instead of the asked window). The fix kept the check and changed the disclosure wording.

Suggested text: "Later, the first wording of the recording-change disclosure let the agent replace the requested years with a shorter, consistently recorded period: direction over the requested years fell from 95% to 30% … We reworded it to keep the requested comparison and allow a shorter one only in addition."

## 3. Still open from the final review

**Report**
1. **Research questions are still implicit** (motivation, problem and approach, 20 points). §1 ends with "We ask what the accompanying conclusion can support." Add the two RQs and the three properties of a trustworthy answer (REVIEW_FINAL §2.2).
2. **"Pre-registered" has disappeared from the report.** The paper now only says "we fixed the primary scoring view before evaluation" and "the protocol required". This undersells the strongest methodological point. Restore it once, precisely: "The protocol, prompts, scorer and reference items were hash-frozen before the held-out run."
3. **No conclusion paragraph.** The paper ends on "Measuring direction given exposed the cost of the partial-answer guard." Add 2–3 sentences: the answer to each RQ in one line, then what to do next (a second annotator, vehicle-coding checks, another dataset or model). This is the "insights" part of a 20-point criterion.
4. **Per-question breakdown** (REVIEW_FINAL §3.1) is not included. The owner decides; it is post-hoc. It is the strongest available answer to "is the gain driven by one or two questions?" (5 better / 0 worse / 4 tied vs PCF-base; three questions fail in every configuration).
5. **Ambiguous vs insufficient split** (93 / 92 / 54% vs 7 / 29 / 7%; `E012-heldout/report.txt` L57–58) is not included. One sentence.
6. **Multiplicity** clause not added (two pre-registered contrasts, one descriptive).

**Poster**
1. **Reading order.** PCF is still at the bottom left, after the results. Move it to the top-left column so the path is problem → approach → result.
2. **Absolute rates are still missing** (63% / 70% / 38%; ENUM's 27/43 appears nowhere). Add them to the difference chart's labels or a line under it.
3. **No sponsor line.** Say why 99P cares, one line under the title band.
4. **PCF-v4 is undefined on the poster** (direction figure, left panel). Add "(PCF-base + partial-answer guard)" or relabel it "with guard (21 questions)".
5. Optional: give the road-rage pair two small FAIL/PASS quote boxes.

## 4. Estimate after this pass

- Report: about 41–43 / 50 now. About 45–47 / 50 with §2 and §3 items 1–3 fixed; these are three short paragraphs and do not need extra space if the abstract is trimmed slightly.
- Poster: content 4–5 / 5, presentation 3.5–4 / 5. The reading-order move and the absolute rates are the two cheapest gains.
