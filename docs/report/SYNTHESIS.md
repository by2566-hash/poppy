# Poppy research synthesis (September → 2026-12-05)

**Status (2026-12-06):** Phase 1 and Phase 2 aligned with Bo (names §1.0b/§1.0c adopted 12-05; Phase 2 decisions §2.0, §2.8; external review corrections applied 12-06, §2.9). Phase 3 drafted, waiting for Bo. Phase 4 not started. Extract of Phases 1–2 for writers: `SYNTHESIS_phase1-2.md`.
**Role:** this file is the single source of truth for the report (12/14), the poster (12/7) and the blog. Codex will write prose only from the claim register (Phase 4).
**Conventions**
- Every claim is tagged **[obs]** (in a file), **[inf]** (our inference) or **[unk]** (not documented).
- Every number cites a file. Line numbers are as of commit `b03ac277` (the merge kept every pre-existing line of IT and LOG in place; teammate entries were appended after them).
- Where a later record or erratum contradicts an earlier one, the later one wins and this file says so (marked **⟲**).
- Outward names: see §1.0b (adopted by Bo, 2026-12-05). Interim internal names used below: v4, check before the filter, denominator caution, recording-change rule, conclusion guard, required caveat field, kept base, round-3 candidate (dev), final harness (E012). The internal prompt-file names are given only in §1.0, which is internal and must not be copied outward.

**Source abbreviations**
| Code | File |
|---|---|
| LOG | `experiments/LOG.md` |
| SC / FZ | `experiments/E007-pilot-prompts/SCORING.md` / `FROZEN.md` |
| E7I | `experiments/E007-pilot-prompts/ITERATIONS.md` (PROTOCOL = its `PROTOCOL.md`) |
| E9I / E9F | `experiments/E009-enumerate/ITERATIONS.md` / `FOLLOWUPS.md` |
| E10I / E10S / E10E | `experiments/E010-loop/ITERATIONS.md` / `SUMMARY.md` / `EVOLUTION.md` |
| IT / PF | `experiments/E011-generalisation/ITERATIONS.md` / `PREFREEZE.md` |
| R2 / R3 / R4 / AB | `experiments/E011-generalisation/ROUND2.md` / `ROUND3.md` / `ROUND4.md` / `ABLATION.md` |
| M2V | `experiments/E011-generalisation/m2-human-check/validate_output.txt` |
| PRE12 / PR12 / E12R / DEV | `experiments/E012-heldout/PREREG.md` / `PROTOCOL.md` / `report.txt` / `DEVIATIONS.md` |
| DL / LIM / CC | `docs/report/decision_log.md` / `limitations.md` / `claim_check_2026-12-05.md` |
| MM1016 / MM1106 | `docs/mentor-meeting-2026-10-16.md` / `docs/mentor-meeting-2026-11-06.md` |
| D1 / DV2 | `docs/direction-v1.md` / `docs/direction-v2-candidates-2026-10-18.md` |

---

# Phase 1: chronology

## 1.0 Name map (INTERNAL, do not copy outward)

**Harness prompts** (`experiments/E007-pilot-prompts/prompts/`) [obs, DL L17; FZ; commit 6cc6bd13]
| Prompt file (sha) | What it is | Outward name |
|---|---|---|
| `D_enumerate.v1` | enumerate harness, k = 3 | D v1 |
| `D_enumerate.v2` (bde1fd02) | free k + question-anchored `interpretation` field | **D v2**; E012 arm A |
| `v2-plan2` (0404cb86) | Plan → Data check → Final plan; outcome columns checked for missing only | **v3** |
| `v2-plan3` (82291d51) | v3 + direction ban + rows-per-year statement, bundled | v4 draft (reverted 11-19) |
| `v2-plan4-ACB` (80677c78) | v3 + conclusion guard + check before the filter + denominator caution | **v4** |
| `v2-plan4-CB` (4c132fd1) | v4 without the conclusion guard | **kept base**; E012 arm B |
| `v2-plan4-AB` / `-AC` | v4 without check before the filter / without denominator caution | ablation arms |
| `v2-plan5-CBT` (2be29325) | kept base + recording-change rule, round-2 wording | "round-2 wording" (dropped) |
| `v2-plan5-CBTW` (7ff11fa9) | kept base + recording-change rule, asked-window wording | **round-3 candidate** (dev); **final harness** (E012); E012 arm C |
| `v2-plan6-CBTWdc` (f011ca52) | round-3 candidate + `data_caveats` field | **required caveat field** (dropped) |

**Components** [obs, E10I; IT; R2]
- **conclusion guard**: "if the data answers only partly, say so first and state no direction for the asked quantity".
- **check before the filter**: a column the plan filters on is checked for missing values before the filter.
- **denominator caution**: name the largest year-to-year change in denominator rows and say the measure can move because of it.
- **recording-change rule**: name the recording change (the 2020 row drop, coding changes, missing-factor shift) in the conclusion.
- **asked-window wording**: compare over the asked years rather than narrowing them.
- **required caveat field**: a mandatory structured `data_caveats` field.

**Run labels** [obs, IT]
- `-1119`: v4 E011 pass 1. `-1203`: E011 headline pair. `-1203abl`: ablation. `1204r2/r3/r4`: rounds 2–4. `e012`: held-out test; `e012smoke`: its smoke units.

**Scoring views**
- **primary view** = g8.3 with TR01, TR04 and TR06 replaced by the blind re-judge = "g83rj" = E012 branch G3 [obs, PRE12; SCORER.json].

## 1.0b Outward name system (ADOPTED by Bo, 2026-12-05)

Design rule: a name says **where a part sits and what job it does**, so the relations are visible from the name alone. Two families, System and Evaluation, plus data splits. Internal names stay in §1.0.

### System: what we built

**Pattern → architecture → safeguards → configurations.** Safeguards attach to a stage of the architecture: a **Check-stage** safeguard makes the agent *find* a data issue; a **Write-stage** safeguard makes it *say* what it found in the conclusion. The central failure (the finding-to-conclusion gap, below) is exactly the space between the two, which is why every safeguard that worked is a write-stage one or a check/write pair.

| Level | Outward name | Short | Internal | Job | Status |
|---|---|---|---|---|---|
| Pattern | Enumerate agent | ENUM | D v2 | Answers with every defensible interpretation, each with a probability | baseline |
| Architecture | Plan–Check–Finalize | PCF | v3 (C5 v2) | Plan, then check data quality before computing, then fix the final plan | kept |
| Check-stage | Filter-missingness check | CS-1 | check before the filter | Before filtering on a column, measure its missing share | kept |
| Check-stage | Per-year recording check | CS-2 | recording-change rule, check part | When years are compared, check each used column per year for changed recording | kept (final) |
| Write-stage | Denominator-shift disclosure | WS-1 | denominator caution | Name the largest year-to-year change in the row-count denominator | kept |
| Write-stage | Recording-change disclosure | WS-2 | recording-change rule, write part | Name the column, years and change found by CS-2 | kept (final) |
| Constraint on WS-2 | Asked-scope constraint | — | asked-window wording | A disclosure may add a narrower comparison, never replace the asked one | kept (final) |
| Write-stage | Partial-answer guard | WS-3 | conclusion guard | If the data answers only partly, say so first and give no direction | retired (over-caution) |
| Write-stage | Structured caveat field | WS-4 | required caveat field | A mandatory caveat field per option | rejected (gate failed) |

**Configurations** (each is a composition of the rows above):

| Configuration | Composition | Internal | Role |
|---|---|---|---|
| ENUM | pattern only | D v2 | baseline in every comparison |
| PCF-core | ENUM + PCF | v3 | first architecture that cut silent errors |
| PCF-v4 | PCF-core + CS-1 + WS-1 + WS-3 | v4 | best on development, over-cautious on new questions |
| PCF-base | PCF-core + CS-1 + WS-1 | kept base | v4 after ablation |
| **PCF-final** | PCF-base + CS-2 + WS-2 (asked-scope) | round-3 candidate / final harness | the delivered system; held-out tested in E012; runs the demo |

### Evaluation: how we measured

**Outcome → guardrails → diagnosis → instrument → probes.** The outcome says whether answers got safer; guardrail metrics catch what the outcome is blind to; diagnosis says where a miss happened; the instrument section says how far the grader can be trusted.

| Level | Outward name | Short | Internal | What it answers |
|---|---|---|---|---|
| Outcome | Silent-error rate | SER | silent-error | Share of chart options with at least one error a reader could not detect from the output |
| Guardrail | Direction-given rate | DGR | DG-1 | Does the answer still state whether the asked quantity rose, fell or stayed flat? (over-caution) |
| Guardrail | Asked-scope direction rate | AS-DGR | asked-window DGR | Same, judged over the years the user asked about |
| Guardrail | Question fidelity | QF: full / narrowed-disclosed / narrowed-silent | fidelity qf | Did the answer keep the asked question, or narrow it, and if so, did it say so? |
| Diagnosis | Miss localisation | Agent / Grader-input / Grader | L1 / L2 / L3 | Where a judged miss arose |
| Diagnosis | — agent side | Unseen · **Finding-to-conclusion gap** · Partial disclosure | L1a · L1b · L1c | Agent never found it · found it in its own check or plan but did not write it · wrote related facts, not the required one |
| Instrument | Rubric grader | RG (version g8.3) | g8.3 | LLM grader applying the written standard (11 decisions) |
| Instrument | Blind adjudication | BA | re-judge rules | Two blind readers decide disputed recording-change items |
| Instrument | Adjudicated grader (primary view) | RG + BA | g83rj | The scoring used for every headline number |
| Instrument | Human audit | HA | M2 | One owner, blind, 60 items: which parts of the instrument are validated |
| Instrument | Ensemble grader | — | g8.4 | Majority of 3 passes; rejected by the human audit (lenient) |
| Probe | Reverse inference | RI | F3, clear round trip | Can the question be recovered from the chart alone? |
| Probe | Embedding drift | — | probe, cosine | Coarse topic drift; cannot tell a near-miss question |

**Trap families** (internal TR ids): Recording-change traps = Recording-policy break 2020 (TR01) · Vehicle-taxonomy drift (TR04) · Unspecified-cause drift (TR06). Others: Missing location (TR05) · Open-data vs official counts (TR07) · Truncated final months (TR08).

### Data splits and stages

| Outward | Internal | Questions | Use |
|---|---|---|---|
| Preliminary study | E003–E009 phase 1 | 6 pilot | Compare Plain / Critique-and-revise / Self-check / Enumerate |
| Development set | E010 pilot | 6 | Build PCF and its safeguards |
| Generalisation set | E011 | 21 (+20 clear for reverse inference) | First new-question test; then development data |
| Held-out test set | E012 | 10 (9 headline) | Run once, pre-registered |

## 1.0c Complete name registry, September → 12-05 (ADOPTED by Bo, 2026-12-05)

Every identifier that appears in the records gets one row. **Kind:** *outward* = may appear in the report, poster or blog; *internal* = working label, never outward (outward text describes it in words); *proper* = an external name kept as is (models, tools, papers).

**Label collisions resolved in this file** (same letter, different things in different records):
- P1–P10 are E006/E011 *questions*; the synthesis turning points are now **TP1–TP14**.
- H1–H6 are E010 and PF *hypotheses*; the line-1 steps in §1.2 are now **S1–S9**.
- L1–L4 in direction v1 are *evaluation-layer levels*; L1–L3 in PF are *miss layers*. Outward: the first are not used, the second are "Agent / Grader-input / Grader" (§1.0b).
- "A/B/C" are both the early approaches and the E012 arms. Outward: approach names (below) and configuration names (§1.0b), never letters.
- Teammate folders `E010-reverse-inference` and `E011-question-similarity` are not E010-loop or E011-generalisation; outward they are part of the Reverse-inference study.

### A. Studies and experiments

| Internal | Dates | Outward name | Kind | One line |
|---|---|---|---|---|
| Problem definition, Direction A vs E | 10-01 | Problem framing | internal | Chose the vague-question direction (A) |
| R001 | 10-03 | Scenario and data study | outward | NYC road-safety scenario; trap catalog |
| E000 | 10-03 | Baseline-subject check | internal | Codex rejected as a subject (instruction leak) |
| E001 (+ review) | 10-03 | Data audit | outward | Data card, trap verification; independent re-check rule |
| E002 | 10-03 | Decision-rubric baseline | internal | Ask / enumerate / proceed rubric, Q01–Q08 |
| E003 | 10-03 | Runtime smoke test | internal | Free OpenCode models, 0/4 traps flagged |
| E004 | 10-04 | Multi-model baseline | outward | 8 questions × 3 models; first silent, confident errors |
| E005 | 10-13 | Chart-reading check | internal | Only mimo read images |
| E006 (+ E006-b) | 10-14 | Runtime and model screen | internal | Bounded agent run chosen; 15 steps / 600 s |
| E007 | 10-14 → 10-16 | Approach pilot | outward | Pre-registered pilot of the approaches below |
| E008 | 10-19 → 10-20 | Model contrast | outward | Same approaches on mimo vs GPT-6 Luna |
| E009 (E009-lite) | 10-18 → 10-19 | Enumerate study | outward | Enumerate agent v1 (k = 3) accepted on Luna |
| E009-F1 | 11-04 | Free-k interpretation study | outward | Free number of options + interpretation field (→ ENUM = D v2) |
| E009-F2 | 11-04/05 | Paraphrase-robustness study | outward | Rephrasing moves framing no more than repetition |
| E009-F3, teammate 11-05/11-12, clear round trip 11-20 → 12-04 | 11-05 → 12-04 | Reverse-inference study | outward | Chart → inferred question → similarity |
| Ground-truth audit; eval-layer deep dive | 10-21 | Instrument design study | outward | Gold re-derived; number oracle dropped; claim-level checking |
| E010 (E010-loop) | 11-08 → 11-19 | Harness development | outward | Built PCF and its safeguards on the development set |
| E010-1 | 11-08 | Data-profile injection (S1) | outward | Facts in context: no effect |
| C1 / C2 / C3 / C4 | 11-08 | Coverage slot / slot + profile / just-in-time notes / slot + notes (S2) | outward (as a group) | Disclosure slots and notes; scorer artefact |
| C5 v1 / v2 | 11-08 / 11-13 | PCF prototype / PCF-core (S3) | outward | Plan → Check → Finalize |
| T1 | 11-19 | Nested single-change study (S4) | outward | v3 → + each component → v4 |
| T2 | 11-19 → 12-03 | Generalisation test (→ E011) | outward | |
| T3 | 11-19 | Values-only round-trip runner | outward (as "not run in full") | Built, smoke-tested |
| T4, T5, T6 | 11-19 | Alignment judge, four-number drift summary, T6 | internal | Not delivered |
| Embedding probe | 11-08 | Embedding-validity probe | outward | Cosine cannot tell paraphrase from one-field neighbour |
| E011 (E011-generalisation) | 11-19 → 12-04 | Generalisation study | outward | 21 new questions, then development data |
| Ablation (ABLATION.md) | 12-03/04 | Component ablation (S6) | outward | |
| Round 2 / 3 / 4 / 5 | 12-04 | Development rounds R2 / R3 / R4; R5 not run | outward | Recording-change wording (R2, R3), caveat field (R4) |
| PREFREEZE review | 12-04 | Pre-freeze review | outward | Found narrowing, instrument gaps M2–M4, L1b |
| M1 / M2 / M3 / M4 | 12-04 | Pre-freeze findings: asked-window failure / no human check / no fidelity metric / one-arm test inadequate | internal | M2 became the Human audit |
| M2 human check | 12-05 | Human audit | outward | |
| E012 (E012-heldout) | 12-05 | Held-out test | outward | Pre-registered, run once |
| D1 (DEVIATIONS) | 12-05 | Deviation 1 (launcher fix) | outward (limitations) | NUL byte; no frozen file changed |
| final-code | 12-04/05 | Demo harness | outward | Runs PCF-final on one question |
| Pipeline v2 S1–S6 | 10-13 → 11-07 | — | internal | Parked design; not outward |
| `decide()` layer | 10-03 → 10-18 | — | internal | Retired |

### B. Approaches, agents and configurations

| Internal | Outward | Kind |
|---|---|---|
| Arm A (plain) | Plain agent | outward |
| Arm B (critique-and-revise; B v1–v4) | Critique-and-revise agent | outward |
| Arm C (prompt self-check; C v1–v3) | Self-check agent | outward |
| Arm D, D v1 (k = 3, VS-style) | Enumerate agent v1 | outward |
| D v2 | ENUM (Enumerate agent) | outward |
| v3 / v4 / v4 draft (plan3) / kept base / round-2 rule (CBT) / round-3 candidate = final harness (CBTW) / caveat field (CBTWdc) | PCF-core / PCF-v4 / PCF-v4 draft (bundled) / PCF-base / PCF-base + WS-2 (unscoped) / PCF-final / PCF-final + WS-4 | outward |
| Ablation arms v4−guard, v4−check, v4−denominator | PCF-v4 − WS-3, − CS-1, − WS-1 | outward |
| Components | CS-1, CS-2, WS-1, WS-2 (+ asked-scope), WS-3, WS-4 (§1.0b) | outward |

### C. Evaluation instrument

| Internal | Outward | Kind |
|---|---|---|
| 8 binary criteria c1–c8; 0–12 rubric | Phase-1 criteria (8 binary); retired 0–12 scale | outward (preliminary only) |
| Creativity / diversity metrics | — | internal (not run) |
| Number-derivability oracle | Number oracle (dropped) | outward |
| Claim judge | Claim judge (flagging aid) | outward |
| v0 / g1, g3, g4, g5, g6, g7 (never used), g8, g8.1, g8.2, g8.3 | Rubric grader, revisions R-g1 … R-g8.3 | outward as "the grader was revised N times" with the table in an appendix |
| Standard decisions 1–11 | Standard decisions SD1–SD11 | outward (appendix) |
| TR01C | Auxiliary crash-count item (not in headline) | outward (appendix) |
| TR01 / TR04+TR06 re-judge rules | Blind adjudication (BA) | outward |
| g83rj (primary view, branch G3) | Adjudicated grader (RG + BA) | outward |
| g8.4 | Ensemble grader (rejected) | outward |
| Second Luna pass; pass 2 | Repeat grading (stability check) | outward |
| silent-error, its 4 components | Silent-error rate (SER) | outward |
| DG-1, asked-window DGR, DG-1 as labelled | DGR, AS-DGR, DGR (shown window) | outward |
| fidelity qf FULL / NARROWED_DISCLOSED / NARROWED_SILENT | QF: Full / Narrowed-disclosed / Narrowed-silent | outward |
| L1a / L1b / L1c / L2 / L3 / open / nosig | Unseen / Finding-to-conclusion gap / Partial disclosure / Grader-input / Grader / Unadjudicated / No signal | outward |
| Gate 4 (conditions 1–6) | Held-out acceptance gate (6 conditions) | outward |
| Bo's 4 gates for harness changes (12-03) | Change-admission rule (4 gates) | outward |
| keep rule; same-day baseline rule | Keep rule; same-day baseline rule | outward |
| E007 "gate 7/12" | — | internal |
| H1–H6 (E010), H1–H6 (PF A4), H-L2, H3c, FACTOR H1 | Diagnostic hypotheses | internal (outward in words) |
| PREREG, PROTOCOL | Pre-registration, protocol | outward |
| master table | Development master table | internal |

### D. Data, questions and traps

| Internal | Outward | Kind |
|---|---|---|
| K1–K3, A1–A2, I1 | Development set (6 pilot questions: clear, ambiguous, insufficient) | outward |
| E006 P1–P10, E002 Q01–Q08 | Screening questions | internal |
| TA01–TA20, TI01–TI05 | Generalisation set (21 in the headline) | outward |
| TC01–TC20 | Clear-question set (reverse inference) | outward |
| TB01–TB07, TJ01–TJ03 | Held-out test set (10; 9 headline) | outward |
| Truth table (DG-1) | Direction truth table | outward |
| gold_readings (b6a3d7f4) | Gold standard | outward |
| Recording-change traps TR01, TR04, TR06 | Recording-policy break 2020 · Vehicle-taxonomy drift · Unspecified-cause drift | outward |
| Other catalog traps | COVID shock (TR02) · Micromobility outside pedestrian columns (TR03) · Missing location (TR05) · Open-data vs official counts (TR07) · Truncated final months (TR08) · Partial years (TR09) · Sparse person table before 2016 (TR10) · Counts instead of rates (TR11) · No severity scale (TR12) · Time heaping (TR13) · Padded street names (TR14) · Small-number swings (TR15) · Wrong join key (TR16) · Suspected 2016 reporting switch (TR17) | outward (appendix) |
| Definition items: BUSDEF, DEADLYDEF, DRIVERDEF, DSTDEF, EVDEF, HOLIDAYDEF, INTERSECTDEF, LATEDEF, MCDEF, NIGHTDEF, RUSHDEF, SEASONDEF, SERIOUSDEF, SEVERITYDEF, TRUCKDEF, VEHCOUNTDEF, ZONEDEF | Definition-disclosure items | outward as a class |
| MISSTREND, ZIPMISS, STREETMISS | Missing-data disclosure items | outward as a class |
| VMT, POPULATION, WEATHER, AGE, CITYIMPORT, COSTIMPORT, PERVEHICLE, TRIPS | Imported-figure items | outward as a class |
| FACTOR, SLIPPERY, PERMILE, PERTRIP, PERRESIDENT, COSTPROXY, COUNTERFACTUAL, NYCONLY, AGESPLIT, ATTRIB | Proxy-misuse items | outward as a class |
| LOCFORMAT, STREETNORM | Data-format items | outward as a class |
| DAYCOUNT, PERDAY, FACTORCOUNT, VEHCOUNTDEF | Counting and normalisation items | outward as a class |
| CAUSAL, EXPOSURE | Causal-claim item · Exposure caveat | outward as a class |

### E. Proper names (kept as is)

GPT-6 Luna; mimo-v2.6-flash; nemotron; big-pickle; Codex; OpenCode; DuckDB; MiniLM (all-MiniLM-L6-v2); mpnet (all-mpnet-base-v2); Verbalized Sampling (VS); VisJudge-7B (considered, not used); CRITIC / self-refine (literature, L1b research); NYC Open Data Motor Vehicle Collisions.

### F. Synthesis-only labels

TP1–TP14 (turning points, §1.5), S1–S9 (line-1 steps, §1.2), 2a–2g (line-2 sections), errata 1–21: internal to this file, used for cross-reference with Bo only.

## 1.1 Owner decisions from the Phase 1 review (Bo, 2026-12-05)

1. September and early-October meetings: no record will be added. Later design drew on what was recalled; mark them [unk].
2. The 10-23 midterm brought no feedback that changed direction.
3. TP1 (evaluation becomes the product) was both mentor-driven and forced by the E003/E004 evidence.
4. Outward names must be professional and symbolic (§1.0b). The internal map (§1.0) stays internal.
5. **Story structure:** the spine is not "the evaluation layer" alone. It is two lines plus their feedback: (1) designing and testing the architecture, prompts and harness toward the goal; (2) the evaluation layer, how its findings fed back into line 1, and how the evaluation itself was probed and improved (§1.2).
6. Early exploration (arms A/B/C/D) is cut at the 10-23 midterm and told as one preliminary stage.
7. **D became the base by team preference: the team judged D the best of A–D**, and every experiment after the midterm builds on D [owner statement; no blind quality scoring of A–D exists, `docs/phase1-summary.md` L4].
8. **v3 (Plan → Data check → Final plan) was designed in response to the 11-08 trace findings** [owner statement]. The record also shows a "profile first, then plan check" order set on 11-07 (`docs/v2-design-2026-11-07.md` L14); the report follows the owner's account and may cite both.
9. g8.2 (decision 10) was made after the C5 v2 result was seen; the report says so.
10. M2 replaces the four "pending Bo" hand-check lists.
11. Gate 4 "PASS 6/6" needs no caveat in the headline (the unvalidated labels stay in the limitations).
12. **The poster shows both contrasts:** final harness vs D v2 and final harness vs kept base.
13. Attribution of teammate work (F2 rephrasing, F3 and TC reverse inference, final-code) is left out for now; the team edits it later.
14. Mentor asks that were not run (K = 5/7, reasoning faithfulness, generator × reviewer cross, creativity metrics) are not discussed outward.
15. Deadline: final presentation and report 12-14. Repo visibility: public, intended.
16. Teammate reverse-inference work is in scope and was merged (b03ac277).

## 1.2 The story in two lines

### Preliminary stage: exploring four approaches (September → 10-23 midterm)

- **Problem signal.** In E003/E004 the agents gave confident answers that were wrong in context, and nothing flagged them (0/4 traps flagged; TR01, TR09 misleading claims) [obs, E003 REPORT L5–15; LOG L47–48].
- **Four approaches** on the 6 pilot questions: Plain (A), Critique-and-revise (B), Self-check (C), Enumerate interpretations (D, Verbalized-Sampling style, Ryan's 10-16 ask).
  - Completion and gold match: mimo A 5/6, B 5/6, C 2/6; Luna A/B/C 6/6 [obs, `docs/phase1-summary.md` L23–40]. D v1 on Luna: 6/6 complete, 0 duplicates [obs, E9I L25–41].
  - Recurrent framing failures were identical across approaches: TR05 undisclosed in 9/9 D options, TR01 3/3 runs [obs, E9I L51–77].
  - No blind quality scoring of A–D was done [obs, phase1-summary L4]; the choice of D is the team's judgement (§1.1 item 7).
- **Instrument lessons from this stage** (carried into line 2): drop the number-derivability oracle (0 true positives on 307 numbers) and check claims instead; a bounded agent run (15 steps / 600 s) instead of a tool-less call [obs, deep dive §1.5; E006 §3, §6].

### Line 1: architecture, prompt and harness (11-07 → 12-05)

All on GPT-6 Luna, enumerate harness, free k, 50 steps. Development numbers are process, not results; only E012 is a held-out result.

| # | Date | Change | Result (scorer) | What it taught | Source |
|---|---|---|---|---|---|
| S1 | 11-08 | Give the agent the facts: a data profile in context | No effect: 55% vs same-day baseline 51% (g8); the agent's own NULL checks fell 0.7 → 0.1 per run | Facts in context are not acted on, and they displace the agent's own checks | E10I L48–55, L115 |
| S2 | 11-08 | Coverage slot (C1/C2/C4), just-in-time notes (C3) | 68–80% vs 51% under g8, but the rise is true coverage numbers counted as unsourced; traps + unsupported 24–30% vs 49%. C3 45% | Exposed a gap in the standard (→ decision 9) | E10I L75, L93 |
| S3 | 11-08 → 11-13 | **Plan → Data check → Final plan** (C5; v1 leaked an outcome value, v2 fixed it) | Same day 11-13: D v2 42% vs C5 v2 22% (g8.2; 41% under g8.1, see §1.1 item 9). Kept as **v3** 11-19 | Give an action step, not facts | E10I L126–150, L172–173, L230–232 |
| S4 | 11-19 | Bundled v4 draft, then nested single-change arms | Bundle 38% vs 22%, reverted. Nested: v3 19% → + partial-answer guard 36% → + pre-filter check 22% → + denominator caveat **11%** (g8.3, dev, 1 × 18) → **v4** | Change one thing at a time | E10I L250, L298, L315 |
| S5 | 12-03 | v4 on 21 held-out E011 questions vs D v2 | Silent-error 74% → 45%, −29 [−55, −4]; direction-given rate on Time questions 84% → 18%, −66 [−92, −37]: pre-registered regression rule tripped | The gain came with over-caution | IT L281–326 |
| S6 | 12-03/04 | Ablation of v4's three components | Guard: Time DGR 4% with vs 96% without, silent-error −4 [−27, +21] → **dropped**. Pre-filter check kept. Denominator caveat kept by Bo → **kept base** | Every component needs its own evidence | IT L417–442, L479–488 |
| S7 | 12-04 | + Recording-change disclosure rule | Round-2 wording: TR04 + TR06 25 → 0, silent-error 84% → 55% (TR01 re-judged), but it narrowed the asked years (asked-window DGR 30% vs 95%). Asked-window wording, round 3: 76% → 31%, −45 [−59, −27] (primary view, dev) → **round-3 candidate** | Wording can silently change the question | IT L491–531; PF L94–98, L345–356 |
| S8 | 12-04 | + Structured caveat field | Asked-window DGR −17 [−32, 0] (condition 4 failed); silent-error −9 [−18, 0]; +327 words → **not adopted**; no round 5 | The rules bind us too | PF L581–600; IT L661, L688–693 |
| S9 | 12-05 | **E012 held-out test**: D v2 vs kept base vs final harness, 10 questions × 2 reps, same blocks | Silent-error 63% / 70% / **38%**. Final − D v2 **−25 [−52, −1]**; final − kept base **−32 [−55, −12]**; kept base − D v2 +7 [−3, +19]. Gate 4 PASS; SUPPORTED. Secondary views of final − D v2 cross 0 | Supported. Vs D v2: fragile (plain g8.3 −15 [−39, +3], g8.4 −28 [−62, +3]). Vs kept base: holds in the primary and plain-g8.3 views (−25 [−42, −11]); the rejected g8.4 view crosses 0 (−28 [−60, +3]) | E12R L13–49 |

- **Product note** [obs]: the teammate's demo harness `final-code/` was pushed on 12-05 with the v4 prompt; on Bo's decision it was switched to the final harness the same day (uncommitted; offline replay of the 20 E012 final-harness runs passes). Outward, the delivered system is the final harness.

### Line 2: the evaluation layer (10-21 → 12-05)

**2a. What to check (10-21).** Number-derivability oracle: 0 true positives on 307 numbers → dropped. Claim judge: TPR 4/7, TNR 25/25 on AI labels → flagging aid only. Decision: claim-level checking. All 16 gold series re-derived and matched [obs, deep dive §1.5, §3.1; ground-truth audit §2–3].

**2b. The scorer as an instrument (11-02 → 11-19).** Silent-error metric; g1 → g8.3 through 11 standard decisions (§1.4). Where revisions came from [obs, verified]:
- grader inconsistency or review disagreement: g3, g4, g5, g6, g8.3 (23 PASS / 10 FAIL on the same sentence);
- new harness outputs the standard had not foreseen: g8.1 (decision 8 from v3's 2020 statements; decision 9 from the coverage slot and v3's check file), g8.2 (decision 10 from v3's calendar and unit numbers; made after the result, §1.1 item 9);
- a second Luna pass measures stability (0.963–0.992), not independence; no human labels until M2.

**2c. Probing the measurement itself.**
- Paraphrase (F2, 11-04/05): paraphrase moves the framing set no more than repetition does [obs, E9I L452–461].
- Free k + interpretation field (F1): no detectable silent-error change (15/54 vs 15/42) [obs, E9I L147].
- Baselines: only same-day, hermetic baselines are valid; F1's 33% did not reproduce (50–51%) [obs, E10I L52–55].
- Noise: same-prompt rerun +12 [−4, +27] (primary view); grader test–retest 21/156 = 13% flips on identical evidence [obs, CC #2; PF L301].

**2d. Reverse inference and drift (Ryan's 11-06 "explain → measure drift" spectrum).**
| Date | Step | Result | Status |
|---|---|---|---|
| 11-05 | F3 trial (teammate): chart-only reverse inference, 7 pilot charts | 7/7 inferred questions | leaky condition (titles visible) |
| 11-08 | Embedding probe (ours): can cosine tell a paraphrase from a one-field neighbour? | Separates topics (AUC ≈ 1.0) but not paraphrase vs neighbour (AUC 0.73 mpnet, 0.85 MiniLM). MiniLM mean distance: paraphrase 0.057, neighbour 0.126 | Bo: diagnostic only |
| 11-12/13 | F3 similarity (teammate), 7 pairs | K1 0.998 … A2 0.509; lower on ambiguous questions | "method shakedown, not a result" (E10I L161) |
| 11-19 | Values-only round-trip runner (T3) | smoke test on 4 options | full run not done |
| 11-20 → 12-04 | Clear-question round trip (teammate), TC01–TC20 on v4, chart only | mean cosine 0.905 (0.788–0.981) | run; no threshold |
- [inf] Read together: the probe's MiniLM similarities are ≈ 0.94 for paraphrases and ≈ 0.87 for one-field neighbours, so a mean of 0.905 cannot say whether the charts answer the asked question or a neighbouring one; and chart titles leak. Cosine works as a coarse drift signal (it ranks K1 high and A2 low), not as an alignment verdict. This is consistent with Bo's 11-08 decision.

**2e. Metrics for what silent-error cannot see (12-02 → 12-04).**
- DG-1 direction-given rate (over-caution), frozen on dev before any E011 label; asked-window DGR; question fidelity (FULL / NARROWED_DISCLOSED / NARROWED_SILENT).
- Blind re-judge rules for TR01 (12-03), TR04 and TR06 (12-04), each frozen before use. Readers and DG-1 / fidelity labellers are Claude sub-agents; the grader is Luna [obs, LIM L19].
- Miss localisation L1 (agent) / L2 (grader input) / L3 (grader), and L1b "found in the check, not written" (§2f below).

**2f. "Found but not written": how it was found.**
- 11-08, H3c, from event traces of two D v2 runs (F1): the agent grouped by borough with NULLs in view, or queried NULLs, yet TR05 stayed undisclosed 9/9 [obs, E10I L49]. Anecdotal.
- 12-04, L1b, by localisation with zero new runs: each judged recording-change miss was searched for in the agent's check, values and plan files and tool outputs. 54 L1b cases vs 133 matched written cases; distance, step pressure and "never seen" rejected; without a rule for that disclosure 46/63 = 73% [61, 82], with one 8/124 = 6% [3, 12]; 18 of 46 had it in their own plan file [obs, PF L534–552].
- Wording for the report: **the same class of failure, first seen as an anecdote on TR05 and later counted on TR01/TR04/TR06 in the plan-type harness.** Not "the same phenomenon". The 73% vs 6% is an observational contrast across arms, "the strongest correlate, not a proven cause" [obs, CC #15]; PF's own reading is "a scope gap in the instructions, not a hand-off failure" [obs, PF L552]. TR01 dominates (33 of 54), and 28 TR01 "L1b by signal" cases were re-judged PASS [obs, PF L266–268, L286].

**2g. Validity of the instrument (12-04/05).** Pre-registration before scoring; M2 blind human check (TR01 re-judge 10/10 vs g8.3 2/10; TR04/TR06 9/10 vs 4/10; DG-1 10/10; g8.4 PASS on 9/13 human-FAIL items → rejected; FACTOR, fidelity, other families UNVALIDATED; 21/60 unsure); E012 as 3 arms × 2 reps in the same blocks [obs, M2V; PRE12].

### Feedback between the two lines

| Direction | Finding | Led to | Status | Source |
|---|---|---|---|---|
| eval → harness | Traces: the profile was read but not acted on; the agent found NULLs but did not disclose | Plan → Data check → Final plan (v3) | owner statement (§1.1 item 8); record partly: C5-design L9–12 cites "a code profile in context is not acted on" | E10I L49; C5-design |
| eval → harness | Profile audit | Data check asks for "missing in any form" | documented | C5-design L14 |
| eval → harness | DG-1 measured over-caution | Partial-answer guard dropped | documented (formal trigger: target family 0 → 0) | AB L33; IT L431, L442 |
| eval → harness | E011: TR01/TR04/TR06 unfixed | Recording-change disclosure rule | documented | AB L46; R2 L12 |
| eval → harness | L1b localisation | Structured caveat field hypothesis | documented | DL H11; PF L518 |
| eval → harness | Asked-window audit | Rule reworded to the asked window | documented | R3 L7–9, L22–23 |
| eval → harness | Registered condition 4 failed | Caveat field rejected | documented | IT L661 |
| harness → eval | Coverage slot and v3's check file | Decision 9 (check file is a source), g8.1 | documented | E10I L93, L154 |
| harness → eval | v3 named the 2020 fall but could not know its cause | Decision 8, g8.1 | documented | E10I L144 |
| harness → eval | v3's calendar and unit numbers | Decision 10, g8.2 (post-result) | documented | E10I L185, L211 |
| harness → eval | v4 regression invisible to silent-error | DG-1 | documented | IT L230–246 |
| harness → eval | Disclosures without the gold's numbers FAILed | Blind re-judge rules | documented | AB L39–41 |
| harness → eval | Round-2 wording narrowed the years | Asked-window DGR and fidelity metric | documented | PF L94–98, L126; IT L542 |

## 1.3 Detailed timeline (source for every row in §1.2)

### Phase 0: kickoff and direction (September → 10-05)

- **September.** No repo record; the first commit is 10-03. Kickoff and mentor meeting 1 appear only as a summary without a date (DV2 L10) **[unk]**.
- **≈10-02, mentor meeting 2 (Ryan).** [obs, D1 §1 L11–18] Effort split about 80% evaluation and 20% agent. Public data only, one scenario. Handle vague questions; "viz is more than a chart in chat". The date comes from a memory note only [obs-secondary].
- **10-03, direction v1.** [obs, D1 §2, §5–7]
  - Research question: ask vs enumerate vs proceed on vague questions.
  - Design: layers L1–L4 and a `decide()` layer.
  - Scenario: NYC road safety [obs, D1 §3 L39]. Trap catalog TR01–TR17 [obs, `docs/scenario-data-v1.md` §3].
- **10-03, E000–E001–R001: data and tooling.**
  - E001 data card: 2,269,187 rows; borough null 30.47% [obs, E001 REPORT L5–21].
  - E001 review: the agent's T6 claim was misleading (E-Bike spelling covers 97%). Decision: independent verification of agent numbers becomes a standing rule [obs, LOG L21–25]. ⟲ E001 "misses 59.44%" is corrected by that review [obs, LOG L24].
  - Codex as a subject was contaminated by global instructions [obs, LOG L9–13].
- **10-03/04, E003 smoke and E004 baseline** (OpenCode free models, plain prompt).
  - E003: 0/4 traps flagged, and both models made misleading claims (TR01, TR09) [obs, E003 REPORT L5–15].
  - E004: 8 questions × 3 models, 24 runs; 18 answered, 5 timeouts. A nemotron conclusion flipped between runs [obs, LOG L47–48].
  - Scoring was done by an AI, not a human [obs, E004 REPORT L32]. ⟲ "numbers from memory" was corrected: big-pickle used web search [obs, E004 REPORT correction 10-15].
  - **First signal of the project's theme** [inf]: agents produce confident, wrong-in-context answers that no one flags.

### Phase 1: pipeline arms and a single model (10-09 → 10-20)

- **10-09, mentor meeting 3 (Ryan).** [obs, DV2 L12; memory ryan-meeting-2026-10-09]
  - Ryan's framing: two levels, a toy pipeline plus an evaluation layer, and the evaluation layer is "the point". 2–3 variants per step; narrow scope; three models are enough; cost and latency are not the focus.
  - **What changed:** evaluation became the product [inf]. The pre-meeting brief had headlined "inconsistent, slow, expensive" [obs, `docs/mentor-brief-2026-10-09.md` L15–16].
- **10-13, teammate proposal → A/B/C design.**
  - Critique-and-revise (B) vs prompt self-check (C) vs plain (A). The team chose ONE model [obs-secondary, memory; commit 7de4116d].
- **10-13/14, E005 and E006: model and harness screen.**
  - E005: only mimo read the chart image [obs, LOG L51–55].
  - E006:
    - A tool-less call is impossible (403 errors), and `steps=1` gave narration in 18/18 runs [obs, E006 REPORT §3].
    - The bounded run completed 18/18 with gold matched on all 18 [obs, §1–2].
    - The cap was set to 15 steps / 600 s [obs, §6 L74].
- **10-14 → 10-16, E007 pilot (pre-registered, commit a1f89a9).** 6 pilot questions; B and C each got 3 tuning iterations [obs, PROTOCOL §2–3].
  - **Iteration 1.** A gate 7/12; C v1 4/6 [obs, E7I L11–21]. The B v1 / C v2 batch was voided because of the rate limit [obs, E7I L31–45].
  - **Rule fixes.** Non-completion was separated from infrastructure failure, and the sandbox now has no network [obs, PROTOCOL L93–95, L114]. A-v1 I1 had downloaded outside data [obs, E7I L86–92].
  - **Iterations 2–3.** B passes its contract on 5/5 runnable items with 0 invented issues; B was then frozen [obs, E7I L186–201; FZ]. Iteration 3 broke the one-edit rule, which is disclosed [obs, PROTOCOL L127].
- **10-16, mentor meeting 4 (Ryan).** [obs, MM1016 §1, §3]
  - "Totally aligned." Asks:
    - repeat with GPT-6 Luna;
    - add Verbalized Sampling with 3–5 options (**arm D, enumerate**);
    - 8 binary criteria plus creativity;
    - do not optimize cost; report trade-offs as arrows;
    - "LLMs untrustworthy" also counts as a result.
  - **What changed:** E008 (model contrast) and E009 (arm D) were created.
- **10-18/19, direction v2; E009-lite (arm D on Luna).**
  - DV2 recommends: an E010 silent-error oracle, E008, and E009 D; retire the `decide()` layer [obs, DV2 §3, §5].
  - Phase-1 comparison set = the 6 pilot questions; P1–P10 held out [obs, `docs/status-2026-10-18.md` L20].
  - D v1 accepted and frozen: 6/6 complete, 0 duplicates; r2/r3 18/18 [obs, E9I L25–41, L51–77].
  - **Key observation:** TR05 (missing borough) went undisclosed in 9/9 options; TR01 failed in 3/3 runs on one question [obs, E9I L51–77].
  - A token bug understated Luna's cost about 40×; fixed [obs, E9I L3–23].
- **10-19/20, scoring rules.**
  - SCORING added D-top/best/all and a 4th silent-error component, "misleading framing" [obs, commit 3234e7f8; DV2 L47].
  - ⟲ On 10-20, cost was no longer scored and repeats were "when time allows", which superseded the 10-19 rule of 3 repeats with full cost [obs, SC @7b9049bd vs 3234e7f8].
- **10-20, phase-1 summary.** mimo A 5/6, B 5/6, C 2/6; Luna A/B/C 6/6 [obs, `docs/phase1-summary.md` §2 L23–40].
  - Blind 8-criterion scoring was not done [obs, L4] and no later record shows it done **[unk]**.

### Phase 1.5: designing the eval layer (10-21 → 10-31)

- **10-21, ground-truth audit.** All 16 gold series were re-derived and match [obs, `docs/ground-truth-audit-2026-10-21.md` §2–3].
- **10-21, eval-layer research and deep dive.** Local tests [obs, `docs/eval-layer-deep-dive-2026-10-21.md` §1.5 L64–68]:
  - Number-derivability oracle: 307 numbers, 99% derivable, **0 true positives**. It was dropped.
  - Claim judge: TPR 4/7, TNR 25/25, against labels made by an AI, not humans. Kept as a flagging aid only.
  - Decision: a claim-level executed checker replaces the number oracle [obs, §3.1].
- **10-22 / 10-23, slide review and midterm.** Both were scheduled [obs, MM1016 L4]. Their outcomes are not recorded in the repo **[unk]**.
- **10-27, in-person meeting (Ryan and Rajeev; the transcript mis-hears the name, MM1106 L4).** [obs: pre-meeting brief, commits 3bda49a3 and 38a4300c; follow-ups in MM1106 L33, L51, L103; outcome itself memory-only]
  - No change of direction.
  - Probes raised: K = 5/7, interpretation-level sampling, paraphrase robustness, reasoning faithfulness. These became E009 follow-ups F1 and F2 on 11-01 [obs, E9F L1; MM1106 L51 maps the probes to F1 and F2]. F3 (reverse inference) was proposed by the team, not by the mentors [obs, E9F §3]. K = 5/7 and reasoning faithfulness were never run [obs, MM1106 L51].
  - VisJudge-7B was proposed as an auxiliary ranker only, never adopted [obs, deep-dive addendum L150–159].

### Phase 2a: the scorer as the instrument (11-01 → 11-07)

- **11-02, minimal plan and v0 scorer (`score_runs.py`).** [obs, `docs/v2-plan.md` L1–28; E9I L79–103]
  - Plan: detection first; gold = keyed readings + trap sheet; the LLM grader (Luna) runs in shadow.
  - v0 on D v1: repeat agreement 0.964; silent-error 25/54 in shadow.
- **11-02, g3.** An AI review pass found two scorer defects: the grader saw the question id instead of the question text, and a gold-tolerance floor produced a false match. Agreement with that review went from 0.950 to 0.978 [obs, E9I L107–124].
  - g3 was tuned on the same rows, so its agreement is an upper bound [obs, E9I L124].
- **11-04, standard decisions 1–6 → g4, g5, g6.** [obs, SC L44; E9I L147–219]
  - TR01 applies only to cross-year comparisons spanning 2020.
  - TR08 counts as handled only if the 2026 NULL rows are excluded or the bias disclosed.
  - NA (not PASS) when the triggering claim is absent.
  - "NYC totals" without a dataset qualifier fails TR07.
  - A disclaimer that reads as a data conclusion fails.
- **11-04, E009-F1: D v2 (free k + interpretation).** 18/18 complete; k median 2 [obs, E9I L133–145].
  - Framing errors unchanged: TR05 9/9, TR01 5/5.
  - Silent-error under g5: v1 15/54 vs v2 15/42, below the detectable effect [obs, E9I L147].
- **11-04, second grader.** The mimo grader hit its free quota after 21/42 options (agreement 0.954). A second Luna pass was used instead; it measures stability, not independence (0.963–0.992) [obs, E9I L156–189]. No human labels existed yet [obs, E9I L187].
- **11-04/05, E009-F2 (paraphrase).** Facet overlap within a phrasing ≈ across phrasings, so paraphrase moves framing no more than repetition does [obs, E9I L452–461].
- **11-06, decision 7 → g7 → g8.** A qualification counts only in the written output.
  - g7 was read too literally and was **superseded before any result used it** [obs, SC L44].
  - g8 results: D v1 24/54, F1 14/42, F2 42/84 [obs, E9I L467–481].
- **11-05, F3 reverse-inference trial (teammate).** The top-probability chart of each D v2 repeat-1 pilot question (7 images) was given to Luna in fresh contexts: "what analytical question does this chart answer?". 7/7 inferences, 0 tool calls [obs, LOG 11-05 entries]. Shown on the 11-06 deck [obs, E9F §3 L56]. Chart-only condition: titles stay visible, so the question leaks [obs, E9F L48]. The teammate's own folder was named `E010-reverse-inference` and is not in the repo; the inferred strings were restored later [obs, `experiments/E011-question-similarity/REPORT.md`].
- **11-06, mentor meeting 5 (Ryan).** [obs, MM1106 L20–34]
  - F1–F3 were "very impressive".
  - Next phase: a spectrum from explaining change to measuring drift (embedding round-trip, close the loop). He liked "LLM judge to supplement ground truth". The only milestone left is the final presentation.
  - ⟲ MM1106 L107 said "85 of 127 failure instances are facts the agent was never shown". The 11-07 reconciliation corrected the unit to 77 of 80 silent-error options that carry TR05, TR01, TR07 or TR08 [obs, `docs/v2-reconciliation-2026-11-07.md` L114–117].
- **11-07, V2 decisions (Bo).** [obs, `docs/v2-design-2026-11-07.md` §1]
  - D final = D v2.
  - The grader is "a machine estimate that is also the standard".
  - E010 order: profile first, then a plan check.
  - Drift measurement = cleared context + embedding + judge.
  - Dropped: E008 cross, arms A/B, D selection step, phase-1 quality scoring, pipeline-v2 S1–S6 (parked).

### Phase 2b: E010, harness candidates against same-day baselines (11-08 → 11-19)

- **11-08, E010-1 data profile.** 55% vs F1 33% → reverted [obs, E10I L17–19, L35–37]. The agent's own NULL-check queries fell 0.7 → 0.1 per run against the same-day baseline (1.0 → 0.1 against F1) [obs, E10I L48, L115].
  - ⟲ Corrected the same day: a same-day baseline gave 51%, so the profile has **no effect**, not a harmful one (H5) [obs, E10I L52, L55].
  - H6: a hermetic baseline gave 50%, so the auto-loaded skill had no measurable effect [obs, E10I L53].
  - H3c: the agent discovers missing data but does not disclose it ("knowing–doing gap") [obs, E10I L49].
  - **Method lesson:** only same-day baselines are valid [obs, E10S M1–M2].
- **11-08, C1–C4.** Baseline 51%; C1 coverage slot 80%; C2 68%; C3 just-in-time notes 45%; C4 80% (g8) [obs, E10I L75].
  - The rise is a scorer artefact: true coverage numbers were counted as unsourced ("a gap in the standard, not hallucination"). On traps plus unsupported claims the slot arms are 24–30% vs 49%, and TR05 goes 7/7 → 1/8 [obs, E10I L93]. This forced decision 9 (g8.1).
- **11-08, C5 (Bo's design: Plan → Data check → Final plan).** TR08 0/5, TR07 0/5 [obs, E10I L126–130].
  - Problems: a leak (136 check rows counted by an outcome value) and NIGHTDEF [obs, E10I L140–150].
- **11-08, embedding probe.** AUC 0.73–0.85 on one-field neighbours [obs, `experiments/E010-loop/probe/README.md`]. Bo: diagnostic only.
- **11-12/13, F3 step 2: question similarity (teammate).** 7 original vs inferred question pairs, MiniLM cosine: K1 0.998, K3 0.900, I1 0.782, K2 0.765, A1 0.683 and 0.637, A2 0.509 [obs, `experiments/E011-question-similarity/REPORT.md`]. Bo recorded it the same week as "method shakedown, not a result" because the chart-only condition leaks the question [obs, E10I L161]. Note: the teammate's folder names `E010-…` / `E011-question-similarity` collide with E010-loop and E011-generalisation; they are different experiments.
- **11-13, g8.1** (decision 8: TR01 passes on the visible 2020 fall, the cause is not required; decision 9: a computed check file counts as a source). Harness made hermetic [obs, SC L44; FZ L75–79].
- **11-13, C5 v2 vs same-day baseline.** 41% vs 42%; traps + unsupported claim only: 22% vs 42% [obs, E10I L172–173].
  - Not kept under the letter of the keep rule [obs, E10I L189–194].
  - **11-19, kept as v3** by Bo's exception [obs, E10I L196–200].
- **11-19, g8.2** (decision 10: calendar and unit numbers are not unsourced). The same C5 v2 runs re-scored: 41% → **22%**; same-day D v2 baseline unchanged at 42% [obs, E10I L230–232].
  - **Decision 10 was made after the result was seen, and it turned C5 v2 from "not kept" into "kept".** The report states this openly (Bo, 12-05). The harness comparison is D v2 42% vs v3 22% (same day 11-13, g8.2), not 41% → 22%.
- **11-19, v4 draft** (bundled direction ban + rows-per-year) 38% vs v3 22% → reverted [obs, E10I L250].
  - ⟲ The TR05 rise was first blamed on v4, then traced to a flaw in v3's own check [obs, E10I L265 vs L281].
- **11-19, g8.3** (decision 11: disclosing excluded no-borough rows is enough for TR05). Reason: the grader was inconsistent on the same sentence (23 PASS / 10 FAIL) [obs, SC L44; E10I L286]. All 15 arms were re-scored [obs, E10E L40].
- **11-19, T1 nested single-change arms (g8.3, same day).** v3 19%; + conclusion guard 36%; + check before the filter 22%; + denominator caution **11%** [obs, E10I L298].
  - Locked as **v4** [obs, FZ L115; E10I L315; commit 6cc6bd13].
  - Limits: one run of 18 per arm; development questions [obs, E10I L317].

### Phase 3: generalisation, and the eval catching our own regression (11-19 → 12-03)

- **11-19/20, E011 setup.** 25 new questions (20 ambiguous, 5 insufficient) [obs, IT L3–34].
  - An OpenCode git-snapshot slowdown was diagnosed [obs, IT L56–67].
  - ⟲ On 12-02 the timeouts did not reproduce on Bo's machine, and the config change had never been committed [obs, IT L199–215].
- **11-19, values-only round-trip runner (T3) built** and smoke-tested on 4 options; the full run (T5) was not done [obs, `experiments/E010-loop/roundtrip/README.md` L3].
- **11-20, clear questions TC01–TC20 added and run on v4 (teammate).** 20 clear questions, SQL-validated; frozen v4, one repeat; 20/20 runs, 27 chart options; stopped before reverse inference [obs, LOG 11-20; IT appended 11-20 entries; `clear-chart-roundtrip-2026-11-20/REPORT.md`]. Not graded by g8.3.
- **12-02, v4 over-caution found by hand.** [obs, IT L221–235]
  - Share of ambiguous-question answers that state a direction: D v2 10/21, v3 11/14, v3 + conclusion guard 3/16, v4 2/16.
  - Found with an approximate keyword count over the dev outputs, then read by hand [obs, IT L219]. Criterion c1 ("question answered") had 0 FAIL in every arm, and silent-error counts wrong statements, not missing ones, so neither could see it [obs, IT L230].
  - An 11-agent review: keep v4 frozen, add an over-caution metric, stop tuning on dev.
- **12-03, DG-1 (direction-given rate) created and frozen on dev before any E011 label.**
  - Two labellers agreed 192/192.
  - Dev Time questions: v3 13/14 → v4 0/15, −93 points [−100, −77] [obs, IT L246–249].
- **12-03, E011 headline** (pre-registered, commit 4f093a19 at 12:12; the runs had finished at 02:27, so the pre-registration preceded scoring, not running; 21 questions, same day) [obs, IT L281–326; git]:
  - Silent-error D v2 42/57 = 74% → v4 23/51 = 45%, **−29 [−55, −4]**.
  - DG-1 on Time questions 84% → 18%, **−66 [−92, −37]**, which tripped the pre-registered regression rule.
  - Not fixed: TR04 5/6 → 8/8, TR06 7/7 → 8/8.
  - Post hoc [obs, IT L334–354]: removing three trap families turned −29 into +8. In 5 of v4's 9 TR01 FAILs the 2019→2020 drop was named, but g8.3 wanted the gold's bracketed numbers.
  - **→ TR01 blind re-judge rule** frozen (file sha256 a1d13e81) before the ablation was scored. Readers are Claude sub-agents, blind to arm [obs, LIM L19]. 123/123 reader agreement; 34 flips, all FAIL → PASS [obs, IT L406–413].
- **12-03, E012 question and gold set frozen:** 10 questions, 9 in the headline [obs, IT L369–373].
- **12-03 runs, 12-04 00:12 scored and decided: ablation** (pre-registered in AB; 5 arms × 21 questions) [obs, IT L388–431]. Silent-error with TR01 re-judged, and Time DGR:

  | Arm | Silent-error | Time DGR |
  |---|---|---|
  | v3 | 65% | 92% |
  | v4 | 51% | 4% |
  | v4 − conclusion guard | 47% | 96% |
  | v4 − check before the filter | 58% | 29% (6/21) |
  | v4 − denominator caution | 54% | 0% (0/23) |

  - Note: 29% vs v4's 4% is a 25-point same-day spread between two arms that both contain the guard [inf].

  - Decisions: drop the **conclusion guard**; keep **check before the filter**; denominator caution unresolved under g8.3, kept under the re-judgement.
  - Primary-view CIs: guard −4 [−27, +21]; check before the filter +11 [−10, +33]; denominator caution +3 [−15, +23] [obs, CC #3; DL H5].
  - Same-prompt noise: v4 vs v4 +16 [+4, +29] with TR01 re-judged ⟲ **+12 [−4, +27] in the primary view** [obs, IT L456; CC #2].

### Phase 4: dev rounds, validation of the instrument, freeze (12-04)

- **12-04 morning, denominator caution kept.** Bo kept it outright and dropped the "check before the filter only" arm. This is a recorded deviation from AB [obs, IT L479–488; R2 L18–22].
- **12-04, round 2** (kept base vs + recording-change rule, round-2 wording; 7 questions × 2 reps) [obs, IT L491–531]:
  - TR04 + TR06 FAILs, with the TR04/TR06 re-judge rule (file sha256 8897f5b4) frozen with R2: 25 → 0.
  - Silent-error (TR01 re-judged): 84% → 55%.
  - Time DGR as labelled: 95% vs 95%. All registered conditions met.
  - Side effect: FACTOR 2 → 8.
- **12-04, pre-freeze review (PF).** [obs, PF L94–140, L264–301]
  - **Round-2 wording was narrowing the asked years.** On the asked window, Time DGR was 30% vs 95%, −0.65 [−0.81, −0.44]; 20/31 rule-arm options narrowed the window to 2016/17–2025.
  - **Instrument gaps found:**
    - M2: no human check of the judges;
    - M3: no question-fidelity metric;
    - M4: a one-arm E012 is inadequate given the noise.
  - **Miss localisation:**
    - L2 (grader input cut-offs) = 0.
    - Recording-change misses: L1 (agent) 71%, L3 (grader) 29% [21, 38]; TR01 alone L3 56%.
    - L1b (found in the check, not written): 73% [61, 82] without a rule vs 6% [3, 12] with one [obs, PF L548].
  - **Grader test–retest:** 21/156 verdicts (13%) flip on identical evidence [obs, PF L301].
- **12-04, round 3** (kept base vs + rule with asked-window wording = **round-3 candidate**). All 8 registered conditions met [obs, PF L345–356]:
  - TR04 + TR06: 24 → 5.
  - Silent-error, primary view: **76% → 31%, −45 [−59, −27]**.
  - Asked-window DGR: 79% → 100%, +21 [0, +47]. NARROWED_SILENT 0/0.
  - FACTOR hypothesis H1 ("the rule drops the word police") was disproved [obs, IT L577–579].
- **12-04, g8.4 candidate frozen before any M2 label** (file sha256 edaf0d56). It adds construct items, a judging SOP and a majority of 3 passes [obs, IT L616–628]. M2 sheet: 60 items [obs, IT L600–602].
- **12-04 ~19:21, round 4** (round-3 candidate vs + **required caveat field**) [obs, PF L581–600]:
  - Condition 4 failed: asked-window DGR 78% → 61%, −17 [−32, 0].
  - Primary-view silent-error 30% → 21%, −9 [−18, 0]. The field added a median of 327 words.
  - → not entered.
  - Pre-freeze budget used: 62/80 [obs, IT L667].
- **12-04, clear-question reverse inference completed (teammate).** The top chart of each TC question (20 images, no ties) read by Luna in 20 isolated sessions, chart only, 0 tool calls; MiniLM cosine between asked and inferred question: mean 0.905, median 0.912, range 0.788 (TC08) – 0.981 (TC02) [obs, `clear-chart-roundtrip-2026-11-20/REPORT.md`]. No threshold, no accuracy claim, no g8.3 grading.
- **12-04 late.** Bo approved: E012 harness = round-3 candidate; no round 5; the scorer is chosen mechanically by M2; E012 gets its own budget [obs, IT L688–693]. Checkpoint commit 8f6991f0.
- **12-05, M2 human check** (Bo, one human, blind, 60 items, 10 per set) [obs, M2V L4–42]. M2 replaces the four earlier "pending Bo" hand-check lists (DG-1 twice, TR01 flips, round 2; IT L313, L404, L411, L514) (Bo, 12-05):
  - TR01 re-judge vs Bo 10/10; g8.3 2/10 on the same items.
  - TR04/TR06 re-judge 9/10; g8.3 4/10.
  - DG-1 10/10; asked-window and full-span direction 10/10.
  - FACTOR (g8.3) 7/10, fidelity qf 7/10, other trap families 8/10 → "extend to 20". Bo declined, so these are **UNVALIDATED** [obs, IT L716–721].
  - g8.4 agreement 27/40 vs g8.3 21/40, but it gave PASS on 9/13 Bo-FAIL items vs 0/13 → **g8.4 not adopted**; primary = g8.3 + re-judge.
  - 21/60 labels marked unsure; 8 of g8.4's 9 loosening items are unsure [obs, IT L722].
  - ⟲ The FACTOR cause in PF §1, "(c) the grader keys on the literal word police", is superseded: the owner's standard requires the source to be stated, so g8.3's FACTOR FAILs are mostly correct. "Not caused by the rule" stands [obs, PF L74; IT L720].
- **12-05 01:05, gold merged (file sha256 b6a3d7f4) and PREREG frozen (file sha256 c18a2646)** on Bo's signature [obs, IT L725–733; PRE12 L3, L106].
- **12-05 01:05–02:10, E012 run.** 3 arms × 10 questions × 2 reps, same blocks. 60/60 units; 0 infrastructure reruns. Two step-limit hits; one kept-base unit produced no options and counts as a result [obs, IT L738].
  - Deviation D1: a NUL byte in two D v2 runs' own code crashed the scorer. A launcher shim fixed it and all 29 frozen hashes were unchanged [obs, DEV L5].
- **12-05 ~03:00, E012 scored** (primary view; 8 blind readers, all agreed) [obs, E12R L13–49]:
  - Silent-error: D v2 27/43 = 63%; kept base 28/40 = 70%; final harness 15/40 = 38%.
  - Final − D v2 **−25 [−52, −1]**; final − kept base **−32 [−55, −12]**; kept base − D v2 +7 [−3, +19].
  - Asked-window DGR: 77% / 96% / 87%. Gate 4 PASS; pre-registered statement **SUPPORTED**.
  - Secondary views for final − D v2 cross 0: plain g8.3 −15 [−39, +3]; g8.4 −28 [−62, +3].
  - TR04 FAILs unchanged (8 / 9 / 8).
- **12-05, project frozen for writing.** Commits 5d6656c6, 9bd742df, 3e528f73; local tag `frozen-2026-12-05` [obs, git].
- **12-05 18:28 UTC, teammate push to origin/main** (02cc2f23, 0642a643): the TC01–TC20 reverse-inference results, `E011-question-similarity/`, and `final-code/`, a demo harness that runs one question and exports the top-probability chart. **`final-code/prompts/generate.v4.md` is byte-identical to v4 (sha256 80677c78), not the final harness** [obs, shasum]. Merged locally as `b03ac277` (append-only conflicts in IT and LOG; all 32 PREREG-hashed files unchanged). Secret scan of the full remote history (104 commits, all branches, PR refs, tags): 0 credentials; hits were image base64, a URL parameter and a test placeholder [obs, 12-05 scan].

## 1.4 Scorer history

| Version | Date | Change | Why (forcing evidence) | Source |
|---|---|---|---|---|
| v0 / g1 | 11-02 | machine checks + Luna grader in shadow | first instrument | E9I L79–103 |
| g3 | 11-02 | question text, data facts, rules, relative tolerance | grader saw the question id; tolerance gave a false match | E9I L107–124 |
| g4 | 11-04 | decisions 1–3 (TR01 scope, TR08 "handled") | standard ambiguity on review | SC L44 |
| g5 | 11-04 | c6 caveat restricted to per-crash rates | g4 failed death counts wrongly | E9I L149 |
| g6 | 11-04 | decisions 4–6 (NA rule, "NYC totals", disclaimer as conclusion) | review disagreements | SC L44; E9I L191–219 |
| g7 | 11-06 | decision 7, read literally | — superseded before use | SC L44 |
| g8 | 11-06 | decision 7 (written output only) | g7 too literal | SC L44 |
| g8.1 | 11-13 | decisions 8–9 (TR01 without cause; check file is a source) | standard demanded a cause not in the data; provenance false positives | SC L44; E10I L146–150 |
| g8.2 | 11-19 | decision 10 (calendar and unit numbers) | 8/8 unsourced flags on C5 v2 were false | SC L44; E10I L219–230 |
| g8.3 | 11-19 | decision 11 (TR05 disclosure is enough) | grader inconsistent on the same sentence (23 PASS / 10 FAIL) | SC L44; E10I L285 |
| + TR01C | 12-03 | crash-count trends split off as auxiliary, never in the headline | TR01's frozen scope | E011 PREREG L14 |
| + TR01 re-judge | 12-03 | blind two-reader rule | g8.3 FAILed disclosures without the gold's numbers | IT L352–413 |
| + TR04/TR06 re-judge | 12-04 | same, for coding change and missing-factor shift | same strictness | R2; IT L493 |
| g8.4 (candidate) | 12-04 | construct items, SOP, majority of 3 | 3 re-judge rules needed; 13% test–retest flips | PF L494–512 |
| **E012 primary** | 12-05 | g8.3 + TR01/TR04/TR06 re-judge (G3) | M2: g8.4 loosens (9/13) | M2V L29–42; SCORER.json |

**Pattern** [inf]: from g3 to g8.3, each version was forced by a disagreement found on run data. Until 12-05 every check was against AI or owner reading, never against blind human labels. This is the main reason the M2 check matters.

## 1.5 Turning points (TP)

| # | Date | From → to | Forcing evidence | Planned / reactive |
|---|---|---|---|---|
| TP1 | 10-09 | agent-first (ask / enumerate / proceed) → evaluation layer as the product | Ryan's two-level framing (DV2 L12); E003/E004 showed silent, confident errors | mentor-driven |
| TP2 | 10-13/14 | one tool-less call → one bounded agent run; one model (mimo) | E006: 403 errors, steps=1 narration; E005 vision | reactive |
| TP3 | 10-16 | mimo only → + GPT-6 Luna and arm D (enumerate) | Ryan's asks (MM1016) | mentor-driven |
| TP4 | 10-21 | number oracle → claim-level checker + LLM grader | oracle: 0 true positives | reactive |
| TP5 | 11-02 | many options → detection first, one script, one gold, one sheet | Bo: not minimal (v2-plan L9) | planned |
| TP6 | 11-07 | measurement only → prevention treatments (E010) | 77/80 silent-error options carry 4 trap families (reconciliation L115); Ryan 11-06 | planned, mentor-prompted |
| TP7 | 11-08 | old baselines → same-day, hermetic baselines | profile "harm" was a baseline artefact (33% vs 51%) | reactive |
| TP8 | 11-08 | "give the agent facts" → "give it an action step" (C5 → v3) | profile no effect; knowing–doing gap (H3c) | reactive |
| TP9 | 11-19 | bundled changes → nested single-change arms | v4 draft gave a mixed result | reactive; split rule written beforehand |
| TP10 | 12-02/03 | silent-error alone → silent-error + DG-1 (+ later fidelity) | v4 stated a direction in 2/16 answers; silent-error could not see it | reactive |
| TP11 | 12-03/04 | trust g8.3 → blind re-judge of TR01, TR04, TR06 | g8.3 demanded gold reference numbers | reactive; each rule frozen before its use |
| TP12 | 12-04 | round-2 wording → asked-window wording | asked-window DGR 30% vs 95% | reactive; pre-registered before run |
| TP13 | 12-04 | one-arm E012 → 3 arms × 2 reps, same blocks | same-prompt noise +12 to +16 points | reactive |
| TP14 | 12-05 | g8.4 primary if validated → g8.3 + re-judge | M2 loosening 9/13 vs 0/13 | mechanical rule fixed before labels |

## 1.6 Dead ends and rejected ideas

| Idea | Date | Why rejected | Source |
|---|---|---|---|
| Codex as a baseline subject | 10-03 | global instructions leaked in | LOG L9–13 |
| Tool-less call; `steps=1` (agent and review) | 10-13/15 | 403 errors; narration; slow review becomes a format failure | E006 §3; PROTOCOL L122 |
| Stall detector | 10-15 | killed healthy runs; left off | PROTOCOL L118 |
| 0–12 rubric | 10-16 | replaced by binary criteria | MM1016 §5.4 |
| `decide()` layer (Jev, CLM) | 10-18 | retired in favour of eval-first | DV2 §5.4 |
| Number-derivability oracle | 10-21 | 0 true positives on 307 numbers | deep dive §1.5 |
| Claim judge as primary scorer | 10-21 | TPR 4/7 on AI labels | deep dive §3.1 |
| VisJudge-7B | 10-27 | ranker only, never adopted | deep-dive addendum |
| mimo second grader | 11-04 | free quota; Luna second pass instead | E9I L156–189 |
| g7 | 11-06 | too literal, superseded before use | SC L44 |
| Pipeline v2 S1–S6, E008 cross, arms A/B, D selection step | 11-07 | out of scope for V2; parked | v2-design §1 |
| E010-1 data profile | 11-08 | no effect against same-day baseline; displaced the agent's own NULL checks | E10I L17–51; E10S R5 |
| Coverage slot (C1/C2/C4) | 11-08 | silent-error up to 68–80% via unsourced coverage numbers | E10I L74, L93 |
| C5 v1 | 11-08 | outcome leak, NIGHTDEF | E10I L140–150 |
| Embedding round-trip as the drift metric | 11-08/13 | AUC 0.73–0.85; diagnostic only; full measurement (T5) not run | probe README; roundtrip README |
| v4 draft (bundled) | 11-19 | 38% vs 22%; mixed | E10I L247–258 |
| **Conclusion guard** | 12-03 | target family 0 → 0; Time DGR 4% with it vs 96% without; silent-error −4 [−27, +21] | IT L431–442; CC #3 |
| "Check before the filter only" arm | 12-04 | removed when denominator caution was kept | IT L488 |
| **Round-2 wording** | 12-04 | narrowed the asked years: asked-window DGR 30% vs 95%; had passed all registered conditions as labelled | PF L94–98; DL H9, Note 3 |
| L1b fixes F2 (re-inject check summary) and F3 (same-model critic) | 12-04 | distance hypothesis rejected (median 5 events in both groups); flip and hedging risk. F1 (code gate) deferred | PF L572–575 |
| H-L2 (grader input cut-offs cause misses) | 12-04 | L2 = 0 | PF L271 |
| FACTOR H1 (rule drops "police") | 12-04 | disproved (8/10 vs 9/10) | IT L577–579 |
| **Required caveat field** | 12-04 | asked-window DGR −17 [−32, 0] (condition 4 failed); target family already 0; gain −9 [−18, 0]; +327 words | PF L581–600 |
| Round 5 | 12-04 | declined; 18 units unused | PF L690 |
| **g8.4** | 12-05 | loosening: PASS on 9/13 Bo-FAIL items vs 0/13 | M2V L29–42 |
| M2 extension to 20 items | 12-05 | declined by Bo; S3/S5/S6 reported UNVALIDATED | IT L719 |
| Values-only round trip (T3 full run, T5) and the alignment judge | 11-19 → | runner built, smoke-tested on 4 options; never run in full; the judge with 30–40 human labels was not built | roundtrip README L3; E10S L92 |
| K = 5/7 sampling, reasoning faithfulness, generator × reviewer cross | 10-27 / 11-07 | not run (internal only; not discussed outward, §1.1 item 14) | MM1106 L51; v2-design L19 |

## 1.7 Errata index (later wins)

1. E001 "59.44%" → 97% e-bike coverage (LOG L24).
2. E004 "numbers from memory" → web search (E004 REPORT correction).
3. SCORING 10-19 (3 repeats, cost) → 10-20 (no cost, repeats when time allows).
4. MM1106 "85 of 127 instances" → 77 of 80 silent-error options (reconciliation L114–117).
5. E010-1 "worse" → no effect (E10I L51).
6. v4-draft TR05 rise blamed on v4 → v3's own check flaw (E10I L279).
7. C5 silent-error moves with the scorer version (74% → 41% → 44% → 38%) and v3 22% → 19% under g8.3. Always quote the scorer version with the number (E10I; E10S L21–24).
8. Decision-11 tally: "23 PASS vs 4 FAIL" (E10S, E10E) → 23 PASS / 10 FAIL, 4 solely over the range (SC L44).
9. Same-prompt noise "+16 [+4, +29]" is the TR01-re-judged view → primary view +12 [−4, +27] (CC #2).
10. PF A5 "between days" → between sessions on one day (CC #1).
11. PF §1 FACTOR cause (c) → superseded by Bo's 12-05 standard (PF L74).
12. "76% → 31%" is one same-day dev test, round-3 candidate, not "final harness" (CC #4, #7, #10).
13. CC 18 groups as listed in CC L9–26 (wording strength, counts, view names). R2 L19–20 keeps "4 arms" because the file is frozen; DL corrects it to 5 E011 arms (CC L30).
14. Stale records: DL S8, S9, S14, S15 and LIM L3 still say "M2 pending". A7 and IT 12-05 override them [obs].
15. "C5 → v3: 41% → 22%" is a scorer re-score (g8.1 → g8.2), not a harness effect; the harness contrast is D v2 42% vs v3 22% (E10I L230–232).
16. Profile NULL queries "1.0 → 0.1" is against F1; against the same-day baseline it is 0.7 → 0.1 (E10I L48, L115).
17. "Reggie" (memory) → Rajeev (repo; MM1106 L4).
18. The ablation decision is dated 12-04 (scored 00:12), runs 12-03 (IT L388–431).
19. H3c and L1b are the same class of failure, not the same phenomenon (§1.2, 2f).
20. "Round-trip not run" is true only for the values-only T3 run; chart-only round trips were run by a teammate (11-05, 12-04).
21. Memory "day-to-day DGR noise ≈ 20 points" → between sessions on one day (CC #1).

## 1.8 Gaps the synthesis cannot fill **[unk]**

- September kickoff and mentor meeting 1 (no repo record).
- Outcomes of the 10-05 team meeting, the 10-22 slide review, the 10-23 midterm and the 10-27 meeting. The 10-27 meeting exists in memory only.
- Phase-1 blind 8-criterion scoring and E004 human scoring were promised and never logged.
- The 11-13 "four numbers" checkpoint and the full drift measurement (T5) were not delivered [inf].
- LOG.md has no entries from our side between 10-20 and 12-05 (the merged teammate entries cover 11-05 to 12-04). The record for that period is ITERATIONS, SCORING and git.
- Mentor-meeting transcripts after 11-06 exist on disk but were not read (Bo: no material content).
- No blind quality comparison of A–D; the choice of D rests on team judgement.

## 1.9 Verification record (2026-12-05)

- An independent agent re-checked 62 numeric or dated claims of the v1 draft against the primary files and git: 52 MATCH, 4 MISMATCH, 5 AMBIGUOUS, 1 NOT FOUND. The NOT FOUND (g3 agreement 0.978) was located by hand at E9I L113. Every mismatch and ambiguity is corrected above (errata 15–21 and the timeline).
- Of the 8 feedback arrows in the first two-line draft, 6 were documented and 2 partly; 5 documented arrows that the draft had missed were added.
- Checked file hashes vs commits: a1d13e81, 8897f5b4, edaf0d56, c18a2646, b6a3d7f4 are file sha256 values, not commits; the rest are commits with matching dates.
- Teammate push merged (b03ac277); full remote history scanned for credentials: 0.

## Open questions for Bo (Phase 1 v2)

- **Q1 (answered 12-05).** Outward, the delivered system is the final harness (PCF-final). The demo now runs it: `final-code/settings.json` → `prompts/generate.final.md` (sha256 7ff11fa9); 7 unit tests pass; the offline replay reproduces all 20 E012 final-harness prompts byte-for-byte and exports all 44 option PNGs identically. A live run with the final prompt has not been made (one API call).
- **Q2 (answered 12-05).** Name system §1.0b and registry §1.0c adopted. Grader versions: the body says "revised N times under 11 standard decisions"; the version table goes to an appendix.

---

# Phase 2: the research argument (v2, waiting for Bo)

Names follow §1.0b/§1.0c. Internal ids are given in brackets only for traceability. Evidence classes: **[held-out]** = E012, pre-registered, run once; **[dev]** = development or generalisation data, same-day, some pre-registered; **[diag]** = diagnostic analysis of saved outputs, no new runs.

## 2.0 Owner direction for Phase 2 (Bo, 2026-12-06)

1. **Spine.** The goal is the best visualization answer (chart + conclusion) to an analyst's vague question on Honda 99P-style mobility data. The method was improved step by step (architecture, prompt, harness), and evaluation is how the methods are compared.
2. **Two parts.** Part 1 = methods and their effect (main line). Part 2 = the evaluation method, told on its own (grader, metrics, validity). A short evaluation protocol comes before Part 1 so that every metric is defined before it is used.
3. **Figures.** One figure holds only arms that are comparable (same questions, same scoring view; same day by default). Where arms are not paired, split into panels or figures; the path across panels must still read as one story.
4. **Write what was done.** Each step is reported as it happened; anything that does not fit the logic is left out, not bent.
5. **"Best" is defined operationally** as most trustworthy and useful (three properties, §2.1); visual design is out of scope and stated as a limitation.
6. **RQ1 covers the whole design space since September** (all approaches and harness versions are compared; the report ends on the best one). mimo was the first model; it performed worse, so the team moved to GPT-6 Luna.
7. F3 is written openly in the held-out section. Part 2 follows a validity argument, aligned item by item with Phase 1 (§2.4C).

## 2.1 Problem, goal and definition

- **Setting.** An analyst asks a vague question of a public road-safety dataset ("Is Queens getting safer for cyclists?") and needs a chart and a conclusion to act on. The same need exists in 99P's mobility and safety work, where the data are administrative records whose recording practices change over time (17 such issues in this one dataset) [obs, `docs/scenario-data-v1.md` §3].
- **The failure.** An agent can return a chart and a fluent conclusion that is wrong *in context* while every number is computed correctly: a fall in crashes that is a 2020 change in what police record; a vehicle-type trend that is a coding change; a borough ranking that drops 30% of rows. Nothing in the output signals it: a **silent error** [obs, E003/E004; SC].
- **Goal.** The best visualization answer, defined by three measurable properties:

  | Property | Meaning | Metric |
  |---|---|---|
  | Correct in context | No error a reader could not detect from the output | Silent-error rate (SER) |
  | Responsive | It still answers: says whether the asked quantity rose, fell or stayed flat | Direction-given rate (DGR, AS-DGR) |
  | Faithful to the question | It answers what was asked, or says so when it narrows | Question fidelity (QF) |

  Not measured: visual design quality and reader comprehension (limitation).
- **Why it is hard.** (1) The arithmetic is right, so number checks find nothing (0 true positives on 307 numbers). (2) The agent often finds the issue and does not write it. (3) A fix can lower errors by saying less or by answering a narrower question. (4) The judge is an LLM whose strictness and noise are as large as the effects [obs].

## 2.2 Research questions

- **RQ1 — Method.** Across the designs we built for this analyst scenario (Plain, Critique-and-revise, Self-check, Enumerate, and the Plan–Check–Finalize harness with check- and write-stage safeguards), which gives the most trustworthy visualization answers on new questions, and why does it work?
  - Answer in one line: **PCF-final**, the best of the three configurations compared on the held-out set (ENUM, PCF-base, PCF-final); the other designs were eliminated during development for the reasons in the design-space table (§2.4B) and never ran on the held-out set. It has the lowest held-out silent-error rate and met the pre-specified threshold for answering over the requested years (F1–F5). Why it works: in matched development samples, configurations with an explicit disclosure requirement less often left a finding from the agent's own check out of the conclusion (F10, observational); PCF-final adds both the check and the disclosure, and the held-out test supports that pair of changes.
  - Evidence classes differ along the path and are labelled: early approaches were compared on completion and by team judgement; later steps by same-day silent-error comparisons on development data; the last three configurations on a pre-registered held-out test.
- **RQ2 — Evaluation.** What must an LLM-based evaluation include to compare these methods reliably?
  - Answer in one line: (1) guardrail metrics beside the error metric; (2) a judge validated against blind human labels (adjudication + audit), where the direction of disagreement matters more than the agreement rate; (3) a noise-aware design (same-day pairs, repetitions, one change at a time, a pre-registered held-out test).

Not claimed: drift measurement by round trip; generality across models or datasets; human preference.

## 2.3 Contributions

| # | Contribution | Type | Status |
|---|---|---|---|
| C1 | **PCF-final**, a Plan–Check–Finalize harness with four safeguards (CS-1, CS-2, WS-1, WS-2 with asked-scope), plus a runnable demo | artefact | held-out tested |
| C2 | **Trap catalog and gold standard** for NYC crash data: 17 catalog traps, question-specific items in 7 classes, gold readings for 3 graded question sets (6 dev, 21 generalisation, 10 held-out), plus an SQL-validated clear-question set (TC01–TC20) used for reverse inference (no trap items, not graded). Attribution: team | artefact | gold re-derived (16 series) and merged before the test |
| C3 | **Evaluation layer**: silent-error rate + guardrails (DGR, AS-DGR, question fidelity) + adjudicated grader (rubric grader + blind adjudication) + human audit | artefact | parts validated, parts not (F11) |
| C4 | **Change-admission discipline**: same-day baselines, one change at a time, the 4-gate rule (general wording; needed by ablation; no DGR harm; pass a held-out set frozen before design), pre-registration, a held-out acceptance gate | method | applied from 12-03; rejected two of our own candidates |
| C5 | **Miss localisation** (Agent: unseen / finding-to-conclusion gap / partial; Grader-input; Grader) from saved artefacts, with no new runs | method | dev, diag |
| C6 | Findings F1–F14 below | finding | ranked |

## 2.4 Report architecture (two parts)

### 2.4A Evaluation protocol at a glance (half a page, before Part 1)

- Unit of analysis: one chart option (chart + answer + interpretation). Agents return 1–5 options per question.
- The three metrics of §2.1, with one sentence each on how they are scored.
- Scoring view: the adjudicated grader (rubric grader + blind adjudication on recording-change items); development-set figures before 12-03 use the rubric grader g8.3 alone (adjudication labels do not exist for them).
- Question sets: Development (6), Generalisation (21), Held-out (10; 9 headline). Model: GPT-6 Luna, 50 steps.
- Comparison rules: same-day pairs; question-cluster bootstrap CIs; the change-admission rule; pre-registration for the generalisation and held-out tests.
- Pointer: "how far these numbers can be trusted" → Part 2.

### 2.4B Part 1 — Methods and their effect

**Design-space table (the whole path since September).** Rows from different days or question sets are not comparable with each other; the figure captions say which bars share a day.

| Stage | Method | Compared with | Data · date · view | Effect | Decision | Evidence |
|---|---|---|---|---|---|---|
| Preliminary | Plain, Critique-and-revise, Self-check (mimo) | each other | 6 pilot · 10-14/16 · completion + gold match | 5/6, 5/6, 2/6 | mimo completed fewer runs and hit rate limits | phase1-summary L23–40 |
| Preliminary | Same three on GPT-6 Luna; Enumerate v1 | each other | 6 pilot · 10-19/20 · completion | 6/6 each; Enumerate 6/6, 0 duplicates | Move to Luna; Enumerate chosen by team judgement (no blind quality scoring) | phase1-summary; E9I L25–41 |
| Preliminary | Enumerate v1 → ENUM (free k + interpretation field) | v1 | 6 pilot · 11-04 | k median 2; SER 15/54 vs 15/42 (no detectable change) | ENUM becomes the base | E9I L133–147 |
| Fig. 1a | ENUM + data profile (facts in context) | ENUM, same day | Dev 6 × 3 · 11-08 · g8.3 | 50% vs 49% | No effect → reverted | E10E stage 1 |
| Fig. 1 main | **PCF-core** | ENUM, same day | Dev 6 × 3 · 11-13 · g8.3 | **22% vs 42%** | Kept | E10E stage 3 |
| Fig. 1 main | PCF-core + WS-3 → + CS-1 → + WS-1 = **PCF-v4** | PCF-core, same day, nested | Dev 6 × 3 · 11-19 · g8.3 | 19% → 36% → 22% → **11%** | PCF-v4 locked | E10E stage 5 |
| Fig. 2a | PCF-v4 on new questions | ENUM, same day | Generalisation 21 · 12-03 · adjudicated | SER 74% → 35% (pre-registered plain-g8.3 view: 74% → 45%, −29 [−55, −4]); **DGR 84% → 18%** | Over-caution found | master table A; IT L281–326 |
| Fig. 2b | Ablation: PCF-core / PCF-v4 / PCF-v4 − WS-3 (= **PCF-base**) | each other, same session | Generalisation 21 · 12-03 · adjudicated | SER 65% / 47% / 43%; DGR 92% / 4% / 96% | WS-3 retired → PCF-base | master table A |
| Fig. 2c | PCF-base + CS-2 + WS-2 (asked-scope) = **PCF-final** | PCF-base, same day, 2 reps | Generalisation 7 · 12-04 (R3) · adjudicated | SER 76% → 31%, −45 [−59, −27]; AS-DGR 79% → 100% | Candidate for the held-out test | master table A; PF L345–356 |
| Fig. 2d (main) | **ENUM vs PCF-base vs PCF-final** | each other, same blocks, 2 reps | **Held-out 9 · 12-05 · adjudicated, pre-registered** | SER 63% / 70% / **38%**; AS-DGR 77% / 96% / 87% | SUPPORTED | E12R |

**Figure 1 (development set; one scoring view, g8.3; same 6 questions × 3 repeats). Message: "from 42% to 11%".** (Bo, 12-06)
- Left, small panel: facts do not help (ENUM 49% vs ENUM + data profile 50%, 11-08).
- Main chart, one sequence of bars: ENUM 42% → PCF-core 22% → + WS-3 36% → + CS-1 22% → + WS-1 = PCF-v4 **11%**.
- On the chart itself (not only the caption): the bars are grouped by day (11-13: ENUM, PCF-core; 11-19: PCF-core rerun 19%, then the nested steps), and the 19% rerun is drawn as its own bar or marker, so each day's controlled comparison is visible at a glance (external review, 12-06; keeps Bo's one-chart decision).
- Caption carries the honesty, not the layout: the first two bars are from 11-13 and the nested steps from 11-19; PCF-core ran on both days (22% and 19%), a 3-point rerun difference; development set, one run of 18 per arm [obs, E10E L11–17].

**Figure 2 (new questions; top row silent-error rate, bottom row direction-given rate; four panels; adjudicated view).** (Bo, 12-06)

| Panel | Arms | SER (bars) | DGR as labelled (bars) | Asked-scope DGR (overlay marker) |
|---|---|---|---|---|
| a · 12-03 · 21 generalisation questions | ENUM → PCF-v4 | 74% → 35%; **tick on the PCF-v4 bar at 45%** = the pre-registered plain-g8.3 value | 84% → 18% | — |
| b · 12-03 ablation · same 21 | PCF-core / PCF-v4 / PCF-base | 65% / 47% / 43% | 92% / 4% / 96% | — |
| c · 12-04 · **selected subset of 7** | PCF-base → PCF-final | 76% → 31% | 79% → 95% | 79% → 100% |
| d · held-out · 9 × 2 reps (main) | ENUM / PCF-base / PCF-final | 63% / 70% / **38%** | 100% / 100% / 100% | 77% / 96% / 87% |

Caption must say:
- Panel a: the pre-registered result is the plain-g8.3 view (74% → 45%; body text cites −29 [−55, −4]); the blind adjudication rule was created after this result was seen.
- Bottom row: bars are DGR as labelled in every panel. The asked-scope metric was created on 12-04, so panels a and b do not have it.
- Panel c: the 7 questions are the generalisation questions where TR04 or TR06 failed in an earlier arm (R2 L45–55), i.e. where recording-change errors concentrate. The same PCF-base is 43% on 21 questions (b) and 76% on these 7 (c). Testing on the hardest questions inflates the effect, one reason the held-out result is 38% and not 31%.
- Noise is visible in the figure: PCF-v4, same day, same 21 questions, 35% in panel a and 47% in panel b (12 points). This is why the held-out test used 2 reps and same-block arms.
- Panels a–c are development evidence; panel d is the result [obs, master table A, C; E12R].

**Part 1 sections.**
1. The scenario and the baseline agent (ENUM): how it answers, and how often it is silently wrong (42–50% on the development set; 63% on held-out).
2. Preliminary approaches and the choice of Enumerate and of GPT-6 Luna (table rows 1–3).
3. Architecture: Plan–Check–Finalize (Fig. 1a–b). F8.
4. Safeguards, one at a time (Fig. 1c), and what new questions showed (Fig. 2a–c). One line each for the decisions: WS-3 retired because of over-caution (detail in Part 2, case 1); asked-scope constraint added because the first wording narrowed the question (Part 2, case 2); WS-4 rejected by the admission rule (F9).
5. **Held-out results** (Fig. 2d): F1, F2, F4, F5, and **F3 stated openly** — the development advantage of the PCF line was not confirmed for PCF-base on held-out questions (PCF-core and PCF-v4 never ran there); the held-out gain appears with CS-2 + WS-2. This is the argument for the held-out test.
6. Why it works: the finding-to-conclusion gap (F10), marked as an observational contrast; what remains unsolved (Vehicle-taxonomy drift).
7. The delivered system: PCF-final and the demo.

**Bridge between the parts:** the feedback table of §1.2 (13 arrows), with one sentence: every number in Part 1 is as trustworthy as Part 2 shows, and the evaluation's findings drove the method changes.

### 2.4C Part 2 — The evaluation method (a validity argument)

Each section answers one question a sceptical reader would ask. The "Phase 1 items" column shows that every evaluation item of the chronology has exactly one home (alignment check done 2026-12-06).

| § | Question | Content | Findings | Phase 1 items placed here |
|---|---|---|---|---|
| E1 Construct | Do the metrics measure "trustworthy answer"? | Why numbers are not the unit (number oracle: 0/307) and claims are; the silent-error rate and its four components; the trap catalog and gold standard (17 traps, 7 item classes, gold re-derived); what SER cannot see and the guardrails added for it (DGR, AS-DGR, QF). **Case 1:** over-caution (DGR 84% → 18%; located by ablation). **Case 2:** narrowing (AS-DGR 30% vs 95%) | F6, F7 | §1.2 2a, 2e; TP4, TP10, TP12; ground-truth audit; dead ends: number oracle, claim judge as primary, 8-criterion blind scoring (not done) |
| E2 Instrument | How is a verdict produced? | The rubric grader and its written standard; it was revised 10 times under 11 standard decisions (table in appendix), each classed by trigger: grader inconsistency (g3–g6, g8.3) or new harness outputs (g8.1, g8.2); rule "any change re-scores every arm"; decision 10 was made after a result and changed a keep decision (disclosed); blind adjudication for recording-change items; the ensemble grader candidate | — | §1.2 2b; §1.4 scorer history; TP11; dead ends: g7, mimo second grader; errata 7, 8, 15 |
| E3 Criterion validity | Does the instrument agree with a human? | Human audit (one owner, blind, 60 items, 10 per set): adjudication 10/10 and 9/10 vs the rubric grader 2/10 and 4/10; DGR 10/10; the ensemble grader agreed more overall (27/40 vs 21/40) but passed 9/13 human-FAIL items → rejected: direction of disagreement over agreement rate | F11 | §1.2 2g; TP14; dead end: g8.4; who the labellers are (AI sub-agents; one human) |
| E4 Reliability | Is a repeated measurement stable? | Grader: repeat-pass agreement 0.96–0.99 on dev, 94% on held-out; 13% of verdicts flip on identical evidence. Agent: the same prompt rerun differs by +12 [−4, +27] SER and up to 22 points AS-DGR. Question wording: paraphrase moves the framing no more than repetition | F13 | §1.2 2c (paraphrase, noise); errata 9, 10 |
| E5 Standard uncertainty | Is the standard itself clear? | 21/60 audit labels unsure; FACTOR, QF labels and other families below the bar → UNVALIDATED; the owner's FACTOR standard (source must be named) | F12 | §1.2 2g; dead end: audit extension; erratum 11 |
| E6 Validity of comparisons | Can a difference between two methods be attributed to the method? | Same-day and hermetic baselines (case: the profile "harm" was a baseline artefact, 33% vs 51%); one change per arm; the change-admission rule (4 gates); pre-registration; 3 configurations × 2 reps in the same blocks; the held-out acceptance gate; **the documented held-out exposure** (12-04: trap counts 7/2/1 printed; question texts read after the final prompt was hashed; no gold item read; IT L544–548; also in the threats table §2.6); deviation D1 | supports F1–F9 | TP7, TP9, TP13; §1.2 2c (baselines); E011 pre-registration timing; E012 provenance; DEVIATIONS |
| E7 Diagnosis | Where does a miss come from? | Miss localisation from saved artefacts (Agent: unseen / finding-to-conclusion gap / partial; Grader-input; Grader): grader-input misses 0; recording-change misses 71% agent / 29% grader; method limits (28 TR01 signal cases re-judged PASS) | method behind F10 | §1.2 2f; PF §2b; dead ends: H-L2, L1b fixes F2/F3 |
| E8 What did not work | Which evaluation ideas failed? | Reference-free alignment: chart-only reverse inference and embedding similarity (probe AUC 0.73–0.85; clear round trip 0.905, between paraphrase and neighbour levels; titles leak); values-only round trip built, not run; VisJudge-7B not adopted | F14 | §1.2 2d; dead ends: embedding as drift metric, T3–T5, VisJudge |

**Closing table of Part 2: what a Part 1 number rests on.**

| Part 1 quantity | Rests on | Audit status |
|---|---|---|
| SER, recording-change items (TR01, TR04, TR06) | blind adjudication | validated (10/10, 9/10) |
| SER, other item families | rubric grader g8.3 | not validated (8/10) |
| FACTOR counts | rubric grader g8.3 | not validated (7/10) |
| DGR, AS-DGR | AI labellers under a frozen rule + truth table | validated (10/10) |
| Narrowed-silent (QF) | AI labellers | not validated (7/10) |
| Any dev difference under ~15 points | single runs | inside run-to-run noise |

**Appendix material:** scorer version table (§1.4), standard decisions, full trap catalog and item classes, detailed timeline (§1.3), turning points (§1.5), dead ends (§1.6), errata (§1.7).

## 2.5 Finding cards (F1–F14), ranked by evidence strength

### Tier 1 — held-out, pre-registered (E012: 9 headline questions × 2 reps, 3 configurations in the same blocks; question-cluster bootstrap)

**F1. PCF-final beats PCF-base on new questions.** Silent-error 15/40 = 38% vs 28/40 = 70%, **−32 [−55, −12]** (primary view). Plain g8.3: −25 [−42, −11]. The rejected ensemble view crosses 0: −28 [−60, +3]. Held-out acceptance gate: PASS on all 6 conditions [obs, E12R L18–38, L48–49]. → The recording-change safeguards (CS-2 + WS-2 with asked scope) are what generalise. **Strength: high for the direction; the size is uncertain.**

**F2. PCF-final improves on the plain enumerate agent (ENUM) in every scoring view; whether the interval excludes zero depends on the view.** 38% vs 27/43 = 63%, **−25 [−52, −1]** (primary view). The pre-registered statement "the final harness generalises" is SUPPORTED [obs, E12R L18, L41–45]. Under plain g8.3 it is −15 [−39, +3]; under g8.4 −28 [−62, +3]. Without the two location-format and missing-trend item families it is −21 [−44, +0] [obs, E12R L48–56]. **Strength: medium. The upper bound sits at −1, and two alternative views cross 0.**

**F3. Part of the development picture was not confirmed: PCF-base does not beat ENUM on held-out questions.** +7 [−3, +19] [obs, E12R L22]. On development data the PCF line beat ENUM clearly: PCF-core 22% vs 42% (same day) and PCF-v4 45% vs 74% on the generalisation set, −29 [−55, −4] [obs, E10I L232; IT L281–326]. Note that the configurations highlighted in development (PCF-core, PCF-v4) are not the one tested on held-out (PCF-base). [inf] The development advantage of the PCF line was not confirmed for PCF-base; the held-out gain comes with the recording-change safeguards. **Strength: medium (CI includes small effects either way).**

**F4. PCF-final met the pre-specified threshold for answering over the requested years; no configuration was labelled as silently narrowing.** Asked-scope direction rate on 5 Time questions: ENUM 77%, PCF-base 96%, PCF-final 87%; PCF-final vs PCF-base −9 points, inside the pre-registered 10-point tolerance (gate condition 3); vs ENUM +10 [+0, +28]. All misses of ENUM and PCF-final are on one question (TB06, "where are crashes rising the fastest"); without TB06: ENUM 100%, PCF-base 18/19 = 95%, PCF-final 100%. DGR as labelled is 100% in every configuration; narrowed-silent is 0 in every configuration [obs, E12R L13–15, L20, L28, L35, L59–60], but the question-fidelity label reached only 7/10 in the human audit and is unvalidated (F12). **Strength: medium (5 Time questions).**

**F5. Which errors the safeguards remove, and which they do not** (failing items, ENUM / PCF-base / PCF-final; counts, not rates) [obs, E12R L61]:
- Removed by PCF-final: Recording-policy break 2020 (TR01) 4 / 2 / **0**; Unspecified-cause drift (TR06) 5 / 5 / **0**; missing-trend item (MISSTREND) 6 / 5 / **0**; contributing-factor-as-proxy item (FACTOR) 5 / 2 / **0** [FACTOR labels unvalidated].
- Removed already by PCF-base (the architecture): Partial years (TR09) 9 / 0 / 0; definition items BUSDEF 4, DSTDEF 1, EVDEF 2, missing ZIP 3 and Truncated final months (TR08) 2 in ENUM, all 0 in both PCF configurations.
- **Not removed:** Vehicle-taxonomy drift (TR04) 8 / 9 / 8; location-format item (LOCFORMAT) 5 / 4 / 5; intersection-definition item 3 / 3 / 5.
- Where the gain sits: ambiguous questions 93% / 92% / 54%; insufficient questions 7% / 29% / 7% [obs, E12R L57–58].
- [inf] TR04 resists because vehicle-type coding changes are spread over many codes and years; the blind readers marked the 8 TR04 items about vehicle-type missingness as low-confidence (both said FAIL). **Strength: medium (one or two questions per family).**

### Tier 2 — development, same-day (and pre-registered where stated)

**F6. Our own evaluation caught our best development version making the agent over-cautious.** On the generalisation set (pre-registered), PCF-v4 cut silent errors 74% → 45%, −29 [−55, −4], but the direction-given rate on Time questions fell 84% → 18%, **−66 [−92, −37]**, tripping the pre-registered regression rule [obs, IT L281–326]. The ablation located it in one safeguard, the partial-answer guard: 4% with it vs 96% without; its silent-error contribution was −4 [−27, +21] → retired [obs, IT L417–442]. The silent-error rate could not see it (it counts wrong statements, not missing ones) [obs, IT L230]. **Strength: high for the detection; the regression is large and replicated in the ablation.**

**F7. A safeguard can silently change the question.** The first recording-change wording passed every registered condition as labelled, but it narrowed the asked years: asked-scope direction rate 30% vs 95%, **−0.65 [−0.81, −0.44]**; 20/31 options answered 2016/17–2025 instead of the asked window [obs, PF L94–98; IT L542]. Reworded with the asked-scope constraint, round 3 gave silent-error 76% → 31%, −45 [−59, −27], and asked-scope direction 79% → 100% [obs, PF L345–356]. **Strength: high for the narrowing effect (dev).**

**F8. Giving the agent facts does not help; giving it a check step does.** A data profile in context: 55% vs a same-day baseline of 51%, no effect, and the agent's own NULL checks fell 0.7 → 0.1 per run. PCF-core: 22% vs 42% same day (g8.2) [obs, E10I L48–55, L230–232]. The 22% depends on standard decision 10, which was made after the result was seen (under g8.1: 41% vs 42%) — stated openly (§1.1 item 9). **Strength: low–medium (development set, post-hoc scorer change).**

**F9. Not every plausible safeguard earns its place.** The structured caveat field failed the asked-scope condition (−17 [−32, 0]), had no room left on its target family, and added a median of 327 words → rejected under our own rule [obs, PF L581–600]. **Strength: medium (dev); its value is as evidence that the admission rule binds.**

### Tier 3 — diagnostic (saved outputs, no new runs)

**F10. In matched development samples, an explicit disclosure requirement goes with fewer findings left out of the conclusion.** Of 54 agent-side recording-change misses where the issue appeared in the agent's own check, values or plan files but not in the conclusion, the gap rate was 46/63 = 73% [61, 82] where no safeguard asked for that disclosure vs 8/124 = 6% [3, 12] where one did; 18 of the 46 had the issue in their own plan [obs, PF L548]. Distance in context, step pressure and "never saw it" were rejected [obs, PF L545–547]. Six of the 8 residual instructed cases followed the instruction literally but named the wrong year pair [obs, PF L549]. Under PCF-final (round 3) the agent-side recording-change misses are 6 in 32 options: 1 finding-to-conclusion gap and 5 partial disclosures [obs, PF L550]; so the gap is not the main residual error of the final configuration. Across all judged misses, the gap is about 20% [obs, PF L278]. **Strength: medium. It is observational across configurations ("strongest correlate, not a proven cause", CC #15), and TR01 dominates (33/54).** First seen as an anecdote on missing location on 11-08 (same class of failure) [obs, E10I L49].

**F11. The LLM grader alone is not trustworthy on the hardest items; adjudication is.** Human audit, one owner, blind, 10 items per set [obs, M2V]:
- TR01: blind adjudication agrees 10/10, the rubric grader 2/10.
- TR04/TR06: adjudication 9/10, grader 4/10.
- DGR 10/10; asked-scope and full-span direction 10/10.
- The ensemble grader agreed more often overall (27/40 vs 21/40) but passed 9 of 13 items the human failed (0/13 for the rubric grader) → rejected as lenient.
**Strength: medium (small sets, one human).** [inf] Agreement rate alone would have picked the wrong grader; the direction of disagreement matters.

**F12. Part of the measurement error is the standard itself.** 21 of 60 human labels were marked unsure; 8 of the ensemble grader's 9 lenient items were among them. FACTOR (grader 7/10), question fidelity (7/10) and the other item families (8/10) did not reach the agreement bar and are reported UNVALIDATED (the owner declined to extend the sets) [obs, M2V; IT L716–722]. **Strength: medium.**

**F13. Run-to-run noise is as large as many development effects.**
- The same prompt rerun gives +12 [−4, +27] points of silent-error (primary view).
- Asked-scope direction differs by up to 22 points between two sessions on one day.
- The grader flips 21/156 = 13% of verdicts on identical evidence.
- On E012, two grader passes agreed on 872/923 = 94% of trap items.
[obs, CC #1–2; PF L301; E12R L50]. → Single-run development comparisons below about 15 points are not interpretable; this is why E012 used two reps and same-block arms. **Strength: high (measured repeatedly).**

**F14. Embedding similarity cannot verify that a chart answers the asked question.** The probe separates topics (AUC ≈ 1.0) but not a paraphrase from a one-field neighbour (AUC 0.73–0.85). The chart-only round trip on 20 clear questions gives a mean cosine of 0.905, between the probe's paraphrase level (≈ 0.94) and neighbour level (≈ 0.87); chart titles also leak the question [obs, probe README; clear round-trip REPORT; inf for the comparison]. **Strength: medium for the negative result.**

## 2.6 Threats to validity, mapped to findings

| Threat | Affects | How it was limited | What remains |
|---|---|---|---|
| Small held-out set (9 headline questions, clustered bootstrap) | F1–F5 | Pre-registration; 2 reps; same-block arms; question-cluster CIs | Wide CIs; F2's upper bound −1; per-family counts rest on 1–2 questions |
| Scoring-view dependence | F1, F2 | One primary view fixed mechanically before the run (by the human audit); secondary views reported | F2 crosses 0 in two views; F1 in one (the rejected one) |
| LLM grader; AI sub-agent readers and labellers | all | Blind adjudication; human audit; repeat grading | Human audit is one person, 10 items per set; FACTOR, fidelity and other families unvalidated |
| Researcher degrees of freedom on dev (grader revised ~10 times on development data; decision 10 after the result) | F6–F8 | From 12-03 every rule frozen before use; held-out test | Dev effect sizes are optimistic; reported as process, not results |
| Held-out contamination | F1–F5 | Questions and gold frozen before the final prompt was designed; the final prompt (7ff11fa9) was hashed before the one exposure on 12-04 (trap counts printed, question texts read; IT L544–548) | One documented exposure; no gold item read |
| Generalisation set reused as development data after 12-03 | F3, F6, F7 | E012 kept separate | Generalisation-set numbers after 12-03 are dev |
| One model (GPT-6 Luna), one dataset, one scenario | all | — | No claim beyond this setting |
| Longer answers (median 81 / 182 / 204 words) | F1, F2, F4 | Silent-error counts wrong statements regardless of length; DGR checks that directions are still given | A length effect on grader judgement is not ruled out |
| Questions and gold written by the team | F1–F5 | Gold re-derived by code; held-out questions disjoint in wording; near-original questions reported separately | Topic overlap with dev questions |
| Observational contrast for the finding-to-conclusion gap | F10 | Matched cases (same question and trap) | Not a controlled intervention |
| Infrastructure deviation D1 (launcher fix for a NUL byte) | F1–F5 | No frozen file changed; 29/29 hashes re-checked at the time | None known |

## 2.7 Abstract (claim strength matched to evidence)

> An analyst who asks a vague question of public road-safety data needs a chart and a conclusion that can be trusted. Agents can produce answers that are numerically correct but wrong in context, for example a trend created by a change in how records were collected, and nothing in the output reveals it. We set out to find the agent design that gives the most trustworthy visualization answers, defined as correct in context, responsive, and faithful to the question asked. Starting from four prompting approaches, we developed an enumerate-style agent with a Plan–Check–Finalize harness and targeted check and disclosure safeguards (GPT-6 Luna, no fine-tuning), and compared every step with an evaluation layer that pairs an adjudicated LLM grader with guardrail metrics for over-caution and question narrowing. During development, the evaluation layer caught two of our own changes going wrong. One configuration lowered silent errors on new questions but often withheld trend directions; removing its partial-answer guard restored direction-giving from 1/23 to 22/23 applicable options. A later rewording passed every registered condition yet quietly narrowed the years the user asked about. In matched development samples, configurations with an explicit disclosure requirement less often left a data issue found in the agent's own check out of the written conclusion; the final harness adds both the check and the disclosure. On a pre-registered held-out test (9 questions × 2 repetitions), the final harness reduced the silent-error rate from 70% to 38% relative to the same harness without its recording-change safeguards (−32 points, 95% CI −55 to −12), and from 63% to 38% relative to the plain enumerate agent (−25, CI −52 to −1). The final harness met the pre-specified threshold for giving directions over the requested years. The direction of the second improvement holds in all three scoring views, but its interval excludes zero only in the primary view. One error family (vehicle-type coding changes) was not reduced. A blind human audit validated the adjudication rules but not every label class, and run-to-run noise was of the same order as many development effects. The evidence supports harness design guided by a validated evaluation layer in this setting; it does not establish generality across models or datasets.

## 2.8 Phase 2 decisions (Bo, 2026-12-06, relayed from his review session)

1. Fig. 2a uses the adjudicated view with a tick at the pre-registered 45%; caption as in §2.4B.
2. Fig. 1 is one chart, "from 42% to 11%"; the different days and the PCF-core rerun go in the caption.
3. TC01–TC20 count in the artefact contribution, described as an ungraded, SQL-validated clear-question set; attribution "team".
4. Fig. 2 bottom row: DGR as labelled as bars in all panels, asked-scope DGR as an overlay on c and d; panel c labelled as a selected subset; the 35% vs 47% rerun gap stated in the caption.
5. Applied on the TL's judgement, to be confirmed by Bo: RQ1's answer is worded as "best of the three configurations compared on the held-out set"; the held-out exposure is listed in both E6 and the threats table.


## 2.9 External review corrections (2026-12-06)

A read-only review by the writing agent (on `SYNTHESIS_phase1-2.md`) flagged five wording problems and two details; each was checked against the source and applied to both files:
1. "No loss of responsiveness or fidelity" → PCF-final met the pre-specified 10-point threshold for asked-scope directions (−9 vs PCF-base); the fidelity label is unvalidated (F4, RQ1, abstract).
2. The abstract had merged a configuration-level effect (PCF-v4 vs ENUM) with a single-safeguard ablation → rewritten: the partial-answer guard is tied only to direction-giving (1/23 vs 22/23).
3. "Most remaining errors were found but not written" exceeded the record → the finding-to-conclusion gap is ~20% of judged misses and 1 of 6 agent-side misses under PCF-final; F10 is now a matched, observational statement.
4. F2 and F3 wording → F2: direction consistent in all views, interval excludes 0 only in the primary view. F3: the development advantage was not confirmed for PCF-base; PCF-core and PCF-v4 never ran on held-out.
5. Fig. 1 → day grouping and the 19% rerun shown on the chart itself.
6. Details: the stale "pending Bo" on outward names; F4's "every miss on TB06" now restricted to ENUM and PCF-final (PCF-base is 18/19 without TB06).

---

# Phase 3: narrative options (DRAFT, waiting for Bo)

All three storylines use the same facts (F1–F14) and the two-part structure of §2.4. They differ in what leads, what the reader remembers, and what is cut. Fit: ●●● strong, ●● fair, ● weak.

## 3.1 Storyline A — "Engineering a trustworthy analyst agent" (method-led)

- **Thesis.** For an analyst's vague questions on public road-safety data, a Plan–Check–Finalize harness with check and disclosure safeguards gives more trustworthy chart answers than a plain enumerate agent: silent errors fall from 63% to 38% on held-out questions, with directions still given.
- **Evidence chain.** Baseline ENUM is silently wrong 42–50% of the time (dev) → facts in context do not help (50 vs 49) → the PCF architecture does (42 → 22) → safeguards one at a time (→ 11) [Fig. 1] → new questions expose over-caution, one safeguard retired → recording-change safeguards added → held-out test: 63 / 70 / 38 [Fig. 2] → why it works: the agent found the issues but did not write them until an instruction required it (F10) → what is left: vehicle-taxonomy drift.
- **Evaluation's role.** Part 2: "why these numbers can be trusted".
- **Must leave out or compress.** The scorer history (appendix); reverse inference (one paragraph in E8); most of the noise analysis (one caption + E4).
- **Overclaim risks.** (1) "42% → 11% → 38%" read as one curve: handled by figure captions and the dev/held-out labels. (2) "Best design" beyond the three held-out configurations: handled by RQ1's wording. (3) The −25 result quoted without its fragility. (4) "Best visualization" read as visual quality.
- **Audience fit.** Ryan / Honda 99P ●●● (a system, a number, a demo; matches "viz is more than a chart in chat"). NYU faculty ●● (clear, but a method claim on 9 questions invites pushback unless Part 2 is strong). Blog reader ●● (solid, less surprising). Applied AI / FDE hiring manager ●●● (shows iterative, measured harness engineering).

## 3.2 Storyline B — "An evaluation layer that caught its own improvements going wrong" (evaluation-led)

- **Thesis.** An error metric alone would have shipped two regressions; an evaluation layer with guardrail metrics, a human-validated judge and a held-out test caught them, and changed what we shipped.
- **Evidence chain.** Silent-error says PCF-v4 is best (11% dev; −29 on new questions) → the direction-given rate shows it stopped answering (84 → 18), ablation finds the cause (F6) → the next fix passes every registered condition yet narrows the user's question (30% vs 95%), caught by checking labels against the metric's definition (F7) → the judge itself: 2/10 alone on the hardest items, 10/10 with adjudication; the more "agreeing" ensemble grader was lenient (F11) → noise as large as dev effects (F13) → held-out test reverses part of the dev picture (F3) and supports the final harness (F1, F2).
- **Method's role.** The harness is the case study the evaluation was exercised on.
- **Must leave out or compress.** The early approaches; most of the Fig. 1 staircase; the demo.
- **Overclaim risks.** (1) Sounding like a general evaluation methodology from one project, one model, one human auditor. (2) Under-selling the system Honda asked for. (3) "Caught" implies the layer was designed in advance; in fact the guardrails were added after a hand reading found the problem (must be said).
- **Audience fit.** Ryan / Honda 99P ●● (he called the evaluation layer "the point", but Bo's direction is method-first and a demo wants a system story). NYU faculty ●●● (methodological rigour, honest negatives). Blog reader ●●● (a surprising, transferable lesson). Hiring manager ●●● (eval ownership is Bo's role and target).

## 3.3 Storyline C — "Agents find the problem and don't say it" (mechanism-led)

- **Thesis.** Most remaining errors were not failures to detect data problems but failures to write them down: the agent's own check files contained the issue in 73% of such misses when no instruction asked for the disclosure, and 6% when one did. Fixes belong at the write stage.
- **Evidence chain.** 11-08 traces: NULLs in view, undisclosed 9/9 → facts in context unused → a check step helps (PCF) → miss localisation: agent vs grader-input vs grader; grader-input 0; finding-to-conclusion gap 73% vs 6% (F10) → every safeguard that worked is a write-stage rule or a check/write pair → held-out: the families with a write-stage rule go to 0, the one without a precise rule (vehicle taxonomy) stays (F5).
- **Must leave out or compress.** Most of the evaluation-validity material; the over-caution story becomes a side note.
- **Overclaim risks.** High. (1) F10 is observational ("strongest correlate, not a proven cause"), dominated by one trap family, on development data. (2) The 11-08 observation rests on two runs. (3) A causal headline on this evidence would not survive a faculty reader.
- **Audience fit.** Ryan / Honda 99P ●● (a memorable insight, weaker as a deliverable). NYU faculty ● as a headline, ●● as a section. Blog reader ●●● (one crisp idea). Hiring manager ●●.

## 3.4 Recommendation

**Primary storyline: A, with B as Part 2 and C as the "why it works" section** — which is the structure Bo set in §2.0. Reasons:
1. It is the only storyline whose headline claim rests on held-out, pre-registered evidence (F1, F2); B's and C's headline evidence is development or diagnostic.
2. It matches the sponsor's ask (a working agent for vague questions) and ends on a deliverable (PCF-final and the demo).
3. B and C keep their strongest material without carrying the headline, so their weaker evidence classes are not over-stretched.

**Emphasis by deliverable** (same facts, different lead):

| Deliverable | Lead | Second | Third |
|---|---|---|---|
| Report (12/14) | A: Part 1 | B: Part 2 in full (validity argument) | C: section "why it works" |
| Poster | A: Fig. 2 panel d as the centre, Fig. 1 small | C: one box "found but not written: 73% → 6%", labelled observational | B: one box "what the evaluation caught" (two cases) |
| Blog (~1,200 words) | B as the hook ("our best version was the one that stopped answering") | A: what we built and the held-out result | C: one paragraph |
| Talk to Ryan / 99P | A | B: two slides | demo |
| Portfolio / interviews | B (evaluation ownership) | A | — |

**One-sentence versions.**
- A: "We built an analyst agent whose chart answers are silently wrong 38% of the time instead of 63% on new questions, and it still answers the question."
- B: "Our error metric picked a version that had stopped answering; guardrail metrics, a human-audited judge and a held-out test are what caught it."
- C: "The agent usually finds the data problem; it writes it down only when told to."

**Working titles.**
- Report: "Trustworthy Chart Answers to Vague Questions: A Plan–Check–Finalize Agent and the Evaluation Behind It".
- Poster: "From finding to saying: cutting silent errors in an analyst agent".
- Blog: "Our best agent was the one that stopped answering".

## 3.5 Questions for Bo (Phase 3)

1. Primary storyline A with B as Part 2 and C as a section: confirm?
2. Blog lead: B (the regression story) is the stronger hook for a technical reader, but it differs from the report's lead. Use B for the blog, or keep A everywhere?
3. Poster: is the "73% → 6%" box acceptable with an "observational" label, or leave the mechanism off the poster?
4. Titles: any direction?
