# Second-pass verification: every experiment design, method, algorithm and model, and where the deliverables cover it (2026-12-06)

Read-only. No deliverable was edited. This file complements `COVERAGE_PHASE1_2026-12-06.md` (story and causal links) and `REVIEW_COVERAGE_2026-12-06.md` (reverse inference and rephrasing text).

**Deliverables checked**

| Code | File |
|---|---|
| R4 | `report.tex` (4 pages, 05:02) |
| RX | extended report source: `main.tex` + `appendix.tex` (04:16) |
| P | `poster.tex` (05:06) |
| B | `blog.md` (05:08) |

**Depth marks**

| Mark | Meaning |
|---|---|
| — | absent |
| ○ | named only |
| ◐ | result without method or cause |
| ● | method + result + why |

Every fact below was re-read in the primary file named in its row.

## 0. Consistency defects found in this pass (fix regardless of coverage decisions)

| # | Severity | Where | Defect | Record | Fix |
|---|---|---|---|---|---|
| D1 | **High (method misdescribed)** | R4 §4, RX §4, B, P ⑥ | The three-pass ensemble grader is described as "a majority vote across three rubric-grader passes". It was more than that. g8.4 also **rewrote 76 development items (44 distinct texts, 13 families) into "what must be conveyed"** and added a **judging procedure** (quote the deciding span; no span means no PASS). The majority rule is: with no majority, FAIL if any pass says FAIL, else NA. The leniency the audit found may come from the rewritten items, not from voting: 8 of the 9 lenient items were among the labels the auditor marked unsure. | `E011-generalisation/PREFREEZE.md` L494–512; SYNTHESIS F12 | Describe it as "a revised grader that restated each reference item as what the answer must convey, added a judging procedure and took a majority of three passes". Poster: "Revised grader (3 passes)". |
| D2 | Medium | R4 §4, RX §4 | Blind adjudication is described as "two blinded Claude readers". Missing: each reader saw only the item file and the rule; **disagreements were settled against the written rule by the managing session (a third reader if unsure)**; each rule was hash-frozen before use. | `E011-generalisation/tr01-rejudge/RULE.md` L46–48; `E012-heldout/pipeline/READERS.md` L3–5 | Add one clause in RX; R4 optional. |
| D3 | Medium (reproducibility) | R4, RX | The Claude model behind the adjudicators and the direction and scope labellers is never named. **No version is recorded** in the experiment files I searched. | grep over `E011-generalisation`, `E012-heldout` | Bo: name the model if known, otherwise say "Claude sub-agents (model version not logged)". |
| D4 | Medium | R4 vs RX | Different titles and author order. R4: "Silent Errors in LLM-Generated Crash Charts", Bo first. RX: "Checking What a Crash Chart Can Support", Chloe first. | — | Pick one. |
| D5 | Low | R4, RX, B | The generalisation-set test of PCF-v4 (74% → 45%; direction 84% → 18%) was **pre-registered**, and its direction-given rule was frozen before labels. None of the deliverables say so. | `E011-generalisation/PREREG.md`; metric-dg1 `RULE.md` (frozen); SYNTHESIS F6 | Add "pre-registered". |
| D6 | Low | RX §3 | The held-out acceptance gate (PCF-final vs PCF-base) has six conditions; RX states two of them (direction tolerance; other families +3). Missing: TR04 + TR06 failures C ≤ B − 2 (met through contributing-factor failures, 5 → 0); silent narrowing C ≤ B + 1; step-limit hits C ≤ B + 2. | `E012-heldout/PREREG.md` L49–56; ITERATIONS L746 | Optional: list them in an appendix. |
| D7 | Low | RX | Human-audit statistics. PREFREEZE planned agreement with Wilson 95% CIs, Cohen's κ and Gwet's AC1. RX gives raw x/10 only. | `PREFREEZE.md` L642–663 | Optional: report the Wilson CIs, or state that counts are raw. |

Previously reported and still open: reverse inference, embedding and rephrasing are absent (`REVIEW_COVERAGE` §1–2). The poster ⑥ denominator mismatch is now part of D1's fix.

## 1. Question sets (every set ever used)

| Set | Size | How built | Used for | R4 | RX | P | B |
|---|---|---|---|---|---|---|---|
| Screening questions (E002 Q01–Q08; E006 P1–P10) | 8; 10 | Team-written | Decision-rubric baseline; runtime and model screen | — | — | — | — |
| E004 multi-model baseline | 8 questions × 3 models | Team-written | First evidence of silent, confident errors | — | — | — | — |
| Development set (pilot) | 6: 3 clear, 2 ambiguous, 1 insufficient | Team-written; gold series re-derived in SQL (16 series) | Approaches A–D; harness development | ◐ ("six pilot questions") | ● (Table 1 note) | — | ○ |
| Rephrased development set | 6 × 3 phrasings (original, casual, formal) | Team-written | Paraphrase robustness | — | — | — | — |
| One-field neighbours | 19 (each changes one field) | Drafted by Claude; teammate check pending | Embedding probe hard negatives | — | — | — | — |
| Generalisation set | 21 in the headline (TA01–TA20, TI01–TI05) | Team-written, pre-registered | First test on new questions (PCF-v4), then reused for development | ◐ | ◐ | — | ◐ |
| Selected 7-question subset | 7 of the generalisation set | Selected for earlier recording-change failures | Rounds 2–4 | ◐ | ● | — | ● |
| Clear-question set | 20 (TC01–TC20) | SQL-validated answerability; no pitfall items; not graded | Chart-only reverse inference | — | — | — | — |
| Held-out set | 10 = 7 ambiguous + 3 insufficient; 1 near-original analysed separately | Team-written; questions frozen 12-03; reference items predate the final prompt | Pre-registered final comparison | ● | ● (Appendix C) | ● | ● |

**"Changing the question" covers three different designs.** The deliverables mention only the last:
1. **Rephrasing the same question**, to test robustness to wording;
2. **Swapping one field**, to test whether a metric can detect a near-miss question;
3. **Moving to new questions**: development → generalisation → held-out.

## 2. Experiment and method inventory

### 2a. Preliminary stage (September → 10-23)

| Study | Design | Algorithm / statistic | Models / tools | Result | R4 | RX | P | B |
|---|---|---|---|---|---|---|---|---|
| Data audit (E001, R001) | Data card; pitfall verification; independent re-check | DuckDB SQL over the frozen snapshot (2,269,187 rows) | DuckDB, Python | 17 pitfalls catalogued | ○ (snapshot) | ● (catalog, Appendix B) | — | ○ |
| Baseline-subject check (E000) | Codex as subject | — | Codex | Rejected: global instructions leaked | — | — | — | — |
| Runtime smoke test and multi-model baseline (E003, E004) | Free OpenCode models; 8 questions × 3 models | Manual reading against pitfalls | OpenCode Zen free models: nemotron-3-ultra-free, big-pickle, mimo-v2.6-flash-free | E003: 0/4 pitfalls flagged. E004: inconsistent and slow. nemotron proceeded with one reading on 3/7 and made misleading claims; mimo timed out on 4/8; big-pickle imported unsourced numbers | — | — | — | — |
| Chart-reading check (E005) | Can the model read chart images? | — | mimo and others | Only mimo read images | — | — | — | — |
| Runtime and model screen (E006) | Tool-less call vs bounded agent run | — | OpenCode | Bounded run, 15 steps / 600 s | — | — | — | — |
| Approach pilot and model contrast (E007, E008) | Plain / critique-and-revise / self-check / enumerate on 6 pilot questions; mimo vs Luna | 8 binary criteria (0–12 rubric retired); completion; gold match | mimo-v2.6-flash, GPT-6 Luna | mimo A 5/6, B 5/6, C 2/6; Luna 6/6; same framing failures across approaches | ◐ | ◐ | — | ● |
| Enumerate study (E009) | Enumerate v1 (k = 3) → free k + interpretation field (= ENUM) | Verbalized Sampling style: options with model-assigned probabilities | GPT-6 Luna | Accepted; free k: no silent-error change (15/54 vs 15/42) | ◐ | ◐ (VS cited) | — | ○ |
| Instrument design study (10-21) | Number-derivability oracle; claim judge | Oracle: is each number derivable from the data? Claim judge: TPR/TNR on AI labels | Luna | Oracle 0 true positives / 307 numbers → dropped; claim judge TPR 4/7, TNR 25/25 → aid only; checking moved to claims | — | — | — | — |
| Chart-judging model considered | VisJudge-7B | — | VisJudge-7B | Ranker only; not adopted | — | — | — | — |

### 2b. Line 1: harness development

| Study | Design | Algorithm / statistic | Models / tools | R4 | RX | P | B |
|---|---|---|---|---|---|---|---|
| Data-profile injection (11-08) | Profile in context vs same-day baseline | Silent-error rate; count of the agent's own missing-value queries | Luna, OpenCode, 50 steps | — | ◐ | — | — |
| Coverage slot / notes (11-08) | 4 arms | Silent-error rate (revealed grader decision 9) | same | — | — | — | — |
| PCF prototype → PCF-core (11-08 → 11-13) | Plan → Check → Finalize; v1 leaked an outcome value | Same-day comparison, 6 questions × 3 repeats | same | ● | ● | ○ | ● |
| Bundled PCF-v4 draft (11-19) | All changes at once | — | same | — | — | — | — |
| Nested single-change study (11-19) | One component per arm | Silent-error rate per arm (1 × 18) | same | ● | ● | — | — |
| Generalisation test (12-03) | ENUM vs PCF-v4, 21 questions, pre-registered | Silent-error + direction given; question-cluster bootstrap | same | ◐ | ◐ | — | ● |
| Component ablation (12-03/04) | Remove one of 3 components; same session | Direction given; silent-error difference with bootstrap CI | same | ● | ● | ● | ● |
| Development rounds 2–4 (12-04) | Recording-change disclosure (two wordings), then caveat field; 7 selected questions | Silent-error; direction over requested years; fidelity labels; 4-gate admission rule | same | ◐ | ● | — | ● |
| Held-out test (12-05) | 3 configurations × 10 questions × 2 runs, same blocks, rotated order, concurrency 3; smoke on a generalisation question first | Question-cluster percentile bootstrap (4,000 draws, seed 1); acceptance gate (6 conditions); statement rule | same; SHA-256 hash freeze of protocol, prompts, scorer, gold | ● | ● | ● | ● |
| Demo harness (`final-code/`) | Runs PCF-final on one question and exports the top chart; offline replay of 20 held-out runs | — | Luna, OpenCode | — | — | — | — |

### 2c. Line 2: evaluation layer

| Method | What it does | Algorithm / statistic | Models | R4 | RX | P | B |
|---|---|---|---|---|---|---|---|
| Silent-error rate | Option fails reference-value, source, claim-support or pitfall check | Share of options with ≥ 1 failure | — | ● | ● | ● | ● |
| Rubric grader g1 → g8.3 | Applies the written standard; 11 decisions | One LLM call per option; second pass for stability (0.96–0.99 dev; 872/923 held-out) | GPT-6 Luna (same as generator) | ○ | ● (Appendix A) | ○ | ◐ |
| Direction given (DG-1) | Does the answer state rise / fall / flat? | Frozen rule + direction truth table; designer–evaluator split; blind labels | Claude sub-agents | ◐ | ● | ● | ● |
| Direction over requested years; question fidelity | Same over the asked years; FULL / NARROWED_DISCLOSED / NARROWED_SILENT | Two blind labellers per item + adjudication | Claude sub-agents | ◐ | ● | — | ● |
| Blind adjudication (TR01; TR04/TR06) | Re-decides recording-change checks | 2 blind readers; disagreements settled against the rule (third reader if unsure); rule hash-frozen before use | Claude sub-agents | ◐ | ◐ (D2) | ○ | ● |
| Revised ensemble grader g8.4 | Rewritten items + judging procedure + 3-pass majority | Majority; no majority → FAIL if any FAIL | Luna | ◐ (D1) | ◐ (D1) | ◐ (D1) | ◐ (D1) |
| Scoring-view selection rule | Picks the primary view mechanically from audit agreement | Rule fixed before audit labels and applied before the held-out run | — | ● | ● | ○ | ● |
| Human audit | 6 sets × 10 blinded items, one auditor | Raw agreement; Wilson CI, κ and AC1 planned (D7); targeted sampling | Human (Bo) | ◐ | ● (Appendix D) | ● | ● |
| Miss localisation | Where a judged miss arose: unseen / finding not written / partial / grader-input / grader | Search the gold signal in the agent's tool outputs, check, plan and value files (`events.jsonl`); no new runs | — | — | ● | — | — |
| Finding-to-conclusion gap tests | H1 distance, H2 step pressure, H3 never seen: rejected; H4 no rule asks: supported (46/63 vs 8/124) | Matched comparison (54 gap cases vs 133 written); medians; proportions with CI | — | — | ◐ (H4 only) | — | ◐ |
| Fixes researched for the gap | Caveat field (tested, rejected); code gate (deferred); re-inject check; same-model critic (both rejected) | Literature: CRITIC, Self-Refine | — | — | ◐ (caveat field only) | — | — |
| Run-to-run noise | Same prompt, different runs | Max gap: 14 points silent-error, 22 points requested-years direction | — | — | ◐ | — | — |
| Grader test–retest | Same evidence re-graded | 21/156 = 13% flips | Luna | — | — | — | — |
| Paraphrase robustness (F2) | 6 questions × 3 phrasings × 3 runs | Mean pairwise **Jaccard** of facet sets, within vs across phrasings | Luna | — | — | — | — |
| Embedding-validity probe | Paraphrase vs one-field neighbour vs unrelated (18 / 57 / 135 pairs) | **Cosine distance; AUC** (ties ½); **cluster bootstrap over the 6 bases** (2,000 draws) | **all-MiniLM-L6-v2, all-mpnet-base-v2** (sentence-transformers, offline) | — | — | — | — |
| Chart-only reverse inference (pilot 7; clear 20) | Fresh session infers the question from the chart image; no tool calls | **MiniLM cosine** between asked and inferred question; no threshold | GPT-6 Luna reader, PCF-v4 generator; MiniLM scorer | — | — | — | — |
| Values-only round trip | Infer the question from values only | Runner built, smoke-tested on 4 options, not run in full | Luna | — | — | — | — |

## 3. Models and tools: who did what

| Model / tool | Role | R4 | RX | P | B |
|---|---|---|---|---|---|
| GPT-6 Luna (`openai/gpt-6-luna`) | Generator for all configurations; rubric grader; ensemble grader; reverse-inference reader | ● (generator + grader) | ● (generator + grader) | ○ | ○ |
| mimo-v2.6-flash | Preliminary approaches; only model that read images in E005 | — | — | — | — |
| nemotron, big-pickle | E003/E004 baselines | — | — | — | — |
| Codex | Rejected as baseline subject | — | — | — | — |
| Claude sub-agents (version not logged, D3) | Blind adjudication; direction and scope labels; DG-1 designer/evaluator | ◐ | ◐ | — | ○ |
| all-MiniLM-L6-v2, all-mpnet-base-v2 | Embedding probe; question similarity | — | — | — | — |
| VisJudge-7B | Considered as chart judge; not adopted | — | — | — | — |
| OpenCode | Agent runtime (sandbox per run, 50-step cap, meta.json per run) | — | — | — | — |
| DuckDB / Python / matplotlib | Agent's analysis tools; gold derivation; charts | — | — | — | — |
| Literature methods: Verbalized Sampling; Self-Refine; CRITIC; LIDA; VisEval; LLM-as-judge bias papers | Basis of ENUM; approaches B/C; related work; bias threats | ● | ● | — | — |

## 4. Statistics used

| Statistic | Where used | Stated in deliverables? |
|---|---|---|
| Question-cluster percentile bootstrap, 4,000 draws (seed 1), pooled option rate | All held-out and development CIs | R4 ● RX ● B ● |
| Cluster bootstrap over 6 bases, 2,000 draws | Embedding AUC CI | — |
| AUC (Mann–Whitney form, ties ½) | Embedding probe | — |
| Cosine similarity (MiniLM) | Reverse inference | — |
| Mean pairwise Jaccard | Paraphrase robustness | — |
| Proportion with 95% CI (46/63 = 73% [61, 82]; 8/124 = 6% [3, 12]) | Finding-to-conclusion gap | RX gives counts without CIs |
| Raw agreement (x/10, x/20, x/40); Wilson CI, κ, AC1 planned | Human audit | raw only |
| Majority of 3 with FAIL tie-break | Ensemble grader | majority only (D1) |
| Unadjusted multiple comparisons; 2 pre-specified contrasts | Held-out | R4 ● RX ● |

## 5. Bo's decisions needed (in addition to `COVERAGE_PHASE1` §9)

1. Fix D1 (ensemble grader description) in all four deliverables. **Recommended: yes**; it is a method misdescription.
2. D3: which Claude model ran the adjudicators and labellers, or write "version not logged"?
3. Should RX get one "Methods and models" table (sections 3–4 above, condensed) as an appendix? That way every model and statistic is listed once.
4. Should the three kinds of "changing the question" (§1) be stated together in RX, as one robustness paragraph: rephrasing, one-field change, new questions?
