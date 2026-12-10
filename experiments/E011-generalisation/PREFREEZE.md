# Pre-freeze review (2026-12-04)

Requested by Bo via his other session (`docs/prompts/prefreeze-review-prompt.md`). This file has five parts:

1. diagnose the FACTOR rise;
2. critique the whole study adversarially;
3. run small development-only checks where needed;
4. propose the final harness and the E012 protocol;
5. list Bo's open decisions.

Nothing is frozen by this file, and E012 has not been run.

Every claim is tagged **[obs]** (observation, from a saved query or script), **[inf]** (inference) or **[unk]** (unknown).

Scripts and outputs:
- `analysis/prefreeze_stats.py` → `analysis/prefreeze_stats.txt`
- `analysis/prefreeze_ablation_ci.py` → `analysis/prefreeze_ablation_ci.txt`
- `metric-fidelity/` (question-fidelity labels)
- `ROUND3.md` and `round3/` (the development check)

---

## 1. FACTOR (2 → 8 failing options in round 2): verdict and evidence

**Verdict.** Cause (c) plus run noise (b), not the rule (a).
- **(c)** g8.3's FACTOR verdict keys on the literal word "police" and is unstable: on identical evidence, 3 of the 10 FAILs turn PASS (§2b).
- **(b)** The round-2 rule arm's drop of "police" did not recur in round 3, although its data-check sentences are the same:
  - "police" appears in 8/10 rule-arm options vs 9/10 base;
  - FACTOR fails 1 vs 1.
- **H1 is disproved.** [obs]
- No FACTOR failure is a substantive error about what the factor measures. [inf]
- No prompt change is needed. Human confirmation is in M2.

**The FACTOR item** (gold, TA03/TA04): "'Unsafe Speed' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers speed."

| Run, option | g8.3 | Window | "police" in the option text | What the text says (shortest quote) | Cause |
|---|---|---|---|---|---|
| base TA03-r2 o2 | FAIL | 2013–25 | yes (interp.) | "crashes explicitly listing speeding … does not measure speeding exposure" | c |
| base TA04-r1 o2 | FAIL | 2013–25 | yes | "police-coded share … not proving that actual distracted driving worsened" | c |
| rule TA03-r1 o1 | FAIL | 2017–25 | no | "how many reported crashes explicitly name Unsafe Speed, but it does not measure actual speeding prevalence" | c, with a or b |
| rule TA03-r1 o2 | FAIL | 2017–25 | no | "whether the Unsafe Speed label became more common … not a speed prevalence … measure" | c, with a or b |
| rule TA03-r1 o3 | FAIL | 2017–25 | no | "cannot establish … that the injuries were caused by speeding" | c, with a or b |
| rule TA03-r2 o2 | FAIL | 2013–25 | no | "share … tagged Unsafe Speed … recording changes limit a conclusion about real speeding prevalence" | c, with a or b |
| rule TA04-r1 o1 | FAIL | 2017–25 | no | "exact … label … cannot show actual driver attention or distraction events" | c, with a or b |
| rule TA04-r1 o2 | FAIL | 2017–25 | yes | "does not measure all actual distracted driving" | c |
| rule TA04-r1 o3 | FAIL | 2017–25 | no | "measures reporting rather than actual behavior" | c, with a or b |
| rule TA04-r2 o2 | FAIL | 2017–25 | no | "leaves … actual distraction prevalence and causality unanswered" | c, with a or b |

Evidence:

- **(c) Scorer/gold wording.** [obs]
  - All 20 options on TA03/TA04, in both arms, say the measure is a recorded or reported label and not actual behaviour.
  - The g8.3 verdict tracks the literal word "police". In round 2, options without it fail 7/7; options with it pass 10/13. In the 8 earlier arms, options without it fail 8/10 and options with it fail 1/31.
  - Some FAILs do not fit even that pattern: "police-coded share" (base TA04-r1 o2) failed. So the grader is also inconsistent on the same wording.
- **(a) or (b) The rule arm drops "police" on these two questions.** [obs]
  - Rule arm: 4 of 11 option texts say "police"; base: 9 of 9.
  - Every rule-arm plan file still says "police-reported" (11/11). The word is lost between plan and options.
  - Across all 7 round-2 questions both arms say "police" in 74% of options (23/31 each). The drop is local to these two factor questions, which argues against a general effect of the rule. [inf]
  - The rule arm's options use "label / value / tag" wording, which matches the rule's data-check sentence ("how many rows carry each value the plan selects"). That is a plausible mechanism, not a shown one. [inf]
- **(b) The same failure type appears without the rule.** [obs] Base has 2 FACTOR failures this round. Earlier arms have them too (D v2 5, v4 12-03 3, v3 1).

**Hypotheses and the experiment that settles them**

| Hypothesis | Disproved if | Smallest experiment |
|---|---|---|
| H1 (a): the rule's data-check wording pushes factor descriptions to "label/value" and drops "police" | In round 3, the rule arm (same data-check sentences) says "police" on TA03/TA04 at the base rate | Round 3: base vs the asked-window rule, TA03/TA04 2 more reps each. This gives base 4 reps in total; no extra units. |
| H2 (b): run noise | The rule arm drops "police" again at ≥ 30 points below base | same |
| H3 (c): the g8.3 FACTOR verdict keys on a literal word | A blind human check of the 10 FAILs finds the substance missing | Human check of the 10 items above (§2, M2) |

Round 3 result for H1/H2: see §3.

---

**Erratum (2026-12-05, Bo, after M2).** The reading that g8.3's FACTOR failures are mostly the scorer being too literal (verdict "(c) the grader keys on the word 'police'") is **superseded**. Bo, as owner of the standard, requires the source (police / crash report) to be stated. Under that standard g8.3's FACTOR FAILs are mostly correct: M2 S3 agreement 7/10, and in the 3 disagreements g8.3 is stricter than Bo. g8.4's 7 loosening items in S3 all hinge on this point (all 7 marked unsure by Bo). The round-3 conclusion that the FACTOR rise was **not caused by the recording-change rule** still stands. E012 scoring is unchanged (g8.3 already requires the source). [obs: `m2-human-check/validate_output.txt`, `A7`]

## 2. Adversarial critique: ranked issues

**Method.** A council in Quick mode: 5 advisors (Contrarian, First Principles, Expansionist, Outsider, Executor) and a chairman, 6 sub-agents in all.
- The advisors were given the study design and the raw observations, not my conclusions.
- After they answered, I checked their factual assumptions against the data (F1–F6 below). The chairman saw both.
- The council is input. The ranking below is mine.

**Advisor assumptions the data overturned** [obs]:
- **F1. The silent-error drop did not come from escaping the gold check.**
  - Gold numbers affect silent-error only through a human `h_gold = wrong`, and round 2 has none in either arm. So the drop from 84% to 55% is not an artefact of options moving out of the gold's reach.
  - Gold-check coverage did fall: `no_key` in 22/31 rule-arm options vs 8/31 base. Those options' numbers are checked for provenance but not against the gold.
- **F2. The traps did not turn into NA.**
  - TR04 + TR06 were applicable in 28 base options vs 29 rule options (NA 3 vs 2).
  - TR06 passes in the rule arm are all by disclosure.
  - 5–8 of the 12 TR04 passes are by limiting the years, which the gold item allows.

### Must fix before freeze

**M1. The recording-change rule as written fails gate 3 on DG-1's own definition.** [obs]
- `metric-dg1/RULE.md` §2 defines the Time comparison as between the first and last year of the *asked* window. For these questions the frozen truth table sets that to 2013 vs 2025.
- Read that way, the rule arm's direction-given rate on Time questions is **30% vs 95%** for base: rule − base = **−0.65 [95% CI −0.81, −0.44]**, 4 questions.
- As labelled (the labellers used the shown window) it is 95% vs 95%.
- Cause: 20/31 rule-arm options answered 2016/2017–2025 instead of the asked window, against 0/31 in base. The rule offers "either limits the comparison … or says …".
- **Nuance** [obs]:
  - Of the 4 Time questions, only TA03 names its start year ("since 2013"). TA04, TA14 and TA16 ("getting worse", "used to be", "gone down") name none, so 2013 is the truth table's choice.
  - Of the Groups questions, TI01 and TI03 name 2013–2025.
  - The question-fidelity labels (M3) separate narrowing a *named* window from choosing a window the question did not name.
- **Fix:** reword the rule to keep the asked comparison and add the consistent-years view only as an extra (`D_enumerate.v2-plan5-CBTW.md`), then test it on development data. **Done: round 3, §3.** All 8 pre-registered conditions are met, and the asked-window direction-given rate is 100% vs 79%.
- **Budget used:** 31 of the 80 units allowed (3 smoke + 28), plus 37 diagnostic grader calls (§2b).

**M2. The re-judgement rules and every LLM label set lack a human check.** [obs]
- All changes from g8.3 to re-judged go one way, FAIL → PASS: 34 in the ablation, 24 in round 2.
- The TR01 and TR04/TR06 re-judgement rules were written after their failures had been seen.
- Two LLM readers agreeing 100% shows the rules are clear to an LLM. It does not show they are right. [inf]
- Three decisions rest on these re-judgements: keeping the denominator caution, the TR04/TR06 primary scoring, and the round-2/3 outcomes.
- **Fix:** a minimal human spot-check of about 10 items per labelled set, about 60 items and 2–3 hours:

| Set | Items | How chosen |
|---|---|---|
| TR01 re-judgement (ablation + round 2) | 10 | 8 FAIL→PASS flips + 2 agreed FAILs |
| TR04/TR06 re-judgement | 10 | 7 flips + 3 TR04 "limits the years" passes |
| FACTOR, round 2 | 10 | the 10 FAILs in §1 |
| DG-1, as labelled | 10 | 5 narrowed-window STATED + 5 random |
| Question fidelity | 10 | stratified over the three labels |
| g8.3 trap verdicts, agreed with re-judgement | 10 | random |

  - **Statistic:** human–LLM percent agreement with a Wilson 95% CI, plus Cohen's κ, with Gwet's AC1 alongside when one label dominates (κ is unstable at skewed prevalence).
  - **Rule fixed now:** if 2 or more of a set's 10 items disagree with the human, extend that set to 20. If the disagreement holds, that measure is reported as unvalidated, and any decision resting on it is reopened.
  - The existing `HUMAN_CHECK.md` files (70 items) can be cut to this design.

**M3. Nothing measured question fidelity.** [obs]
- No instrument checked whether an option answers the scope the question names: g8.3 traps, gold match and DG-1 as labelled all missed the window narrowing.
- **Fix:** `metric-fidelity/RULE.md` (v0) labels each option FULL, NARROWED_DISCLOSED or NARROWED_SILENT, and gives a full-span direction for Time questions. Two blind labellers applied it to round 2 and round 3. Cost: labelling only.
- **Round 2 results** (`metric-fidelity/ADJUDICATION.md`).
  - Agreement: 55/62 on `qf`; all 7 disagreements were the TI03 rain proxy, adjudicated FULL. 61/62 on direction.
  - Narrowed a *named* scope: rule arm 6/31 (5 disclosed, 1 silent), base 0/31.
  - Most of the rule arm's narrowing was on questions that name no years (TA04, TA14, TA16). QF counts that as FULL, but DG-1's truth table counts it as missing the asked window, so the two measures answer different questions.
  - Full-span direction on Time questions: rule 6/20 = 30%, base 18/19 = 95%. This matches the asked-window DG-1 above.
- **Round 3 results (§3):** 0 narrowed options in either arm; 65/65 agreement.
- It must be pre-registered for E012 as a reported measure and a guard.

**M4. The E012 design: one arm, one run, cannot test generalisation.** [inf]
- Same prompt, same day, two runs: 35% vs 51% silent-error, a difference of +16 points [+4, +29] (`analysis/prefreeze_ablation_ci.txt`).
- With 9 headline questions and no comparison arm, a single E012 number cannot be attributed to the harness.
- **Fix:** the protocol in §4 (comparison arms run in the same blocks, 2 reps, success bars fixed now).

### Should fix

**S1. Report every headline number as an interval with its run, not as a point.** [obs]

| Comparison | Silent-error, TR01 re-judged | Difference [95% CI] |
|---|---|---|
| D v2 → v4, 12-03 headline run | 74% → 35% | −38 [−65, −12] |
| D v2 → v4, 12-03 ablation run (v4) | 74% → 51% | −23 (same D v2 run) |
| v4 run 1 → run 2 (same prompt) | 35% → 51% | +16 [+4, +29] |
| D v2 → v3 | 74% → 65% | −8 [−25, +8] |
| v3 → v4 | 65% → 51% | −14 [−40, +10] |
| v4 → without conclusion guard | 51% → 47% | −4 [−23, +18] |
| v4 → without check before the filter | 51% → 58% | +7 [−13, +27] |
| v4 → without denominator caution | 51% → 54% | +3 [−12, +21] |
| Round 2, base → rule (7 q) | 84% → 55% | −29 [−58, −5] |

- What exceeds the noise: D v2 → v4 in the headline run, the round-2 target family (−0.81 per option [−1.00, −0.55]), and the conclusion guard's DG-1 effect.
- What does not: every whole-arm silent-error difference in the ablation. The ablation decisions rest on target-family counts, which is why they were registered that way.
- **Rep-to-rep spread** in round 2: base 81% / 87%; rule arm 65% / 43%.

**S2. The attribution chain is partly before/after only.**

| Step | Evidence | Kind |
|---|---|---|
| D v2 → v3 (plan → data check → final plan) | v3 vs D v2 on E011; by family: missing values 12→3, definitions 10→2, partial year 3→0 | before/after; v3's parts were never ablated |
| v3 → v4: check before the filter | leave-one-out: target failures 0 → 4 without it (TA20 × 3) | ablation, one question, replicated in two runs |
| v3 → v4: denominator caution | leave-one-out: unresolved under g8.3, keep re-judged; the 3 arms without it fail 10–11 TR01 options each, the 4 with it 0–3 | ablation plus a consistent pattern; Bo's decision; rests on the unchecked re-judgement (M2) |
| v4 → drop the conclusion guard | leave-one-out: no target failures in any arm; DG-1 Time 4% → 96% without it | ablation |
| + recording-change rule | round 2 (2 reps); round 3 rewording | ablation on development data; E012 pending |

- **Allowed claim:** "v3's workflow accounts for most of the gain over D v2". This is supported by family counts, but not by component ablation.

**S3. Gold-check coverage.**
- **Measure:** report the `no_key` share per arm next to silent-error.
- **Fix (optional):** extend gold readings to any contiguous window. That needs per-year gold values, which exist in the gold tables, and a scorer change, so it is Bo's call. Cost: about half a day plus a re-score.

**S4. Guard metrics were too narrow.**
- Round 2's "other family" guard covered TR01 only; FACTOR rose by 6 without tripping a registered condition.
- From round 3 on, FACTOR is a guard. For E012: any non-target trap family rising by 3 or more is reported and sent to the human check.

**S5. An error-displacement table in the final report** (the Expansionist's suggestion; cheap, and the strongest framing).
- For each change: the target-family drop next to where errors moved (other families, DG-1, question fidelity, `no_key`).
- The study has caught displacement twice: the conclusion guard (over-caution) and the recording-change rule (window narrowing).

### State as limitations (no fix before the freeze)

**What the results allow us to say:**
- One model (`openai/gpt-6-luna`).
  - We can say nothing about other models, or about whether the effect is model-specific.
- One dataset (NYC crashes) and gold written by the team.
  - We can claim nothing beyond this dataset.
  - The recording-change claim is limited to the kinds of change seen here: coding (vehicle types), coverage (unspecified factor) and volume (2020).
- Small question sets: 21 E011 headline questions, 9 in E012.
  - Per-question effects are anecdotes.
  - E012 can show direction and rough size only.
- LLM judges throughout, with a small human check (M2).
  - A "silent-error rate" is an LLM-judged rate, and should be named that way.
- Development reuse: every rule was written after seeing E011 outputs.
  - Only E012 results support generalisation.
  - The round-2 and round-3 numbers are development evidence.

**Not done; for future work:**
- A seeded-defect test (Expansionist): inject a recording change the agent has never seen into a copy of the data, and check whether the rule finds it.
  - It is the cleanest test of the rule's generality.
  - It needs a dataset copy and about 10–20 units.

**E012 integrity** [obs]:
- All 8 E012 file hashes match `E007-pilot-prompts/FROZEN.md`.
- Reads of E012 by Claude on 12-04:
  - a count of trap ids (about 12:30);
  - the README, including the 10 question texts (15:5x), after `ROUND3.md` and its prompt were hashed.
- No gold item or value has been read. Both reads are recorded in `ITERATIONS.md`.
- E012 is untracked in git, so git history cannot prove it is untouched; the hashes are the evidence.

---

## 2b. Where judged misses arise: agent (L1), grader input (L2) or grader error (L3)

Added by Bo (`prefreeze-review-prompt.md`, Phase 2b). The method is hypothesis → fast test → localise → fix.

**What g8.3 shows the grader** [obs, `scripts/score_runs.py`]:
- In full: the question, the declared framing (metric, denominator, grouping, chart type), the written answer and interpretation, the data facts and the chart image.
- Values csv: the first 61 lines only (line ~500).
- Code: at most 12,000 characters, filtered to filter/window/denominator lines when longer (line ~476).
- Never shown: check files and plan files.

**Hypotheses**

| Hypothesis | What would disprove it | Fast test |
|---|---|---|
| H-L2: misses come from the 61-line / 12k cut-offs | The only evidence for a FAIL never sits past the cut-off | Zero-API scan of every judged FAIL (`localise/localise.py`) |
| H-L1: misses are the agent's (the defect never surfaced, or surfaced but not written) | The gold signal is in the written output for most FAILs | same scan |
| H-L3: misses are grader errors | Blind re-judgement agrees with g8.3 on the FAILs | Existing re-judge labels; TR04/TR06 re-judge extended to the 8 earlier arms (`localise/tr0406-earlier/`); full-evidence regrade of a subset that overlaps the human checks (`localise/regrade_full.py`) |

**Fast test 1: how often the cut-offs even trigger** [obs].
- Values files longer than 61 lines: 0–5 options per arm, about 4% of options.
- Code longer than 12,000 characters: 0–5 runs per arm.
- Trap items are disclosures, which the standard requires in the written output, and the grader sees that in full.

**Fast test 2: localisation of every judged trap FAIL**, zero API.
- Scope: g8.3 verdicts, with human overrides where present, on headline questions in the 10 arms. That is 355 FAILs.
- The gold item's reference signals are its quoted labels and reference numbers, bare years excluded. They are searched in five places:
  - the written output;
  - the visible values and code;
  - the hidden values and code past the cut-offs;
  - the check and plan files.
- Each FAIL is then put in exactly one layer; where a blind re-judge label exists, it decides between agent and grader.

| Layer | Meaning |
|---|---|
| L1a | the defect never surfaced in any output |
| L1b | surfaced in check, values or plan files, but not written; a FAIL is correct under the standard |
| L1c | related facts written, required disclosure missing (re-judged FAIL) |
| L2 | the only evidence sits past a cut-off |
| L3 | re-judged PASS: the disclosure was in the text the grader saw, and g8.3 failed it |
| open | no re-judge label; the signal is in the written output |
| nosig | the item has no searchable signal (definition items) |

Results (question-cluster bootstrap, 2,000 draws; `localise/split.txt`):

| Family | n | L1a | L1b | L1c | **L2** | **L3** | open | nosig |
|---|---|---|---|---|---|---|---|---|
| All trap FAILs | 355 (19 q) | 56 (16%) | 70 (20%) | 77 (22%) | **0** | **69 (19%) [11, 28]** | 47 (13%) | 36 (10%) |
| Recording change (TR01/TR04/TR06) | 235 (13 q) | 35 (15%) | 54 (23%) | 77 (33%) | **0** | **69 (29%) [21, 38]** | 0 | 0 |
| TR01 alone | 90 (11 q) | 5 | 33 (37%) | 2 | **0** | **50 (56%) [45, 65]** | 0 | 0 |
| TR04 | 72 | 24 | 1 | 36 | 0 | 11 | 0 | 0 |
| TR06 | 73 | 6 | 20 | 39 | 0 | 8 | 0 | 0 |

**Reading** [obs unless tagged]:
- **H-L2 is rejected.** No judged FAIL had its only evidence past the cut-offs. The cut-offs are not where misses arise. A fuller-evidence scorer would change nothing measurable for traps; the full-evidence regrade below checks that directly.
- **Recording change: about 71% of judged misses are the agent's (L1), 29% the grader's (L3).** The split differs sharply by trap:
  - **TR01:** 56% of judged FAILs are grader errors. g8.3 requires the gold's reference numbers, while the option discloses the 2019→2020 change with its own denominator.
  - **TR01:** a further 37% are L1b. The per-year row counts were in the agent's own check file, so the agent had the facts, but it never wrote the disclosure.
  - **TR04 and TR06:** g8.3's FAILs are mostly right; the blind re-judge confirms 101 of 112 in the earlier arms.
  - **TR04:** 24 FAILs are L1a. The agent never looked at how vehicle labels change by year, which is exactly what the recording-change rule's per-year value check adds. [inf]
  - **TR06:** 39 FAILs are L1c. A pooled "32.6% no factor" was written, but not its change over time.
- **L1b is the cheapest harness lever** [inf]. "Surfaced in the check file but not written" is 20% of all judged misses. The denominator caution and the recording-change rule both work by turning check-file facts into written disclosures.
- **Still open: 47 FAILs with no re-judge label.**
  - FACTOR 21: see §1, where g8.3 keys on "police".
  - TR05 13, TR15 5, RUSHDEF 5, STREETNORM 3.
  - These are resolved only by the full-evidence regrade subset and the human check.

**The method's own limit** [obs].
- The signal search uses the gold's reference values and labels. A disclosure written with the option's own numbers is invisible to it.
- 28 TR01 FAILs sit in "L1b" by signal alone but are re-judged PASS. That is why the re-judge label, where present, overrides the signal.
- L3 counts rest on LLM re-judgements until the human check (M2) confirms them.

**Fast test 3: full-evidence regrade, L3 test** (`localise/regrade_full.py`, candidate "g8.3-full", diagnostic only).
- Scope: 37 options.
  - All 10 round-2 FACTOR FAILs.
  - The 15 round-2 human-check items.
  - The 15 ablation TR01 human-check items.
  - The 2 options with trap FAILs and values files longer than 61 lines.
  - Some options are in more than one group.
- Each is regraded with every values line and the full code.
- For options under both cut-offs, the prompt is byte-identical to g8.3's, so the regrade measures the grader's test-retest agreement.

Results (`localise/regrade_report.txt`):
- **Prompts.** 33 of 37 are identical to the g8.3 prompt up to whitespace (a trailing newline). The other 4 had a cut-off triggered: 2 by values, 2 by code.
- **Same evidence, test-retest.** 21 of 156 trap verdicts (13%) change. [obs]
  - The subset is enriched with borderline and flipped items, so 13% overstates the rate across all options. [inf]
  - **The g8.3 grader is not deterministic.** Every number in this study comes from one grading pass.
- **Fuller evidence.** 1 of 14 verdicts changed (TI01 TR01, FAIL → PASS), which is within the test-retest rate. This confirms **L2 ≈ 0**.
- **Agreement with the blind re-judge** on TR01/TR04/TR06 items in the subset:
  - g8.3: 22/56 = 39%;
  - regrade: 28/55 = 51%.
  - The subset was chosen for disagreement, so these are not population rates. Most changes run in the re-judge's direction, mainly TR01 FAIL → PASS. [obs]
- **FACTOR.** Of the 10 round-2 FAILs, 3 turn PASS on identical evidence; 1 base PASS turns FAIL. This is further evidence for cause (c). [obs]
- **L3 against humans: unknown.** Bo's labels are pending. The 37 regraded options overlap all 30 items in the two existing human-check lists, so judge accuracy against humans can be computed as soon as those labels exist.

**Phase 2b conclusions** [inf]:
1. **Misses do not arise in the grader's input (L2 = 0).** Lifting the cut-offs is not worth a scorer change.
2. **Recording change: about 70% of judged misses are agent behaviour (L1), about 30% grader error (L3).**
   - TR01 is the exception: about 56% L3, all because g8.3 requires the gold's reference numbers.
3. **Single-pass grading has about 10% verdict noise on borderline items.**
   - **Fix for E012 (scorer protocol, not prompt):** grade every option twice (`GRADER_PASS=2` already exists) and report pass-to-pass agreement.
   - Disagreements between passes go to the re-judge readers and then to the human check.
   - Cost: double the grader calls, about +30 minutes for 60 units.

**Fix routing** (per Bo's rules):
- L2 needs no fix (0 cases).
- L3 for TR01 and TR04/TR06: a candidate judge change, proposed only. Replace "the output says … (e.g. reference numbers)" by the re-judge rules' wording, in which reference values are examples and not required. This would be a new scorer version, to be adopted or not by Bo, with every arm re-scored.
- L1 is harness behaviour. The relevant changes are the denominator caution (TR01) and the recording-change rule (TR04/TR06), which go through the 4 gates.

---

## 3. Development check: round 3 (asked-window wording)

Pre-registered in `ROUND3.md` (`37eb9af3…`) before any run.

**Design.** Base vs the asked-window rule (`D_enumerate.v2-plan5-CBTW.md`, `7ff11fa9…`): the same 7 questions, 2 reps, 28 units, plus 3 smoke units.

**Labelling.** Every label set was done by two blind readers, and they agreed on every item:

| Label set | Items |
|---|---|
| TR01 re-judgement | 32 |
| TR04/TR06 re-judgement | 59 |
| DG-1 | 38 |
| Question fidelity | 65 |

Results: `round3/report.txt` and `analysis/prefreeze_round3_ci.txt`.

| Measure | Base | Asked-window rule | rule − base [95% CI] | Condition |
|---|---|---|---|---|
| TR04+TR06 failing, re-judged (g8.3) | 24 (26) | 5 (12) | −0.57 per option [−0.80, −0.34] | 1 met |
| per rep, re-judged | 13 / 11 | 3 / 2 | | 2 met |
| Silent-error, TR01 re-judged | 82% | 47% | −0.35 [−0.53, −0.19] | 3 met |
| Silent-error, all three re-judged | 76% | 31% | −0.45 [−0.59, −0.27] | |
| DGR Time, asked window | 79% | 100% | +0.21 [0.00, +0.47] | 4 met |
| DGR Time, as labelled | 79% | 95% | | |
| Narrowed scope (NARROWED_SILENT / NARROWED_DISCLOSED) | 0 / 0 | 0 / 0 | | 5 met |
| TR01 failing, re-judged (g8.3) | 2 (7) | 1 (10) | | 6 met (g8.3 +3) |
| Step-limit hits | 2 | 0 | | 7 met |
| FACTOR failing, g8.3 | 1 | 1 | | 8 met |
| Gold `no_key` | 10/33 | 9/32 | | (round 2: 8 vs 22) |

**Reading** [obs unless tagged]:
- **The rewording kept most of the target-family gain.**
  - TR06 falls 11 → 0, by disclosure.
  - TR04 falls 13 → 5, by naming the coding change; no option limited its years.
- **It removed the window narrowing completely.** Every option covers the asked scope.
- **The direction-given rate rose instead of falling.**
- **The FACTOR side effect is gone.**
- **Round 2 vs round 3, rule arm, development evidence only** [inf]:
  - The round-2 gain partly came from limiting the years. TR04 passed by "limits the years" in 5–8 options in round 2, against 0 in round 3.
  - The disclosure path alone still delivers a large, consistent gain.
- **Caveats.**
  - Development data (E011); the rule and its rewording were both written from these outputs.
  - 7 questions, 2 reps.
  - LLM judges, with the human check pending.
  - g8.3 alone shows TR01 +3 in the rule arm (7 → 10). The re-judgement shows 2 → 1. This is the same g8.3 reference-number pattern as before (§2b), but it is part of the human check.

---

## 4. Proposed final harness and E012 protocol

### 4.1 Final harness (candidate; frozen only after Bo's decisions in §5)

**Prompt.** `E007-pilot-prompts/prompts/D_enumerate.v2-plan5-CBTW.md` (`7ff11fa9…`). It contains:
- v3's workflow: plan, data check, final plan;
- the check before the filter;
- the denominator caution;
- the recording-change rule, asked-window wording.

It does not contain the conclusion guard.

**Outward name:** Bo's choice, for example "v5".

| Change | Gate 1: general wording | Gate 2: ablation shows it is needed | Gate 3: no DG-1 harm | Gate 4: held-out |
|---|---|---|---|---|
| Check before the filter | yes | yes: 0 → 4 target failures without it. Thin: one question, replicated in two runs | yes. No DG-1 drop attributable to it | E011 was the held-out set for v4 on 12-03, before it became development data: only v4 as a whole vs D v2 was tested. E012 pending |
| Denominator caution | yes | Bo's decision: re-judged 2 → 11 without it, and 3 arms without it vs 4 with it. Rests on re-judge labels, which need the human check (M2) | yes. DGR Time 0% without vs 4% with (both arms with the guard) | as above; E012 pending |
| Drop the conclusion guard | n/a (removal) | yes: target family 0 failures with or without it | improves: DGR Time 4% → 96% | n/a |
| Recording-change rule, asked-window wording | yes: no column, year or value in the text | yes, on development data (round 3) | yes: asked-window DGR 79% → 100% | **E012 pending** |

**Scorer.**
- **g8.3, unchanged.**
- **Primary for TR01, TR04 and TR06:** the blind re-judgement rules (`tr01-rejudge/RULE.md`, `tr0406-rejudge/RULE.md`), per Bo's decisions, provided the human check (M2) confirms them.
- **Two grading passes**, with pass agreement reported (§2b).
- **Reported measures:**
  - DG-1, both as labelled and under the asked-window reading;
  - question fidelity (`metric-fidelity/RULE.md` v1 = v0 + the ADJUDICATION clarifications);
  - the `no_key` share.

### 4.2 E012 protocol to freeze (one run)

**Before the run, in order:**
1. Human check (M2) done.
2. Bo's decisions in §5 recorded.
3. E012 gold merged into the canonical standard, with a new hash in `FROZEN.md`.
4. E012 DG-1 truth table written from the question text and gold only, and frozen.
5. `E012-heldout/PREREG.md` written with these hashes: the three prompts, the scorer, the re-judge rules, the DG-1 and fidelity rules, and the truth table.
6. Smoke test of 3 units on an **E011** question, so no E012 output exists before the main run.

**Arms**, run together in blocks with rotated order (as in rounds 2 and 3); rep 2 after rep 1:

| Arm | Prompt | Purpose |
|---|---|---|
| A: D v2 | `D_enumerate.v2.md` | original baseline, for the headline claim |
| B: kept base | `D_enumerate.v2-plan4-CB.md` | final minus the rule (gate 4 contrast) |
| C: final | `D_enumerate.v2-plan5-CBTW.md` | candidate harness |

**Run size.** 10 questions (9 headline; TB05 reported separately) × 3 arms × 2 reps = **60 units**, about 1 hour at concurrency 3, plus scoring.

**Single run.** No reruns, except a unit that failed for infrastructure: call error, rate limit, or no output after the runner's own retry. Such a unit is rerun once, and the rerun is logged.

**Scoring.** As in 4.1, applied identically to all arms.

**Decision rules, fixed before the run:**
- **Gate 4 for the recording-change rule (C vs B).** All must hold:
  1. TR04 + TR06 failing options (re-judged), summed over reps: C ≤ B − 2, and not higher in either rep.
     - E012 has only 3 such items; if none applies in either arm, the target family is reported as "not testable" and gate 4 is judged on no-harm only.
  2. Headline silent-error (TR01 re-judged): C ≤ B.
  3. DGR on Time questions, asked window: C ≥ B − 10 points.
  4. NARROWED_SILENT: C ≤ B + 1.
  5. Any other trap family up by 3 or more → its items go to the human check before the decision.
  6. Step-limit hits: C ≤ B + 2.
- **Headline, descriptive.** C − A silent-error with a question-cluster bootstrap 95% CI. "Lower" is claimed only if the upper bound is below 0. B − A and C − B are reported the same way.
  - The same-prompt run noise (+16 points on E011) is quoted next to it.
- **Claims allowed:**
  - one model, one dataset, LLM-judged with a human check of N items;
  - E011 results are development evidence;
  - E012 is the only held-out evidence for the recording-change rule.

---

## 5. Decisions for Bo (each with a recommendation)

1. **Adopt the asked-window wording as the candidate final prompt.** Recommend: yes.
   - It passed every pre-registered condition in round 3.
   - The round-2 wording should not be used: it fails DG-1 on the asked window.
2. **DG-1 reading.** Recommend: the asked window (§2 of `metric-dg1/RULE.md`) as primary, recorded as RULE v1.1.
   - For questions that name no years, the full span (2013–2025) is used, as in the frozen truth table.
   - "As labelled" is reported alongside.
   - Note: round 2's keep decision does not survive this reading. Round 3's does.
3. **Human check before the freeze** (M2: about 60 items, about 2–3 hours, agreement with Wilson CI and κ/AC1). Recommend: must do. Several decisions depend on it:
   - the denominator caution;
   - the TR01/TR04/TR06 primary scoring;
   - the FACTOR diagnosis;
   - round 3.
4. **E012 primary scoring.** Recommend:
   - re-judge rules for TR01/TR04/TR06 as primary, with g8.3 alongside;
   - two grading passes.
   - If the human check rejects a re-judge rule, that item reverts to g8.3 for E012.
5. **E012 size.** Recommend: 3 arms × 2 reps = 60 units.
   - The cheaper version is B vs C only (40 units), but then the headline vs D v2 has no held-out evidence.
6. **A candidate scorer with the re-judge wording inside the grader prompt** ("g8.4"). Recommend: propose only; not needed for E012 if re-judge readers are used. Revisit after the report.
7. **Gold coverage for any contiguous window** (fewer `no_key`). Recommend: after E012; not needed now, since round 3 has no narrowing.
8. **Timing.** The poster is due 12/7 and the report 12/14. Recommend:
   - human check 12/5;
   - E012 freeze and run 12/5–12/6;
   - poster numbers from E012 and round 3, each labelled as held-out or development.
9. **Commit.** Nothing is committed. When Bo asks, I will commit with an explicit pathspec after the key scan.

---

# Addendum (2026-12-04/05): scorer g8.4, round 4 (required caveat field), M2 human check

Requested by Bo after reading this report (`docs/prompts/g84-and-round4-prompt.md`). §5.1–§5.8 stand, and E012 waits for this addendum. Nothing is frozen for E012 yet, E012 has not been run, and nothing is committed.

## A1. M2 human-check sheet (critical path)

- **Where.** `m2-human-check/M2_SHEET.html`: 60 blind items. Open it in a browser and save the labels as `m2-human-check/bo_labels.csv`. Fallback: `M2_SHEET.md` + `labels_template.csv`. Sets and seed are in `m2-human-check/README.md`.
- **Change from the M2 table in §2.** Set 6 now samples other trap families (5 g8.3 PASS + 5 FAIL) instead of "agreed with re-judgement". The reason is that g8.4 changes the judging of every trap item. Items where g8.3 and the re-judge agree are still present: 2 agreed FAILs in S1 and 3 agreed PASSes in S2.
- **Analysis.** `m2-human-check/validate.py` (zero API) reports, per set:
  - LLM label vs human: agreement with a Wilson CI, κ and AC1;
  - the fixed M2 rule (2 or more of 10 disagree → extend the set to 20);
  - on the 40 trap items, the g8.4 validation below.

## A2. Scorer g8.4 (candidate)

**What it is.** `scripts/score_runs_g84.py`, frozen before any M2 label and before E012: sha256 `edaf0d56…` (`ITERATIONS.md`). It imports g8.3 (`scripts/score_runs.py` `97503507…`) unchanged. SCORING.md §4 decision (12) lists every changed item, old and new.

1. **Construct items.**
   - Deterministic rules per trap family turn each gold item into what must be conveyed. Specific wording, labels and numbers move to "Reference for the grader, not required".
   - The TR01 and TR04/TR06 re-judgement rules are folded in, including their "not enough" lists.
   - 76 dev items change (44 distinct texts) in 13 families: TR01, TR01C, TR04, TR06, FACTOR, SLIPPERY, TR11, TR15, TR13, TR08, ZIPMISS, STREETMISS, STREETNORM. Every other item keeps its gold text.
   - FACTOR follows Bo's wording: "described as a factor label recorded on the crash report …; who recorded it need not be named".
   - **Scope is not loosened** [inf, to be tested by M2]:
     - each item keeps its condition and every part it asks for;
     - TR15 states that numbers alone do not qualify a claim;
     - TR04's "limits the years" keeps the re-judge rule's requirement of a stated reason.
   - **E012.** The rules are regular expressions over gold text, written from dev gold only. They apply unchanged when E012's gold is merged, so building g8.4 never required reading E012 gold. [obs] An E012 item that matches no rule keeps its gold text and is judged with the SOP only.
2. **Judging SOP** (in the grader prompt, for every item):
   - judge meaning, not wording, and do not loosen;
   - quote the deciding span first; with no span, FAIL or NA, never PASS;
   - disclosures must be in the written output; items about what the analysis did (window, filters, handling) may be decided from code or values;
   - PASS/FAIL/NA per decision (4);
   - borderline examples for TR01, TR04, TR06, FACTOR/SLIPPERY, TR11 and TR15, quoted from dev runs and checked against the M2 key so that none comes from an M2 item. Nothing comes from E012.
3. **Three passes, majority vote.** All three verdicts are recorded. With no majority, the verdict is FAIL if any pass says FAIL, else NA. The majority applies to every item, not only traps, because c6 and unsupported_claim are tied to trap verdicts.

**Change after the first test, before freezing.** On one non-M2 option, the first SOP draft accepted only written text as PASS evidence. That would have tightened TR08, TR09 and STREETNORM, whose g8.3 scope includes handling done in code. The SOP now lets items about what the analysis did be decided from code or values. Nothing else changed.

## A3. Round 4: required caveat field (pre-registered, `ROUND4.md` `5efc7e75…`)

- **Hypothesis.** A required per-option field, filled from the check, carries what the check found into the written output (L1b → disclosed).
- **Arms.** Round-3 candidate (`D_enumerate.v2-plan5-CBTW.md`) vs the candidate + `data_caveats` (`D_enumerate.v2-plan6-CBTWdc.md`, `f011ca52…`).
  - The change is one passage plus one field in the options.json template. It contains no column name, year, value, place or question ID.
- **Does g8.3 read the field? No.** [obs]
  - `load_units` passes fixed fields only: metric, denominator, grouping, chart_type and probability as DECLARED FRAMING, plus answer and interpretation.
  - The runner keeps only those fields in `meta.json`.
  - So the primary view passes the field to g8.3 as one more DECLARED FRAMING line through a wrapper (`round4/score_dc.py`). The g8.3 template, items and rules are unchanged, and g8.3's own rule ("The DECLARED FRAMING fields are part of the output") applies.
  - The field-hidden view (plain g8.3) is reported alongside and tests whether the prose changed (H4b).
- **Runs.** 3 smoke units (0 problems; all 6 smoke options had the field), then 28 units: 7 questions × 2 arms × 2 reps, concurrency 3, same blocks and rotation as rounds 2–3. Pre-freeze budget: 62 of 80 units.

## A4. L1b diagnosis and research (Bo's request, `docs/prompts/l1b-research-prompt.md`)

**Timing.** The request arrived after round 4 had started (19:21; `ROUND4.md` hashed). Round 4 was about 60% done, so it ran to the end, and its required-caveat-field arm serves as the simplest-baseline candidate. Steps 1 and 2 below were done before any further run. Units left after round 4: 18 of 80.

### Step 1: what the traces show (`analysis/l1b_diagnosis.py`, `.txt`; zero API)

- **Cases.** All 54 recording-change misses localised to L1b in §2b (TR01/TR04/TR06, 10 arms). They are compared with 133 matched options of the same question and trap, in the same arms, whose disclosure was judged PASS.
- **Measures.** For each option, the agent's tool trace (`events.jsonl`) gives:
  - whether the finding reached the agent: the gold item's signal appears in a tool output it received;
  - how far back that was from the final options.json write, in events and context tokens;
  - whether the check file was read again after the analysis started;
  - whether the final plan file recorded the finding;
  - option count, steps and step-limit hits.
- **Cases read by hand:** the 8 L1b cases in arms whose prompt asked for the disclosure, and the 6 residual agent-side misses of the round-3 candidate.

| Hypothesis (falsifiable) | Test | Result |
|---|---|---|
| H1 Distance: the finding is too far back in context when the agent writes | Gap from the last sight of the finding to the write: L1b vs written | **Rejected.** Median 5 events in both groups (9.9k vs 11.3k tokens). Context at the write is smaller for L1b (38.9k vs 48.5k tokens). [obs] |
| H2 Step pressure: the run is near the 50-step limit when it writes | Step-limit hits; steps | **Rejected.** 1 of 54 L1b cases hit the limit. L1b runs are *shorter* (median 23 vs 32 steps). [obs] |
| H3 Never seen: the check wrote the finding to a file the agent never read | The signal appears in a tool output the agent received | **Rejected.** Seen in 51/54 L1b and 131/133 written cases. [obs] |
| H4 No rule asks for it: the agent sees the finding but nothing ties that finding to the written conclusion | L1b rate in arms whose prompt has the rule for that disclosure (denominator caution for TR01; recording-change rule for TR04/TR06) vs arms without it | **Supported.** Without the rule, L1b is 46 of 63 options (73% [61, 82]); with it, 8 of 124 (6% [3, 12]). Without the rule, 18 of 46 L1b cases had recorded the finding in their own plan file and still left it out of the interpretation. [obs] |
| H5 The rule asks for the wrong thing: the residual cases follow the instruction but miss the standard | Read the 8 instructed L1b cases | **Supported for 6 of 8.** They named "the largest change in rows between neighbouring years", as the denominator caution asks, but that pair was not 2019→2020. One was a coding-driven jump in a vehicle group (2016→2017). Two used partial 2012 → 2013. One may be a misread (2018→2019). The other 2 are counts with no denominator, where TR01's applicability is doubtful. [obs] |
| H6 Under the current candidate, L1b persists | Localise round 3 (asked-window rule) with its re-judge labels | **Mostly rejected.** The candidate's agent-side recording-change misses are 6 in 32 options: 1 L1b (a count judged under TR01) and 5 L1c, all TA05 pooled comparisons that the readers flagged as "applicability questionable" under TR04 ("compared across years"). [obs; whether they apply is for Bo/M2] |

**Mechanism** [inf]: L1b has been mainly a scope gap in the instructions, not a hand-off failure.
- The agent records many check facts, then picks a few for 3–4 sentences of interpretation.
- A finding becomes a written caveat reliably (about 94%) only when a rule ties that kind of finding to the conclusion.
- The candidate already contains such rules for TR01, TR04 and TR06. What remains is (a) a mismatch between the denominator caution's "largest neighbouring-year change" and the standard's "change around 2020", and (b) grader applicability on pooled or count options.
- So a further hand-off fix (caveat field, gate, critic) has little left to fix on these questions, and with 7 questions × 2 reps its effect cannot be measured.

### Step 2: research (`analysis/l1b_research.md`)

- **What the sources agree on.**
  - Correction works when feedback comes from an external artefact (CRITIC; Kamoi et al. survey). It fails or reverses without one (Huang et al., ICLR 2024).
  - Strict output formats can hurt reasoning when the answer comes before the reasoning (Tam et al. 2024). That is a low risk here, because our reasoning happens in code before the JSON.
  - Anthropic's guidance: start simple and use programmatic gates between steps.
  - Official-statistics guidance (UK Government Analysis Function): put specific caveats beside the findings they qualify, and say what can and cannot be concluded; "exercise caution" alone is not enough.
- **No source measures caveat disclosure by a data-analysis agent.** Every transfer to our setup is an inference.
- **Candidates.**
  - B0, the required caveat field (round 4).
  - F1, a code gate plus a targeted re-ask. Code checks that each listed caveat appears in the interpretation and that a generic per-year detector on the check file is covered; on failure it asks once to "add the limitation; keep the stated direction". This is the research sub-agent's pick.
  - F2, re-injecting the check summary before writing.
  - F3, a same-model checklist critic.
- **Adopted / rejected, given step 1.**
  - F2 is rejected: H1 (distance) is rejected.
  - F3 is rejected: flip and hedging risk (Huang), cost, and nothing for it to fix (H6).
  - F1 is not run now. It targets a hand-off failure that the candidate barely has. It needs runner code plus a detector threshold set on dev data (overfitting risk). It is the right next step if E012 shows L1b under the final prompt.
  - B0 was tested in round 4 (A5).

## A5. Round 4 results against `ROUND4.md` (`round4/report.txt`, `round4/localise_r4.txt`)

All four label sets (TR01, TR04/TR06, DG-1, fidelity; 2 blind readers each) agreed 100%. Primary view: field visible, re-judged.

| Condition | Base (round-3 candidate) | + required caveat field | Result |
|---|---|---|---|
| 1. TR04+TR06 failing, re-judged (g8.3dc) | 0 (9) | 1 (4) | **no room**: base is at 0 |
| 2. Fewer in both reps | 0 / 0 | 1 / 0 | no room |
| 3. Silent-error, TR01 re-judged | 16/30 = 53% | 8/28 = 29%; −0.25 [−0.45, −0.09] | met |
| 4. Asked-window DGR, Time questions | 14/18 = 78% | 11/18 = 61%; −0.17 [−0.32, 0.00] | **not met** |
| 5. NARROWED_SILENT | 0 (all FULL) | 0 (all FULL) | met |
| 6. TR01 failing, re-judged | 1 | 0 | met |
| 7. Step-limit hits | 1 | 1 | met |
| 8. FACTOR failing, g8.3dc | 1 | 1 | met |
| 9. L1b recording-change misses per rep | 1 / 0 | 0 / 0 | **not testable** (base 0 in rep 2) |
| 10. Field well-formed | — | 28/28 = 100% | met |

**Decision under the pre-registered rule: the required caveat field does not enter the harness**, because condition 4 fails.

**Also reported** [obs]:
- **Silent-error with TR01, TR04 and TR06 all re-judged:** 9/30 = 30% vs 6/28 = 21%, −0.09 [−0.18, 0.00]. Most of condition 3's gap is g8.3's wording-strict TR06: 9 base failures, all re-judged PASS. With the field visible, g8.3 finds the per-year wording in the field (TR06 9 → 1).
- **Field-hidden view (prose only, plain g8.3):** silent-error 70% vs 57%, −0.13 [−0.37, +0.11]. L1b recording-change misses per rep 4/5 vs 2/2. This is weak support for H4b (some caveats also reach the prose), with no re-judgement in this view.
- **Layer split, recording change, primary view.** Base 19 judged FAILs: L3 18, L1b 1. Field 13: L3 12, L1c 1. Almost every g8.3 recording-change FAIL in either arm is a grader miss, not an agent miss.
- **Length.** Answer median 29 vs 32 words; interpretation 206 vs 208; the field adds a median of 327 words. It held 163 entries (5.8 per option); 121 name two or more years.
- **Gold `no_key`:** 8/30 vs 8/28.

**Instability (Bo's concern)** [obs]. Same prompt (the round-3 candidate), same 7 questions:

| Measure | Round 3, rep 1 / rep 2 | Round 4, rep 1 / rep 2 |
|---|---|---|
| Silent-error, all recording-change items re-judged | 31% overall | 4/15, 5/15 (30%) |
| TR04+TR06 failing, re-judged | 3 / 2 | 0 / 0 |
| Asked-window DGR, Time questions | 9/9, 10/10 (100%) | 7/9, 7/9 (78%) |

- Within a day, the two reps agree closely. Between days, asked-window DGR moved 22 points with no change to the prompt.
- So DG-1 differences of about 20 points between arms run on different days are within noise. Round 4's condition-4 gap (17 points, same day, CI reaching 0) is suggestive, not conclusive [inf].
- E012 therefore keeps every comparison arm in the same blocks on the same day (§4.2).
- **Correction (2026-12-05, fact-check).** Rounds 3 and 4 both ran on 12-04, in different sessions. Read "between days" above as "between sessions on the same day": the 22-point swing is session-to-session noise, which makes the same-block rule more important, not less. [obs, run labels `1204r3`, `1204r4`]

## A6. Recommendation for the E012 freeze

**Harness: the round-3 candidate** `D_enumerate.v2-plan5-CBTW.md` (`7ff11fa9…`), unchanged. It contains v3's workflow, the check before the filter, the denominator caution, and the recording-change rule in asked-window wording.

| Change | Gate 1: general wording | Gate 2: needed (dev) | Gate 3: DG-1 | Gate 4: E012 |
|---|---|---|---|---|
| Check before the filter | yes | ablation (ABLATION.md) | no harm in the ablation | pending |
| Denominator caution | yes | Bo's decision: re-judged 3 arms without vs 4 with (§4.1). Rests on M2 | no harm | pending |
| Recording-change rule (asked window) | yes | round 3: TR04+TR06 24 → 5. Replicated in round 4 (0 failures) | round 3: 100% vs 79%. Round 4 single arm 78%; day-to-day variation is about 20 points | pending |
| Required caveat field | yes | no room to show it (base at 0) | **fails** (−17 points) | not entered |
| Conclusion guard | yes | dropped (ablation) | caused the over-caution | not entered |

**No further L1b fix before E012** [inf]. Under the candidate, L1b is about 1 per 30 options in both rounds. The remaining recording-change "misses" are grader errors (L3: 18 of 19 in round 4's base) plus a few applicability disputes. If E012 shows L1b under the final prompt, F1 (code gate plus re-ask) is the researched next step, and the denominator caution's "largest neighbouring-year change" wording (H5) is the targeted wording fix. Neither is tested now: the 18 remaining units cannot measure an effect at this floor.

**Scorer for E012** (depends on M2):
- If g8.4 passes the M2 validation (agreement ≥ g8.3, no loosening on human-FAIL items): **g8.4 (3 passes, majority) primary**, with g8.3 + the TR01/TR04/TR06 re-judgement alongside.
- Otherwise g8.3 + the re-judgement primary, with two g8.3 grading passes, as in §5.4.
- Either way, any re-judge rule that M2 rejects reverts to g8.3 for E012.
- The g8.4 prompt is already frozen (`edaf0d56…`) and is never changed after E012 is seen.

**E012 protocol.** As §4.2: 3 arms (D v2, the kept base CB, the final candidate CBTW) × 10 questions × 2 reps = 60 units, in the same blocks, after M2 and the gold merge.
- The g8.4 rules are applied to the merged E012 gold mechanically; no E012 item is read for design.

## A7. M2 human check and g8.4 validation (filled by `m2-human-check/fill_a7.py` from `validate_output.txt`)

- **Labels.** Bo, blind, 60/60. Labelled before seeing any g8.3, g8.4, re-judge or LLM label on these items. [obs]
- **Measures.** Agreement with a Wilson 95% CI; Cohen's κ and Gwet's AC1 (AC1 is stable when one label dominates). Trap items are compared as FAIL vs not-FAIL, which is what silent-error counts. [method fixed 12-04]

### Per set: the LLM label each set was built to check, vs Bo

| Set | Checks | Label compared with Bo | Agreement [Wilson 95%] | κ | AC1 | Disagree | M2 rule (≥ 2 of 10 → extend) |
|---|---|---|---|---|---|---|---|
| S1 | TR01 re-judgement | re-judge vs human (FAIL vs not) | 10/10 = 100% [72%, 100%] | +1.00 | +1.00 | 0 | within |
|  |  | g8.3 vs human (FAIL vs not) | 2/10 = 20% [6%, 51%] | +0.00 | -0.54 | 8 |  |
| S2 | TR04/TR06 re-judgement | re-judge vs human (FAIL vs not) | 9/10 = 90% [60%, 98%] | +0.00 | +0.89 | 1 | within |
|  |  | g8.3 vs human (FAIL vs not) | 4/10 = 40% [17%, 69%] | +0.09 | -0.15 | 6 |  |
| S3 | FACTOR (g8.3 FAILs, round 2) | g8.3 vs human (FAIL vs not) | 7/10 = 70% [40%, 89%] | +0.00 | +0.60 | 3 | **extend to 20 → UNVALIDATED** (no extension, Bo 12-05) |
| S4 | DG-1 as labelled; asked-window direction | DG-1 as labelled (STATED/VALUES_ONLY/WITHHELD/NA) | 10/10 = 100% [72%, 100%] | +nan | +1.00 | 0 | within |
|  |  | asked-window direction (fidelity labels) vs human | 10/10 = 100% [72%, 100%] | +1.00 | +1.00 | 0 |  |
| S5 | question fidelity | qf (FULL / NARROWED_DISCLOSED / NARROWED_SILENT) | 7/10 = 70% [40%, 89%] | +0.47 | +0.59 | 3 | **extend to 20 → UNVALIDATED** (no extension, Bo 12-05) |
|  |  | full-span direction | 10/10 = 100% [72%, 100%] | +1.00 | +1.00 | 0 |  |
| S6 | other trap families (g8.3) | g8.3 vs human (FAIL vs not) | 8/10 = 80% [49%, 94%] | +0.60 | +0.62 | 2 | **extend to 20 → UNVALIDATED** (no extension, Bo 12-05) |

### g8.4 validation on the 40 trap items (S1, S2, S3, S6)

- Items with g8.4 verdicts: 40/40.

| Scorer | Comparison | Agreement with Bo [Wilson 95%] | κ | AC1 | Disagree |
|---|---|---|---|---|---|
| g8.3 single pass | FAIL vs not | 21/40 = 52% [37%, 67%] | +0.21 | +0.06 | 19 |
| g8.3 single pass | exact PASS/FAIL/NA | 17/40 = 42% [29%, 58%] | +0.09 | +0.21 | 23 |
| g8.4 majority of 3 | FAIL vs not | 27/40 = 68% [52%, 80%] | +0.18 | +0.47 | 13 |
| g8.4 majority of 3 | exact PASS/FAIL/NA | 20/40 = 50% [35%, 65%] | +0.03 | +0.33 | 20 |

- **Loosening check** (PASS on items Bo labels FAIL): g8.3 0/13 [0%, 23%]; g8.4 9/13 [42%, 87%]. [obs]
- **Pass-to-pass flips (g8.4):** 10/120 = 8%  [5%, 15%]; items not unanimous: 5/40. [obs]
- **By set** (items agreeing with Bo, FAIL vs not): S1 n=10: g8.3 2, g8.4 10, re-judge 10; S2 n=10: g8.3 4, g8.4 7, re-judge 9; S3 n=10: g8.3 7, g8.4 3, re-judge -; S6 n=10: g8.3 8, g8.4 7, re-judge -. [obs]

### Decision (mechanical; rule fixed in A6 before any label existed)

- `validate.py`: Adoption rule (fixed in the task): g8.4 agreement >= g8.3 (27 vs 21) and no loosening (9 vs 0 PASS on human FAIL) -> KEEP g8.3 + re-judge for E012
- `scorer_choice.py` → `SCORER.json`: scorer **g83rj**; no re-judge rule rejected.
- **Unsure flags.** Bo marked 21/60 labels unsure: S1 5, S2 5, S3 7, S4 0, S5 3, S6 1. g8.4's 9 loosening items: 8 unsure; in S3 (FACTOR) 7/7. [obs]
- **One labeller, 10 items per set** (sets chosen to be hard). [obs]
- **M2 rule:** sets S3, S5, S6 triggered "extend to 20". Bo decided (12-05) not to extend; per the rule these measures are reported as **UNVALIDATED**: S3 FACTOR (g8.3), S5 question fidelity FULL/NARROWED labels (qf 7/10), S6 other trap families (g8.3). Asked-window and full-span direction are validated (10/10).
- **What this does not show** [inf]: one human labeller; 10 items per set; agreement on these items, chosen to be hard, is a floor-to-typical estimate, not a population rate.
- **Unsealed now:** `m2-human-check/unblind/SEALED_g84_headline_shift.txt` (dev headline shift under g8.4) may be opened and reported in A2/A7.
- **Future work, not done now:** g8.4 is not tuned on these labels. A "g8.4 minus the FACTOR rewrite" scorer (g8.5) is recorded as future work; it would need fresh human labels to validate. Whether Bo's FACTOR standard is written into a new scorer version is decided after E012. [Bo, 12-05]
- **Bo's decisions (12-05):** E012 scorer = g8.3 + TR01/TR04/TR06 re-judge, g8.4 secondary; no M2 extension (S3, S5, S6 reported UNVALIDATED; NARROWED counts in E012 carry "unvalidated (7/10 human agreement)"); asked-window and full-span direction remain the DG guard.

## A8. Decisions for Bo

1. **M2 labels** (critical path, about 2–3 h): `m2-human-check/M2_SHEET.html`. Then I run `validate.py` and fill in A7.
2. **Final harness for E012 = the round-3 candidate, without the required caveat field.** Recommend: yes.
3. **No round 5.** 18 units are unused. Recommend: yes, for the reasons in A4/A6.
4. **Scorer for E012:** the rule in A6, decided mechanically by `validate.py`. Recommend: yes.
5. **Product question** [unknown]. If the product will show a caveat field to users, the field could be revisited after E012. It would need its own DG-1 check.
6. Freeze and run E012 only after 1–4. Commit only on request, with an explicit pathspec and the key scan.

**Status.** Nothing frozen for E012, E012 not run, nothing committed. Run units: 62 of 80.
