# Final review of the poster and report against the course rubric (2026-12-06)

Reviewer: Claude (TL session), acting as an independent reviewer. Read-only: no deliverable was edited. One read-only, zero-API-call analysis was run on the saved held-out scores (§3.1); it reproduces the published totals exactly (ENUM 27/43, PCF-base 28/40, PCF-final 15/40).

## 0. Verdict

| Component | Criterion | Estimate now | After the fixes below |
|---|---|---|---|
| Report | Motivation, problem, approach (20) | 15–16 | 18 |
| Report | Results, evaluation, insights (20) | 16–17 | 18–19 |
| Report | Clarity and organization (10) | 6–7 | 9 |
| Poster | Project content (5) | 4 | 5 |
| Poster | Presentation and communication (5) | 3 | 4–5 |
| Poster | Technical understanding (10) | depends on the team; Q&A prep in §5 | |

**Strengths a grader will credit:**
- honest, bounded claims;
- a pre-registered held-out test with paired, question-clustered intervals;
- an audit that rejects the grader with higher agreement because it passed human-rated failures;
- a design decision reversed by evidence (the partial-answer guard);
- limitations stated with numbers.

**What costs points:**
- The terminology pass was not applied. Internal IDs now appear in poster headings, and two configuration names in the report are undefined.
- The problem formulation is implicit.
- The held-out result is never broken down by question, and that breakdown carries the most important insight (§3.1).

**As a top-venue reviewer** (for calibration only; the course grades within semester scope): a workshop would likely accept it. A main venue would reject it on scale (9 questions, one model, one dataset, team-authored rubric, a single author-auditor). Within the course rubric it is a strong project whose score is now limited by communication, not by substance.

## 1. Blocking for printing the poster

1. **Internal IDs in poster headings and body:** "(TB01)", "Both failed TR04", "(TB02)", "TR06 FAIL (Q002)", "TR06 PASS (Q027)", "PCF-v4". A course grader cannot parse these, and they spend the poster's most visible lines.
   - Fix: "vehicle-coding check FAIL", "contributing-factor recording check FAIL/PASS".
   - Drop the question, item and audit IDs.
   - Define PCF-v4 where it appears ("PCF-base plus the partial-answer guard").
   - See `TERMINOLOGY.md` §2 and §6.
2. **Reading order.** The approach (Plan–Check–Finalize) sits small at the bottom left, after the results. The rubric's "presentation" point rewards a clear path: problem → approach → result → why → trust.
   - Fix: move the PCF diagram to the top-left column, under the title, with the components labelled inside each stage (`TERMINOLOGY.md` §4).
   - The bus/road-rage pair can follow it as "what the checks catch and miss".
3. **Absolute rates are gone.** The poster shows only differences; ENUM's 27/43 appears nowhere. Add the three rates next to the configuration labels of the difference chart, or as one line under it: "63% (27/43) · 70% (28/40) · 38% (15/40)".
4. **Sponsor motivation is missing on the poster.** Add one line under the title band: why 99P cares (mobility trends from administrative records whose recording changes over time).
5. **Text size.** The bottom strip and the captions are too small for 36 × 24 in viewed at 1.5–2 m. Minimum body text about 24 pt equivalent at print size.

## 2. Report: clarity and formulation (fix before 12/14)

1. **Terminology pass not applied** (`TERMINOLOGY.md`).
   - **PCF-core** (§2, Fig. 2 "core") and **PCF-v4** (§3) are used but never defined. Add Table 1 (configurations × components, with an "Evaluated on" column); the LaTeX is in `TERMINOLOGY.md` §3.
   - One metric still has three names: "requested years", "requested-span" (twice), "requested-window".
   - "trap" and "pitfall" are both used ("40 trap items", "other trap families").
   - Internal IDs in the body: E012, TB01, TB02, TR06, Q002, Q027. Move them to one footnote pointing to the claim register.
2. **Problem formulation is implicit (20-point criterion).** There is no stated research question and no definition of a "good" answer before the results. Add two sentences at the end of §1:
   - RQ1: which configuration gives fewer silent errors on new questions without giving up the requested comparison;
   - RQ2: what an evaluation needs to compare them reliably.
   - Plus the three properties: correct in context (silent-error rate), responsive (direction given), faithful to the question (requested years, no silent narrowing).
3. **"Silent error" is used in the abstract, §1 and §2 but defined only at the bottom of page 2.** Move the one-sentence definition to §1, right after Figure 1.
4. **"Pre-registered"** should say what that means here: "protocol, prompts, scorer and gold hash-frozen before the run". A reviewer reads "pre-registered" as a public registry.
5. **Multiplicity.** Three contrasts are reported with unadjusted 95% intervals. One clause:
   - Final vs base was the pre-registered gate.
   - Final vs ENUM was the pre-registered generalisation statement.
   - Base vs ENUM is descriptive.
6. **Abstract** packs eleven numbers. Keep the three rates, the two differences, the fragility clause and 1/23 → 22/23; drop the rest to the body.
7. **Workflow vs configuration**: "options from the final workflow" → "options from PCF-final".

## 3. Report: results and insights

### 3.1 The missing per-question breakdown (highest-value addition)

Silent errors per question in the primary view: options with at least one silent error / options. This is post-hoc and descriptive, recomputed from the saved scores with no new runs or rescoring, and the totals match the report.

| Question | ENUM | PCF-base | PCF-final |
|---|---|---|---|
| bus crashes (TB01) | 4/4 | 5/5 | 4/4 |
| road rage (TB02) | 5/5 | 5/5 | **0/4** |
| intersections (TB03) | 5/5 | 4/4 | 5/5 |
| TB04 | 2/4 | 1/2 | 0/4 |
| where crashes rise fastest (TB06) | 6/6 | 5/6 | **1/5** |
| emergency vehicles (TB07) | 4/4 | 4/4 | 4/4 |
| TJ01 | 0/4 | 2/5 | 1/4 |
| TJ02 | 1/6 | 0/4 | 0/6 |
| TJ03 | 0/5 | 2/5 | 0/4 |
| **Total** | 27/43 | 28/40 | 15/40 |

Source: `experiments/E012-heldout/results/*/scores.csv` with the primary-view adjudication labels, loaded exactly as in `pipeline/report.py` (`load(..., "primary")`, `se()`).

What this shows, and a grader will see it as insight:
- **PCF-final never did worse than PCF-base on any question.** It was better on 5 of 9 (TB02, TB04, TB06, TJ01, TJ03) and tied on 4.
  - Against ENUM: better on 4 (TB02, TB04, TB06, TJ02), worse on 1 (TJ01, 0/4 → 1/4), tied on 4.
  - This question-level consistency is a more robust statement than the pooled interval.
- **The gain is concentrated.** TB02 (5 → 0) and TB06 (5 → 1) account for 9 of the 13-option drop versus PCF-base. The interval excluding zero rests largely on two questions.
- **There is a floor.** Three questions (bus, intersections, emergency vehicles) fail in every option of every configuration (13 options in each arm). These are vehicle-coding and location-definition problems that no safeguard targeted. This is the concrete form of "what remains unsolved".

Recommendation:
- Report: add this as a compact 9 × 3 dot or heat-map panel beside Figure 3, or as a small table. One paragraph: no question got worse vs base; the gain is concentrated in two recording-change questions; three questions form a floor.
- Poster: one line under the difference chart.
- Label it as a post-hoc description of the pre-registered result. Whether to include it is the owner's call, because the analysis was not pre-registered.

### 3.2 Other result-level points

- **Question type** (already in `report.txt`, not in the report): on ambiguous questions 93% / 92% / 54%, on insufficient questions 7% / 29% / 7%. The improvement is entirely on ambiguous questions, which is where the project's problem lives. One sentence.
- **Figure 2 right panel** mixes counts (1/23, 22/23) with a percentage axis. Fine, but label the bars "4%" / "96%" as the poster does, for consistency.
- **"Final met the pre-specified tolerance … on the observed rates"** with a −9 [−36, +12] interval. Good honesty. Add "the interval is too wide to rule out a larger drop" so the reader does not have to infer it.

## 4. Poster: other points

- The road-rage matched pair is the best element on the poster, a concrete fail-vs-pass on identical numbers. Give it a tiny visual: two quote boxes, red FAIL / green PASS. Text only undersells it.
- "Why we removed a safeguard": correct, and now visual. The left panel's x-label "PCF-v4" needs the definition (§1.1).
- "Who checked the grader?" is accurate and honest. Consider a two-bar mini-chart (passed human-rated failures: 9/13 vs 0/13); it is the most memorable evaluation insight.
- Bottom "How well did it still answer?" restates numbers without the interval. Add [−36, +12] or the word "wide".

## 5. Q&A preparation (technical understanding, 10 points)

Every member should be able to answer these in two sentences:

1. **Why compare with both ENUM and PCF-base?**
   ENUM measures the whole system against the starting point. PCF-base isolates the value of the final check-and-disclosure pair. They answer different design questions.
2. **Why are intervals computed over questions, not options?**
   Options from one question are correlated, and there are only 9 independent questions.
3. **Is the improvement driven by one or two questions?**
   Partly: road rage and "where crashes rise fastest" carry most of it. But PCF-final was never worse than PCF-base on any of the 9 (§3.1).
4. **Where does the method still fail?**
   Vehicle coding (bus, emergency vehicles) and location definitions (intersections). Three questions fail in every configuration.
5. **The grader is the same model as the agent. Why trust it?**
   Recording-change checks were re-decided by blinded adjudicators from another model family and audited by a human. The rubric grader alone agreed with the human on only 6/20 disputed items.
6. **Why reject the grader that agreed with the human more often?**
   It passed 9 of 13 items the human failed. For a safety check, leniency is the costly error.
7. **Is this teaching to the test?**
   The gold was written before the final prompt. Vehicle coding was not fixed. No untargeted family got worse beyond the preset threshold. Trend answers were preserved. Reader comprehension was not tested.
8. **Why did you remove a rule that reduced errors?**
   Its error effect was −4 [−27, +21], while trend answers fell from 96% to 4%. It made the agent stop answering.
9. **Answers are 2.5× longer. Is that the real effect?**
   We did not control for length; this is a stated limitation. The direction metric checks that the answer still answers.
10. **What would you do next?**
    - a second human annotator;
    - a values-only reverse-inference test of question fidelity;
    - targeted checks for vehicle coding and location definitions;
    - a second dataset or model.
