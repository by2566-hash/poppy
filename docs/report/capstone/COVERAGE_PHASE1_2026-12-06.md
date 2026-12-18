# Phase 1 coverage audit: what the deliverables say, at what depth, and with which causal links (2026-12-06)

Read-only. No deliverable was edited.
- **Phase 1 source:** `docs/report/SYNTHESIS.md`. Sections used: §1.2 (two lines and feedback), §1.4 (grader history), §1.5 (turning points), §1.6 (dead ends), §1.1 (owner decisions), §2.3 (contributions) and §2.5 (finding cards).
- **Deliverables checked:**
  - **R4** = `report.tex` (4-page submission, 05:02).
  - **RX** = `extended/report.pdf` source (`main.tex` + `appendix.tex`, 04:16).
  - **P** = `poster.tex` (05:06).
  - **B** = `blog.md` (05:08).
- Owner decision §1.1 item 14 stands: mentor asks that were never run are not discussed outward. They are listed only so the table is complete.

**Depth legend**

| Mark | Meaning |
|---|---|
| — | absent |
| ○ | named only |
| ◐ | result stated (with numbers), but no cause or link to the next step |
| ● | result + why it happened + what it changed |

## 0. Structure-level findings

1. **The "two lines plus feedback" spine (§1.1 item 5) is not visible as structure in any deliverable.** RX is organised as problem → development → held-out → evaluation confidence. Of the 13 documented feedback arrows (§4), 3 are stated causally in RX, 4 partly, 6 not at all. A reader sees *what* changed, rarely *which measurement forced it*.
2. **RX §3 is titled "What changed on new questions?" but its second half is development material.** It contains: why we removed the guard, the trade-off figure, the finding-to-conclusion gap and the miss localisation. So the design rationale comes *after* the held-out result, inverting the causal order. (R4 places the guard paragraph in §2, which is correct.)
3. **R4 never explains why PCF-final needs a disclosure, not only a check.** The finding-to-conclusion gap (46/63 vs 8/124) and the miss localisation (35/54/77/69) are in RX only. R4 says "carries observed recording changes into the written interpretation" without the evidence that this is the missing step.
4. **Teammate work is entirely absent:** rephrasing robustness, chart-only reverse inference, the 20-question clear set, embedding similarity, the demo code. See `REVIEW_COVERAGE_2026-12-06.md` §1–2.
5. **The preliminary stage (September → midterm) is compressed to one sentence** in R4 and RX, without the evidence that motivated the project: E003/E004 silent errors, and identical framing failures across A–D.
6. **R4 and RX disagree on title and author order.**
   - R4: "Silent Errors in LLM-Generated Crash Charts"; Bo, Chloe, Jintong.
   - RX: "Checking What a Crash Chart Can Support"; Chloe, Jintong, Bo.

## 1. Preliminary stage (September → 10-23 midterm)

| Phase 1 item | R4 | RX | P | B | Link it carries (Phase 1) | What is missing |
|---|---|---|---|---|---|---|
| Problem signal: E003/E004 agents gave confident, context-wrong answers; 0/4 traps flagged | — | — | — | — | Origin of the "silent error" construct (TP1) | Where the problem came from. All versions motivate it with a *held-out* example (bus) instead. |
| TP1: evaluation layer becomes the product (Ryan's two-level framing, 10-09) | — | ○ (contribution sentence) | — | — | Why ~80% of the work is evaluation | Not stated anywhere |
| Models: mimo first, then GPT-6 Luna (TP2, TP3; 403 errors, `steps=1` narration) | ○ (Luna only) | ○ ("Later configurations used GPT-6 Luna") | ○ | — | Why one model, why a bounded agent run | mimo never mentioned |
| Four approaches A–D on 6 pilot questions | ◐ (one sentence, no numbers) | ◐ (+ Self-Refine, CRITIC, VS refs) | — | ● (paragraph, reason "kept readings visible") | D chosen by team judgement; no blind ranking (disclosed in R4, RX, B) | Completion numbers (mimo A 5/6, B 5/6, C 2/6; Luna 6/6) |
| Same framing failures across all four approaches (TR05 undisclosed 9/9; TR01 3/3) | — | — | — | — | **Key link:** the generation strategy was not the problem → move to data checks (line 1) | The bridge from the preliminary stage to PCF is missing |
| Instrument lessons: number-derivability oracle 0 true positives / 307 numbers → claim-level checks; claim judge TPR 4/7 → aid only | — | — | — | — | TP4; why the unit of scoring is the claim and the chart option, not the number | Absent. It was planned for validity section E1 |
| Midterm: no direction-changing feedback | — | — | — | — | — | Fine to omit |

## 2. Line 1: architecture, prompt and harness

| # | Phase 1 item | R4 | RX | P | B | Link (Phase 1) | Gap in deliverables |
|---|---|---|---|---|---|---|---|
| S1 | Data profile in context: 50% vs 49% same day; the agent's own missing-value checks fell 0.7 → 0.1 per run | — | ◐ (50 vs 49) | — | — | TP8: "facts in context are not acted on" → give an *action step* | The mechanism (displaced own checks) and the link to PCF are missing |
| S2 | Coverage slot / just-in-time notes (68–80%) | — | — | — | — | Forced grader decision 9 | Only via Appendix A decision list (RX) |
| S3 | PCF-core (Plan → Check → Finalize): 42% → 22% same day; 41% under the earlier standard; decision 10 post-result | ● (Fig 2 + caption disclosure) | ● (dev paragraph + Appendix A) | ○ (workflow box) | ● | **Designed from 11-08 traces** (H3c: the agent saw missing values and did not disclose them), §1.1 item 8 | Neither report says *why* a check step was introduced. The H3c → PCF arrow is absent |
| S4 | Bundled v4 draft 38% vs 22% → reverted; nested single changes 19 → 36 → 22 → 11% | ● (nested bars) | ● (development figure) | — | — | TP9: one change at a time | The bundled draft and the rule are absent, so the nested design looks arbitrary |
| S5 | PCF-v4 on the 21-question generalisation set: 74% → 45%; direction given 84% → 18% | ◐ | ◐ | — | ● | **A pre-registered regression rule tripped** (DG-1 was frozen before E011 labels). The evaluation caught its own best version by a rule set in advance, not by hindsight | "Pre-registered" and "rule tripped" are absent from R4, RX and B. Without them this reads as post-hoc |
| S6 | Ablation: guard 1/23 vs 22/23; SER −4 [−27, +21]; guard retired | ● | ● | ● | ● | DG-1 → guard dropped | Complete |
| S7a | Why the year-by-year check plus disclosure was added at all | ○ | ◐ ("finding-to-conclusion gap … motivated pairing") | ○ | ◐ | E011 left the recording-change families (TR01/TR04/TR06) unfixed → disclosure rule | The residual-failure trigger from E011 is absent |
| S7b | Round-2 wording narrowed the years: 18/19 → 6/20; 20/31 options used 2016/17–2025 | ◐ | ● (Fig. + 20/31) | — | ● | TP12; created the requested-years metric and the fidelity label | — |
| S7c | Round 3: 76% → 31% (dev, same day); PCF-final 19/19 | — | ◐ (19/19 only; SER in figure) | — | — | The candidate that went to the held-out test | R4 never shows the development result of PCF-final itself |
| S8 | Structured caveat field rejected: requested-years direction −17 [−32, 0]; +327 words | — | ◐ (one sentence, figure round 4) | — | — | "The rules bind us too": the change-admission rule rejected our own candidate (F9) | The rule and the numbers are absent |
| S9 | Held-out test (E012) | ● | ● | ● | ● | — | Complete (including Table 2) |
| — | Demo harness switched to PCF-final (`final-code/`) | — | — | — | — | Outward, the delivered system is PCF-final | No code or demo availability statement anywhere |

## 3. Line 2: the evaluation layer

| § | Phase 1 item | R4 | RX | P | B | Link (Phase 1) | Gap |
|---|---|---|---|---|---|---|---|
| 2a | Claim-level checking (oracle dropped, claim judge) | — | — | — | — | TP4 | See §1 |
| 2b | Grader history g1 → g8.3, 11 decisions, triggers | ○ (decision 10 only) | ● Appendix A; ○ in body | — | — | Pattern: every revision was forced by a disagreement on run data, and **no human labels existed until the audit**. This is why the audit matters | That pattern sentence is absent from the RX body. It is the bridge from the grader history to the human audit |
| 2b | Second grader pass = stability, not validity (0.96–0.99) | — | ◐ ("872/923 repeat agreement") | — | — | Why agreement alone did not settle trust | The interpretation is absent |
| 2c | Rephrasing robustness (F2) | — | — | — | — | Mentor probe; question-wording reliability | Absent |
| 2c | Free number of options + interpretation field: no change (15/54 vs 15/42) | — | — | — | — | Mentor probe | Absent (optional) |
| 2c | Same-day baselines only: the profile "harm" was a baseline artefact (33% vs 51%) | — | ○ ("same-day baseline") | — | — | TP7; part of the comparison-validity argument (E6) | Absent |
| 2c | Run-to-run noise: up to 14 points SER, 22 points requested-years direction (PREREG L57) | — | ◐ (14 points) | — | — | TP13: **why** three configurations ran in the same blocks, twice | The design is stated, the reason is not |
| 2c | Grader test–retest: 13% flips on identical evidence | — | — | — | — | Motivated the ensemble candidate (g8.4) | Absent, so g8.4 appears without a motive |
| 2d | Reverse inference + embedding | — | — | — | — | Ryan 11-06 drift ask; F14 | Absent (`REVIEW_COVERAGE` §1) |
| 2e | Direction given (DG-1), frozen before E011 labels | ◐ | ● | ● | ● | Created because silent-error could not see the v4 regression | "Frozen before labels" is absent |
| 2e | Requested-years direction and the fidelity label | ◐ | ● (definitions) | — | ● | Created *after* round-2 narrowing (harness → eval arrow) | Presented as if planned from the start |
| 2e | Blind adjudication rules (TR01 12-03; TR04/TR06 12-04), each frozen before use | ◐ | ◐ | ○ | ◐ | Created because the rubric grader failed disclosures that lacked the gold's numbers (TP11) | The trigger and "frozen before use" are absent |
| 2f | Finding-to-conclusion gap: H3c anecdote (11-08) → counted (12-04) 46/63 vs 8/124 | — | ● (counts) | — | ◐ | Same *class* of failure seen first as an anecdote, then counted; motivated the disclosure | **Absent from R4.** The early H3c sighting is absent everywhere |
| 2f | Miss localisation 235 = 35 / 54 / 77 / 69; grader-input misses 0 | — | ● (figure) | — | — | Grader errors as common as agent errors → blind adjudication | R4 absent; "grader input 0" absent |
| 2f | Fixes considered for the gap and rejected (re-inject summary; same-model critic) | — | — | — | — | Connects to Self-Refine/CRITIC (already cited) | Absent (optional) |
| 2g | Pre-registration, hash freeze, scoring-view rule before audit | ● | ● | ○ | — | — | Complete |
| 2g | Human audit: 19/20 vs 6/20; 27/40 vs 21/40; 9/13 vs 0/13 | ◐ | ● | ● | ● | TP14: a mechanical rule chose the grader | Complete in RX |
| 2g | Unvalidated families (contributing factor 7/10, scope 7/10, other 8/10); 21/60 labels unsure (F12) | ◐ (scope only) | ◐ (no 21/60) | — | ◐ (7/10 scope) | "Part of the measurement error is the standard itself" | F12 absent |

## 4. Feedback arrows (SYNTHESIS §1.2): stated as cause → effect?

| # | Direction | Arrow | R4 | RX | B |
|---|---|---|---|---|---|
| 1 | eval → harness | Traces: missing values found but not disclosed → PCF (check step) | — | — | — |
| 2 | eval → harness | Profile audit → check asks for "missing in any form" | — | — | — |
| 3 | eval → harness | Direction given measured over-caution → guard dropped | ● | ● | ● |
| 4 | eval → harness | E011 recording-change families unfixed → disclosure rule | — | ◐ | ◐ |
| 5 | eval → harness | Finding-to-conclusion gap → structured caveat field tried | — | — | — |
| 6 | eval → harness | Requested-years audit → disclosure reworded | ◐ | ● | ● |
| 7 | eval → harness | Admission condition failed → caveat field rejected | — | ◐ | — |
| 8 | harness → eval | Coverage slot and check file → decision 9 | — | ○ (appendix) | — |
| 9 | harness → eval | PCF-core named the 2020 drop without a knowable cause → decision 8 | — | ○ (appendix) | — |
| 10 | harness → eval | Calendar and unit numbers → decision 10 (post-result) | ● | ● | — |
| 11 | harness → eval | v4 regression invisible to silent-error → direction given | ◐ | ◐ | ● |
| 12 | harness → eval | Disclosures without gold numbers failed → blind adjudication | — | ◐ | — |
| 13 | harness → eval | Round-2 narrowing → requested-years metric and fidelity label | — | ◐ | ◐ |

Totals in RX: 3 ●, 6 ◐/○, 4 —. The arrows absent everywhere are 1, 2 and 5. Arrow 1 is the origin of PCF itself.

## 5. Turning points TP1–TP14

| TP | Content | Appears in deliverables? |
|---|---|---|
| TP1 | Evaluation becomes the product | — |
| TP2 | Bounded agent run; one model | — |
| TP3 | + GPT-6 Luna and enumeration (mentor ask) | ○ (VS cited; no mentor link) |
| TP4 | Number oracle → claim-level checks | — |
| TP5 | Detection first: one script, one gold, one sheet | — |
| TP6 | Measurement only → prevention treatments (77/80 silent-error options carry four pitfall families) | — |
| TP7 | Same-day baselines | — |
| TP8 | Facts → action step (PCF) | — (result shown, turn not) |
| TP9 | Bundles → one change at a time | — (nested bars shown, rule not) |
| TP10 | Silent-error alone → plus direction given | ● |
| TP11 | Trust the rubric grader → blind adjudication | ◐ |
| TP12 | Round-2 → requested-years wording | ● (RX, B) |
| TP13 | One arm → 3 configurations × 2 runs, same blocks (because of noise) | ◐ (design yes, reason no) |
| TP14 | Mechanical rule picks the grader after the audit | ● |

## 6. Dead ends (outward-relevant only)

| Dead end | R4 | RX | P | B |
|---|---|---|---|---|
| Partial-answer guard | ● | ● | ● | ● |
| Round-2 disclosure wording | ◐ | ● | — | ● |
| Structured caveat field | — | ◐ | — | — |
| Three-pass ensemble grader | ● | ● | ● | ● |
| Data profile in context | — | ◐ | — | — |
| Bundled PCF-v4 draft | — | — | — | — |
| Coverage slot | — | — | — | — |
| Number-derivability oracle; claim judge as primary | — | — | — | — |
| Embedding as drift metric; values-only round trip | — | — | — | — |
| VisJudge-7B (ranker, not adopted) | — | — | — | — |
| Fixes for the gap (re-inject, same-model critic) | — | — | — | — |

## 7. Finding cards (§2.5) and contributions (§2.3)

| Finding | R4 | RX | P | B |
|---|---|---|---|---|
| F1–F2 Held-out contrasts | ● | ● | ● | ● |
| F3 PCF-base does not beat ENUM (+7 [−3, +19]); the development advantage was not confirmed | ○ ("reported … without a decision rule"; no number, no interpretation) | ● | — | — |
| F4 Requested-years tolerance; zero silent narrowing | ● | ● | — | ● |
| F5 Which errors remain (vehicle coding 8/9/8; intersections 3 → 5) | ◐ | ● | ● | ● |
| F6 Over-caution caught | ● | ● | ● | ● |
| F7 A safeguard can silently change the question | ◐ | ● | — | ● |
| F8 Facts do not help; a check step does | ◐ (PCF-core only) | ◐ | — | — |
| F9 Not every safeguard earns its place (caveat field) | — | ◐ | — | — |
| F10 Finding-to-conclusion gap | — | ● | — | ◐ |
| F11 Rubric grader alone not trustworthy; adjudication is | ◐ | ● | ● | ● |
| F12 Part of the error is the standard (21/60 unsure) | — | ◐ | — | — |
| F13 Run-to-run noise as large as development effects | — | ◐ | — | — |
| F14 Embedding cannot verify alignment | — | — | — | — |

| Contribution | Stated as a contribution? |
|---|---|
| C1 PCF-final + runnable demo | RX ◐ ("a chart-generation workflow"); demo never mentioned |
| C2 Pitfall catalog (17) and gold for 3 graded sets + clear set | RX Appendix B, not claimed as a contribution; R4 — |
| C3 Evaluation layer (silent-error + guardrail metrics + adjudicated grader + audit) | RX ● ; R4 ◐ |
| C4 Change-admission discipline (same-day baselines, one change at a time, 4-gate rule, pre-registration) | — (only pre-registration appears) |
| C5 Miss localisation from saved artefacts | RX ◐ (result shown, not framed as a method) |

## 8. Planned appendix vs actual (SYNTHESIS §2.4C "Appendix material")

| Planned | In RX appendix? |
|---|---|
| Grader version table and the 11 decisions | ● (A) |
| Full pitfall catalog and check classes | ● (B) |
| Held-out questions | ● (C) |
| Audit design | ● (D) |
| Detailed timeline (§1.3) | — |
| Turning points (§1.5) | — |
| Dead ends (§1.6) | — |
| Validity framework E1–E8 (§2.4C) | — (no section maps the evaluation to construct / instrument / criterion / reliability / comparison / diagnosis / what failed) |

## 9. Decisions for Bo

Each item: add, or leave out on purpose. Depth options in brackets.

1. **Spine.** Make the two-line feedback visible?
   - (a) one figure (timeline with eval → harness arrows) in RX;
   - (b) one sentence per change naming the measurement that forced it;
   - (c) leave as is.
2. **RX §3 order.** Move the development paragraphs (guard, trade-off, gap, miss localisation) before the held-out section, or retitle §3?
3. **R4 and the disclosure rationale.** Add the gap counts (46/63 vs 8/124) to R4, about 1–2 sentences?
4. **Origin of PCF** (arrow 1, TP8): H3c traces plus "profile had no effect" → check step. [one sentence in R4 and RX]
5. **"Pre-registered regression rule tripped" on the generalisation set** (S5). [a few words in R4, RX and B]
6. **Preliminary stage:** E003/E004 problem signal, mimo → Luna, identical failures across A–D. [RX: one paragraph; R4: one clause or none]
7. **Teammate work:** rephrasing, reverse inference, embedding, clear set, demo (`REVIEW_COVERAGE` §1–2).
8. **Evaluation framing:** the pattern "no human labels until the audit", grader 13% flips → why an ensemble was tried, same-block design because of noise (TP13), 21/60 unsure (F12). [RX only]
9. **Change-admission discipline (C4)** as a stated method, with the caveat-field rejection as its example. [RX]
10. **Appendix:** add timeline, turning points and dead ends (planned), and optionally an E1–E8 validity map? [RX]
11. **Consistency:** one title and one author order for R4 and RX.
