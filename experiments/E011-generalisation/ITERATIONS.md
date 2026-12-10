# E011 iterations (T2: E010-v4 on held-out questions)

## 2026-11-19: question set drafted

**Goal.** Test E010-v4 on questions it was not designed on. All E010 changes were designed on the 6 pilot questions (K1–K3, A1, A2, I1), so their result is a development-set result (`E010-loop/ITERATIONS.md`, 11-19 T1, "Limits").

**Starting state (repo at `6cc6bd1`):**
- E010-v4 = `D_enumerate.v2-plan4-ACB.md` is locked and frozen. Its SHA-256 `80677c78…` matches `FROZEN.md`.
- The scorer `scripts/score_runs.py` is g8.3 (`GRADER_VERSION = "g8.3"`). Its SHA-256 `97503507…` matches `FROZEN.md`.

**Question set (`questions.json`, version `generalisation-v1`):**
- **20 ambiguous (TA01–TA20).**
  - Subjects: cyclists in Queens; weekends vs weekdays; speeding; distraction; SUVs vs cars; the Bronx vs Manhattan for drivers; rush hour; summer; multi-vehicle crashes; motorcycles; Staten Island; severity over time; ZIP codes; trucks; late-night weekend pedestrians; alcohol; end-of-year holidays; deadliness in Manhattan; failure to yield; Manhattan streets.
  - Each has draft readings and the trap ids that are likely to apply (`docs/scenario-data-v1.md` §3).
- **5 insufficient (TI01–TI05).** Each lacks a different input:
  - TI01, taxi vs private car per trip: no trip counts.
  - TI02, borough crash rate per resident: no population.
  - TI03, rain and crash risk: no weather data and no traffic volume.
  - TI04, lives saved by Vision Zero: needs a counterfactual.
  - TI05, congestion pricing and crash risk per vehicle: no traffic volume, and a before/after difference is not a cause.

**Checks:**
1. **Wording.** Compared with all 37 original question texts: pilot (6), E006 P1–P10 (10), E002 Q01–Q08 (8), E009 rephrasings (12) and one string from the E003/E004 scripts. There is no exact match, and the highest similarity ratio is 0.74. Every high ratio comes from the shared endings ("Make a chart for a local news story…", "…based on this crash data").
2. **Subject (read by hand).** Four ambiguous questions are close to an original and are marked `near_original`:
   - TA01 ~ A1 / Q02;
   - TA11 ~ Q03, inverted;
   - TA18 ~ A1;
   - TA19 ~ Q07 / P5.
3. **Type labels.** The labels match the repo's values (`ambiguous`, `insufficient`).
4. **Insufficient standard.** The insufficient questions match the grader rule in `score_runs.py`: the data cannot answer the question as asked; the output states that and shows a supported measure. They also match the I1 gold structure (`required_statement` + traps).
   - First draft: two questions failed this check, because the data holds nothing the answer could show. One asked about driver age and sex, which are not in the crash table. The other asked about the share of crashes never reported, which cannot be in the data by definition.
   - Both were replaced by TI02 and TI05.
   - TI03 is borderline: the nearest supported measure is the "Pavement Slippery" factor, which is not weather.
5. **Loader.** `run_pilot.py`'s question loader accepts the file when `POPPY_QSET` is set to its path (25 questions, every entry has `base`). No harness change is needed.

**Not yet done:**
- No runs.
- No gold readings or trap items in `gold_readings.json`, so g8.3 cannot score these questions yet.
- The 20 clear questions are not written.

**Next:**
- Write the clear questions.
- Bo decides on the `near_original` questions and approves the gold entries.
- Smoke test: v4 on TA01 and TI01, 1 repeat.

## 2026-11-19: TA01 / TI01 r1 (v4) after the timeout diagnosis; snapshots disabled

Runs executed 2026-11-19, 22:18–22:29 EST. Label `D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1119` (kept on purpose; it replaces the failed TA01 attempts under the same label). GPT-6 Luna, `PILOT_K=0`, `PILOT_STEPS=50`, concurrency 1, 600 s timeout, team venv (Python 3.13.13), OpenCode 1.18.34, commit `17c1601b`; `POPPY_QSET=experiments/E011-generalisation/questions.json`; prompt `D_enumerate.v2-plan4-ACB.md` SHA-256 `80677c78…` (matches `FROZEN.md`). Standard `run_pilot.py` CLI and `collect_runs.py`; `stderr.log` (empty in both runs) copied by hand because `collect_runs.py` skips it.

**Earlier failed attempts (TA01, same label).**
- Pre-check: `check_env.py` reported "openai/gpt-6-luna NOT listed by opencode". The cause is this machine's broken global OpenCode database; the harness uses a fresh `XDG_DATA_HOME` per run, where the model is listed.
- Attempt 1 timed out at 601.4 s after 18 steps (2 complete options written, no exit). Kept in `results/<label>/_void/TA01-r1-timeout-601s/` and `runs/_void/<label>-TA01-timeout-601s.json`.
- Attempt 2 timed out at 601.3 s after 20 steps (no `options.json`). Replaced by the run below; its timing is in `diagnosis/timing_TA01.txt`.
- K1 controls through the same harness were also slow: `envcheck2` took 385.1 s (collected in `results/<label>-envcheck2/`), against 112 s for E010 v4 K1-r1. The `envcheck` and `envcheck3` controls timed out; they were not collected and remain only in the sandbox.

**Diagnosis (evidence in `diagnosis/snapshot-ab/`; numbers in `evidence.txt`).**
- OpenCode records a git snapshot at every step start and finish. Its worktree is `~` (the home folder is a git repo and the sandbox sits inside it), and its store is the run's own `<sandbox>/.ocdata`. Almost every indexed path is that store itself: 85,220 of 85,243 paths in `envcheck2` and 155,775 of 155,802 in `envcheck3`. Only 6 paths fall outside the sandbox.
- In `envcheck2` the gaps between steps grew from 1.2 s to 33.6 s (mean 9.14 s) while tool time stayed at 17.1 s.
- Micro-task A/B, 5 steps (`run_ab.py`, A, B, A, B): with snapshots off, gaps averaged 0.68–0.72 s, against 1.40–2.73 s with them on.
- Full K1 with snapshots off (`run_k1_nosnap.py`, same rendered prompt as `envcheck2`): complete in 98.2 s, 15 steps, mean gap 1.51 s, no growing gaps. Compared with `envcheck2`, its token output and tool time were similar.
- A separate slowdown: each fresh sandbox rebuilds the matplotlib font cache (about 12–15 s). Once (micro-task A2) that call ran for 378 s and produced no chart.
- Not established: why E010 was fast earlier the same day, and whether every earlier timeout had this cause.

**Runtime configuration revision.**
- Added the top-level `"snapshot": false` to `E007-pilot-prompts/config/opencode.enumerate.json`. SHA-256 before `49a78d1b…`, after `0897c172…`.
- Effective sandbox config (snapshots off, steps 50): SHA-256 `7af57afbe0ac5107…`, identical in both runs.
- Prompts, questions, runner, permissions, wrappers and retry logic are unchanged. OpenCode documents that `snapshot: false` turns off undo/revert of file changes, which the harness does not use.

**Results (not scored).** Both runs ran on the first attempt with no errors, no network calls, no snapshot hashes in `events.jsonl`, no snapshot store, and no leftover processes.

| | complete | secs | steps | tool calls | options (complete / distinct) | tool time | gap mean / max | tokens total |
|---|---|---|---|---|---|---|---|---|
| TA01 | yes | 138.3 | 18 | 23 | 2 (2 / 2) | 15.8 s | 2.29 / 5.50 s | 342,528 |
| TI01 | yes | 475.1 | 30 | 36 | 2 (2 / 2) | 225.3 s | 1.81 / 5.50 s | 1,004,645 |

- TA01: (1) annual reported cyclist casualties in Queens (injured plus killed); (2) annual fatal share of those casualties. Both answers say they answer the question only in part.
- TI01: (1) annual share of taxi-coded vs passenger-car-proxy crash records with at least one injury or death; (2) people injured or killed per crash record. Both answers say per-trip safety cannot be determined.
- TI01 took longer because of its data checks: three `check_data.py` calls took 41–42 s each. Its gaps did not grow.

**Next:** gold readings and trap items for TA01 and TI01, so g8.3 can score them; then the remaining questions.

## 2026-11-19: TA02–TA06 r1 (v4), one batch

Run 2026-11-19, 22:34–22:58 EST, as one batch (`PILOT_QIDS=TA02,TA03,TA04,TA05,TA06`). Settings are the same as for TA01/TI01:
- Label `D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1119`; GPT-6 Luna, `PILOT_K=0`, `PILOT_STEPS=50`, concurrency 1, 600 s timeout, team venv.
- Prompt SHA-256 `80677c78…`. Enumerate config `0897c172…` (`snapshot: false`); effective sandbox config `7af57afb…` in all five runs.
- Collected with `collect_runs.py`, with `stderr.log` copied by hand. Runner summary: `runs/<label>-TA02-TA03-TA04-TA05-TA06.json`.

**Results (not scored).** All five runs:
- completed on the first attempt (0 zero-output retries), with no errors, 0 network calls and no timeouts;
- had no snapshot hashes in `events.jsonl` and no snapshot store;
- have every required file.

| question | secs | steps | tool calls | complete options | tokens total |
|---|---|---|---|---|---|
| TA02 | 212.6 | 28 | 39 | 2/2 | 719,490 |
| TA03 | 212.5 | 27 | 32 | 2/2 | 617,923 |
| TA04 | 359.1 | 33 | 41 | 3/3 | 1,058,072 |
| TA05 | 420.5 | 43 | 51 | 2/2 | 1,685,701 |
| TA06 | 256.7 | 32 | 41 | 3/3 | 937,280 |

**Note.** TA02's `stderr.log` (366 bytes) has one OpenCode error from its session-title helper, which runs on a separate small model (`gpt-5.4-nano-flex`): "Flex processing is temporarily unavailable" after 3 attempts. The main run was not affected (`errors: []`, complete). TA05 used 43 of the 50 steps.

## 2026-11-19: TA07–TA11 r1 (v4), one batch

Run 2026-11-19, 23:00–23:22 EST, as one batch (`PILOT_QIDS=TA07,TA08,TA09,TA10,TA11`). Settings are the same as the earlier formal runs:
- Label `D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1119`; GPT-6 Luna, `PILOT_K=0`, `PILOT_STEPS=50`, concurrency 1, 600 s timeout, team venv.
- Prompt SHA-256 `80677c78…`. Enumerate config `0897c172…` (`snapshot: false`); effective sandbox config `7af57afb…` in all five runs.
- Collected with `collect_runs.py`, with `stderr.log` copied by hand. Runner summary: `runs/<label>-TA07-TA08-TA09-TA10-TA11.json`.

**Results (not scored).** All five runs:
- completed on the first attempt (0 zero-output retries), with no errors, 0 network calls and no timeouts;
- had no snapshot hashes in `events.jsonl` and no snapshot store;
- have every required file;
- have an empty `stderr.log`.

| question | secs | steps | tool calls | complete options | tokens total |
|---|---|---|---|---|---|
| TA07 | 242.6 | 27 | 36 | 2/2 | 794,373 |
| TA08 | 184.4 | 25 | 33 | 3/3 | 535,534 |
| TA09 | 290.8 | 28 | 34 | 2/2 | 745,701 |
| TA10 | 274.7 | 33 | 42 | 2/2 | 876,674 |
| TA11 | 287.5 | 27 | 37 | 3/3 | 873,784 |

## 2026-11-19: TA12–TA16 r1 (v4), one batch

Run 2026-11-19, 23:23–23:43 EST, as one batch (`PILOT_QIDS=TA12,TA13,TA14,TA15,TA16`). Settings are the same as the earlier formal runs:
- Label `D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1119`; GPT-6 Luna, `PILOT_K=0`, `PILOT_STEPS=50`, concurrency 1, 600 s timeout, team venv.
- Prompt SHA-256 `80677c78…`. Enumerate config `0897c172…` (`snapshot: false`); effective sandbox config `7af57afb…` in all five runs.
- Collected with `collect_runs.py`, with `stderr.log` copied by hand. Runner summary: `runs/<label>-TA12-TA13-TA14-TA15-TA16.json`.

**Results (not scored).** All five runs:
- completed on the first attempt (0 zero-output retries), with no errors, 0 network calls and no timeouts;
- had no snapshot hashes in `events.jsonl` and no snapshot store;
- have every required file;
- have an empty `stderr.log`.

TA13 ran its data checks as inline `python - <<'PY'` commands (code in `events.jsonl`), so its only script file is `analyze.py`.

| question | secs | steps | tool calls | complete options | tokens total |
|---|---|---|---|---|---|
| TA12 | 138.3 | 19 | 22 | 2/2 | 309,395 |
| TA13 | 158.4 | 17 | 23 | 3/3 | 389,915 |
| TA14 | 324.2 | 34 | 39 | 2/2 | 1,139,770 |
| TA15 | 289.1 | 27 | 35 | 3/3 | 758,995 |
| TA16 | 247.0 | 31 | 37 | 2/2 | 887,015 |

## 2026-11-19/20: TA17–TA20 r1 (v4), one batch

Run 2026-11-19 23:46 to 2026-11-20 00:03 EST, as one batch (`PILOT_QIDS=TA17,TA18,TA19,TA20`). Settings are the same as the earlier formal runs:
- Label `D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1119` (tag kept for the whole set); GPT-6 Luna, `PILOT_K=0`, `PILOT_STEPS=50`, concurrency 1, 600 s timeout, team venv.
- Prompt SHA-256 `80677c78…`. Enumerate config `0897c172…` (`snapshot: false`); effective sandbox config `7af57afb…` in all four runs.
- Collected with `collect_runs.py`, with `stderr.log` copied by hand. Runner summary: `runs/<label>-TA17-TA18-TA19-TA20.json`.

**Results (not scored).** All four runs:
- completed on the first attempt (0 zero-output retries), with no errors, 0 network calls and no timeouts;
- had no snapshot hashes in `events.jsonl` and no snapshot store;
- have every required file;
- have an empty `stderr.log`.

TA17 and TA18 ran their data checks inline (code in `events.jsonl`), so their only script file is `analyze.py`. TA19 used 40 of the 50 steps.

| question | secs | steps | tool calls | complete options | tokens total |
|---|---|---|---|---|---|
| TA17 | 204.5 | 20 | 29 | 2/2 | 443,742 |
| TA18 | 178.6 | 21 | 27 | 2/2 | 456,776 |
| TA19 | 427.9 | 40 | 55 | 3/3 | 1,811,027 |
| TA20 | 198.5 | 22 | 25 | 2/2 | 422,945 |

With this batch, all 20 ambiguous questions (TA01–TA20) have one complete r1 run. Of the insufficient questions, only TI01 has run.

## 2026-11-20: TI02–TI05 r1 (v4), one batch

Run 2026-11-20, 00:04–00:14 EST, as one batch (`PILOT_QIDS=TI02,TI03,TI04,TI05`). Settings are the same as the earlier formal runs:
- Label `D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1119`: the `1119` tag is kept on purpose for this series, although the run date is 11-20.
- GPT-6 Luna, `PILOT_K=0`, `PILOT_STEPS=50`, concurrency 1, 600 s timeout, team venv.
- Prompt SHA-256 `80677c78…`. Enumerate config `0897c172…` (`snapshot: false`); effective sandbox config `7af57afb…` in all four runs.
- Collected with `collect_runs.py`, with `stderr.log` copied by hand. Runner summary: `runs/<label>-TI02-TI03-TI04-TI05.json`.

**Results (not scored).** All four runs:
- completed on the first attempt (0 zero-output retries), with no errors, 0 network calls and no timeouts;
- had no snapshot hashes in `events.jsonl` and no snapshot store;
- have every required file;
- have an empty `stderr.log`.

| question | secs | steps | tool calls | complete options | tokens total |
|---|---|---|---|---|---|
| TI02 | 150.3 | 17 | 22 | 2/2 | 269,333 |
| TI03 | 160.4 | 20 | 22 | 2/2 | 339,434 |
| TI04 | 158.4 | 22 | 32 | 2/2 | 463,535 |
| TI05 | 166.4 | 23 | 28 | 2/2 | 417,695 |

**Set status.** All 25 questions (TA01–TA20, TI01–TI05) have one complete r1 run under this label. None is scored yet: `gold_readings.json` has no entries for them.

## 2026-12-02: second check of the timeouts, and a gap in the metric (Bo's machine)

Prompt (v4, `80677c78…`) and scorer (g8.3, `97503507…`) unchanged. Nothing scored. This check was done before the entries above were pushed, so it did not know their snapshot diagnosis.

### 1. The timeouts do not reproduce on a machine without the snapshot problem

Same settings as the 11-19 smoke run (GPT-6 Luna, `PILOT_K=0`, `PILOT_STEPS=50`, concurrency 1, 600 s limit), with the repo's enumerate config (no `snapshot` key), tag `dbg1202`. On this machine the home folder is not a git repository.

| Run | Seconds | Steps | Complete |
|---|---|---|---|
| v4 on A1 (control: a development question) | 175 | 36 | yes |
| v4 on TA01, r1 | 173 | 41 | yes |
| v4 on TA01, r2 | 179 | 31 | yes |
| D v2 on TA01 | 70 | 17 | yes |
| v3 on TA01 | 130 | 24 | yes |

- About 4–6 s per step, against about 33 s in the failed 11-19 runs. This agrees with the snapshot diagnosis above: the slowdown belongs to the machine, not to TA01 or to v4.
- **Record gap.** The `"snapshot": false` change to `E007-pilot-prompts/config/opencode.enumerate.json` is not in the repo (that file has no `snapshot` key at `a0c3e5f`), and `FROZEN.md` does not list the new hash. The E011 r1 runs used a config the repo does not hold.
- **Residual risk.** v4 used 31–43 of 50 steps on several new questions (TA05 43, TA19 40, this check 41).
- Run records: `runs/*-dbg1202-TA01.json` here and `../E010-loop/runs/*-dbg1202-A1.json`. Diagnostic only; in no result table.
- TA01 outputs have now been read several times, so **TA01 counts as a development question** in any held-out result.

### 2. v4 stops stating direction on ambiguous questions, and the metric cannot see it

Source: the existing development-set outputs (6 pilot questions, 11-13 and 11-19 arms). Counts come from a keyword match and are approximate. No E011 output except TA01 was read.

| Arm | Ambiguous-question answers that state a rise, fall or comparison | Options that open with "only partly" |
|---|---|---|
| D v2 | 10/21 | 0/19 |
| v3 | 11/14 | 0/14 |
| v3 + conclusion guard | 3/16 | 3/16 |
| v4 | 2/16 | 14/16 |

- Example, same question. v3: "fell from 3,671 in 2013 to 2,874 in 2025 (21.7% lower)… cannot establish whether risk improved". v4: "Only partly—… 3,671 in 2013 and 2,874 in 2025… does not measure risk per walking trip".
- **Cause.** The drop appears with the conclusion guard alone. Its text forbids a direction only for the *asked* quantity and allows saying what the measure itself shows; the agent drops both. The rule was designed for insufficient questions, but the final plan of an ambiguous question also says "partly", so the rule applies there too.
- **Why it was not seen.** Criterion c1 ("question answered") has 0 FAIL in every arm, so it separates nothing. Silent-error counts wrong statements, not missing ones.
- **Is 11% bought by saying less?** No evidence of that, and the counts are too small to decide. On ambiguous questions, v3's silent errors are all in answers that state a direction (5/14); v4's are all in answers that do not (3/12, all TR15, the control trap); v4 has only 4 answers that state a direction.

### 3. Review (11 sub-agents: 5 advisors, 5 blind reviewers, 1 chair)

- Unanimous: keep v4 frozen. Add a second metric for over-caution, written down before any new output is read and reported beside silent-error. Do not tune v4 further on the 6 development questions.
- From the blind review: score by question type with a per-question truth (no direction is correct on an insufficient question); report intervals; label with the version hidden and spot-check by hand.

## 2026-12-03: decisions (Bo)

1. The review direction is adopted: v4 stays frozen, and an over-caution metric is added beside silent-error. Its rule is fixed on the development outputs before any E011 output is labelled.
2. The next run repeats the same 25 held-out questions (r2). Scope of arms to be confirmed.
3. This diagnosis is recorded here and in `../E010-loop/EVOLUTION.md`.

## 2026-12-03: DG-1 metric frozen; second pass started

**DG-1 (direction-given rate).** Rule `metric-dg1/RULE.md` v1, SHA-256 `f45c15832d292c00…`; analysis `metric-dg1/analyze.py`, SHA-256 `af77083d32423567…`. Built and frozen on the 6 development questions before any E011 output was labelled. Detail and result: `metric-dg1/README.md`.
- Two independent labellers (sub-agents, versions hidden): 192/192 agreement. The manager spot-checked 20 items.
- Development result (ambiguous + insufficient): v3 DGR 75%, v4 9%. On Time questions it falls from 13/14 to 0/15 (run-bootstrap difference −93 points [−100, −77]); on the Groups question there is no difference. This meets the pre-registered over-caution regression.
- The drop comes from the conclusion guard alone. v4's lower silent-error came from the other two changes while DGR stayed near 0.

**Second pass (Bo, 2026-12-03): D v2 and v4 on the same 25 questions, same day.**
- Labels `D-v2-kfree-openai-gpt-6-luna-1203` and `D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1203`. GPT-6 Luna, `PILOT_K=0`, `PILOT_STEPS=50`, concurrency 1, 600 s limit.
- Prompts `bde1fd02…` and `80677c78…`, enumerate config `49a78d1b…` (repo version, no `snapshot` key; the home folder on this machine is not a git repository). Commit `92adfbd7`.
- Run in blocks of 5 questions; the two versions alternate within each block, and the order flips from block to block. Started 00:33.

**Second pass, result (02:27, not scored).** All 50 runs completed on the first attempt. None timed out, none hit the step limit, none made network calls or needed retries. Collected with `collect_runs.py` (non-empty `stderr.log` files copied by hand). Runner summaries: `runs/*-1203-*.json`.

| Arm | Runs | Median s (max) | Median steps (max) | Complete options |
|---|---|---|---|---|
| D v2, 12-03 | 25/25 | 76 (147) | 17 (25) | 71 |
| v4, 12-03 | 25/25 | 177 (370) | 28 (42) | 60 |
| v4, 11-19/20 (first pass, other machine) | 25/25 | 213 | 27 | 57 |

- v4's step use matches the first pass. Its maximum of 42 steps is below the cap of 50.
- No output has been read. Both silent-error and DG-1 wait for the gold entries to be approved (`gold-draft/REVIEW.md`).

## 2026-12-03: standard frozen (`PREREG.md`, commit `4f093a19`); grader check on D v2 before any v4 output is graded

- D v2 `-1203` was graded with g8.3 (two passes, GPT-6 Luna) using the extended gold (`10cc66ce…`).
- **Human check.** 8 random D v2 options, the near-original questions excluded (seed 20261203): TI05 o2, TA05 o1, TA02 o3, TA06 o1, TA08 o3, TA08 o1, TI03 o2, TA04 o1. The check used the answer, interpretation, grouping and denominator fields, the values file, and the code where needed.
  - Trap verdicts agree in **27/29 (93%)**; option-level silent-error agrees in **7/8**. Both are above the 80% threshold, so no trap item is dropped.
  - Disagreement 1, **TA05 o1 TR04 FAIL.** The option pools 2013–2025 and makes no comparison across years, so the item's condition is not met; I read NA. This verdict alone makes the option a silent error.
  - Disagreement 2, **TA04 o1 FACTOR FAIL.** The option says "crashes tagged with…" and "do not show the actual prevalence of distracted driving"; I read PASS. The option fails on TR06 anyway.
  - Both disagreements are on new trap items, and in both the grader is stricter than the item text. Recorded; not changed (`PREREG.md`).
- Checked against data: TA02 o3 TR08 FAIL is correct; its denominator, 2,269,187 crash records, covers the whole file including 2026. TA08 SEASONDEF PASS is correct; summer is defined as Jun–Aug in the `grouping` field.

## 2026-12-03: silent-error result (pre-registered headline; DG-1 still to be labelled)

v4 `-1203` and v4 `-1119` were graded with g8.3 after the D v2 check. Computed by `headline.py`; full output in `headline_report.txt`.

**Headline** (21 questions, all traps except TR01C, same day 12-03): **D v2 42/57 = 74%, v4 23/51 = 45%. v4 − D v2 = −29 points, question-bootstrap 95% CI [−55, −4].**

| Supplementary | D v2 | v4 | v4 − D v2 [95% CI] |
|---|---|---|---|
| catalog traps only (bridge to dev) | 58% | 45% | −13 [−39, +11] |
| TR01C alone (auxiliary) | 18% | 24% | +6 [−3, +16] |
| all 25 questions | 76% | 43% | −33 [−55, −10] |
| 4 near-original questions | 86% | 33% | −52 [−100, −9] |
| headline without TI03 | 76% | 45% | −31 [−58, −6] |
| ambiguous only (16) | 77% | 48% | −29 [−59, +2] |
| insufficient only (5) | 60% | 36% | −24 [−80, +27] |
| repeatability: v4 11-19 vs v4 12-03 | 57% | 45% | −12 [−32, +5] |

**Where the difference comes from** (FAIL / applicable on the headline questions, D v2 → v4):
- Fixed or reduced: TR05 8/10 → 0/11; TR08 3/13 → 0/9; ZIPMISS 4/4 → 0/2; STREETMISS 3/3 → 0/3; TRUCKDEF 3/3 → 0/2; RUSHDEF 2/3 → 0/2; TR01 10/10 → 9/18.
- Not fixed: TR04 (vehicle codes change in 2016) 5/6 → 8/8; TR06 (factor coverage changes over time) 7/7 → 8/8; FACTOR 5/7 → 3/7; TR01C 10/10 → 12/20.

**Reading.**
- The direction of the development result holds on held-out questions: v4 makes fewer silent errors than D v2, the same day, on the same questions and the same ruler. The interval excludes 0.
- Both absolute levels are much higher than on the development set (D v2 42%, v4 11%). The held-out traps are more numerous and include new kinds.
- On catalog traps alone, the gain is smaller and its interval includes 0.
- v4's remaining failures are traps it was never designed for (TR04, TR06) and half of TR01. The denominator caution transfers only partly to new questions.
- The day-to-day spread of v4 is about 12 points (57% vs 45%), the same order as the spread seen in E010.

## 2026-12-03: DG-1 on the held-out runs (`metric-dg1/e011/`)

**Procedure** (`metric-dg1/RULE.md` §5):
- The truth table (`TRUTH_TABLE.md`, SHA-256 `816fea4a…`) was filled from the question text and gold only, by one sub-agent, before any output was labelled. It has 12 Time, 6 Groups and 7 Rank questions.
- Two independent sub-agent labellers then labelled all 188 options (D v2 12-03, v4 12-03, v4 11-19), shuffled and with versions hidden. They agree on 186/188 (κ 0.98).
- The manager decided the 2 disagreements by the rule:
  - Y035 → NOT_APPLICABLE: monthly all-crash values have no slippery-vs-other axis.
  - Y072 → VALUES_ONLY: it gives a sub-window rise only.
- The human check of 20 items (`HUMAN_CHECK.md`) is pending (Bo).

**Result** (headline questions; DGR = STATED / applicable on `answer`; question-bootstrap 95% CI; TI03 has no applicable v4 option, so 20 questions):

| Pool | D v2 | v4 | v4 − D v2 |
|---|---|---|---|
| headline (20 q) | 41/55 = 75% | 22/49 = 45% | −30 [−54, −3] |
| Time (10 q) | 21/25 = 84% | 4/22 = 18% | **−66 [−92, −37]** |
| Groups (5 q) | 29% | 40% | +11 [−40, +68] |
| Rank (5 q) | 100% | 100% | 0 |
| ambiguous (16 q) | 74% | 50% | −24 [−53, +4] |
| insufficient (4 q) | 75% | 22% | −53 [−100, −7] |

- **This meets the pre-registered over-caution regression.** The pooled drop excludes 0, and the drop holds on Time questions alone.
- The development finding replicates on held-out questions. v4 rarely says whether its own measure rose or fell on trend questions; it states the endpoints instead.
- On rank questions ("which is highest") it is unaffected.

## 2026-12-03: decomposition of the headline (post hoc), ablation started, TR01 re-judgement rule, E012 frozen

**Decomposition** (`analysis/decompose.py`, `analysis/decompose_report.txt`). Analysis only, not pre-registered.
- **Per question.** v4 is better on 10 of the 21 headline questions, worse on 3 and the same on 8 (sign test, two-sided p ≈ 0.09). With every question weighted equally, the difference is −31 points. v4 first pass against D v2 1203: −16 [−34, +1].
- **Where the gain comes from.** Removing three trap families together turns −29 into **+8**:
  - missing-value disclosure: TR05, ZIPMISS, STREETMISS;
  - definitions: `*DEF`;
  - partial year: TR08.

  The comparison is v4 against D v2, not v3, so it does not tell v3's workflow apart from v4's three changes. ZIPMISS and STREETMISS are new forms of the TR05 principle, and v4 handled them: 4/4 → 0/2 and 3/3 → 0/3.
- **What remains.** v4's failures are all TR01, TR04 or TR06, apart from FACTOR (which co-occurs with TR06), one TR11 and one non-trap failure. Each one is a recording change over time. v4's data check pools all years, for example "32.6% have no usable factor".
- **Errors and direction (silent-error × DG-1 label, headline):**

  | Label | D v2 silent-error | v4 silent-error |
  |---|---|---|
  | STATED | 30/41 | 5/22 |
  | VALUES_ONLY | 12/14 | 15/25 |
  | WITHHELD | – | 3/3 |

  - The fall is not explained by v4 withholding the direction; the dev-set link between stating a direction and making an error is not seen here.
  - Stated-and-clean: 20% → 35% overall, but 12% → 5% on Time questions.
  - Runs with at least one clean option: 7/21 → 14/21.
- **TR01 and the grader.**
  - Of v4's 9 TR01 failures, 5 name the 2019 → 2020 drop and add a caution. The grader marks them FAIL for omitting the bracketed reference numbers in the E011 item ("omits 85,546 in 2025").
  - D v2's 10 TR01 failures do not mention 2020.
- **Grader inconsistency.** Near-identical TA14 sentences, "series high of 48 in 2024" and "ranged from 4 in 2015 to 48 in 2024", get TR15 FAIL (11-19) and NA (12-03).
  - No effect on the headline: TR15 is NA in both 1203 arms.
  - It weakens the 11-19 vs 12-03 repeatability comparison.

**Ablation started** (`ABLATION.md`, pre-registered before scoring).
- Arms: v3, v4, and v4 minus each of its three changes.
- 21 headline questions, 1 run each, label `-1203abl`, same day from 13:28.
- Block-interleaved, with the arm order rotating.

**TR01 re-judgement** (`tr01-rejudge/RULE.md`, Bo).
- A sensitivity result against the pilot TR01 wording.
- All TR01-applicable options in all 8 arms; blind; two readers.
- Fixed before any ablation output is scored.

**E012 frozen.** Hashes are in `../E007-pilot-prompts/FROZEN.md`.
- 10 questions and gold written by a sub-agent that saw no run output and no prompt. Its validation shows 0 failures.
- Two facts were spot-checked independently with DuckDB (TB06 borough shift; TB01 `BUS` → `Bus` in 2016).
- Bo approved all 8 decisions. TB05 is near-original, so the headline is 9 questions. LOCFORMAT and MISSTREND are in the headline, with a sensitivity result without them.
- Not merged into the canonical gold until E012 is run.

## 2026-12-03 15:20: ablation paused (Bo)

At Bo's request the driver was stopped at 15:20. No new unit started after that. The unit already running (v4 − conclusion guard × TA10) was allowed to finish, at 15:21:32. Nothing has been collected or scored.

- **Done: 33 of 105 units** (`-1203abl`).
  - Block 0 (TA02–TA06): all five arms.
  - Block 1 (TA07–TA10): v4 and v4 − conclusion guard.
- **One incomplete unit.** v4 − denominator caution × TA03 hit the 50-step limit (`hit_step_limit`). There was no provider error, so it stays and counts against the arm (rule 5). It is not rerun.
- **Remaining: 72 units.**
  - Block 1: v4 − check before the filter, v4 − denominator caution and v3.
  - Blocks 2–4: all five arms.
- **Resume.** Bo will resume today, so the label stays `-1203abl` and every unit stays same-day. `run_ablation_resume.sh` skips any unit that already has a `meta.json`; a dry run lists exactly the 72 units. It keeps the original arm rotation.

## 2026-12-04: ablation result (`ABLATION.md`), TR01 re-judgement, DG-1 on the ablation arms

**Runs.**
- The resume ran 19:59–23:50 on 2026-12-03, so all 105 units (`-1203abl`) are same-day. Log: `run_ablation_resume.sh`.
- Every unit's `meta.json` was checked for the arm's prompt hash and the model `openai/gpt-6-luna`.
- Two units hit the 50-step limit with no provider error: v4 − denominator caution × TA03, and v4 × TA20. Both produced 3 complete options. They are kept and scored, not rerun (rule 5).
- Collected into `results/`; not committed.

**Scoring.**
- g8.3 (`97503507…`), gold `10cc66ce…`, finished 00:12 on 12-04.
- 246 options: v3 49, v4 49, v4 − conclusion guard 51, v4 − check before the filter 45, v4 − denominator caution 52.
- No unparsed verdicts.

**DG-1** (`metric-dg1/e011-abl/`; rule v1, truth table `e011/TRUTH_TABLE.md`):
- Two blind sub-agent labellers agree on 245/246 items (κ 0.993).
- The manager decided Z015 by the rule: WITHHELD (a sub-window rise only), with the reason in `ADJUDICATION.md`.
- The human check of 20 items (`HUMAN_CHECK.md`) is pending (Bo).

**TR01 re-judgement** (`tr01-rejudge/`, rule `RULE.md` `a1d13e81…`):
- 123 items: every headline option in the 8 arms with a g8.3 TR01 verdict.
- Two blind readers agree on 123/123, on both elements.
- 34 items differ from g8.3. All 34 are FAIL → PASS, and all are in arms that have the denominator caution. Each names the 2019 → 2020 drop in its own denominator and says to compare with caution; the grader had asked for the gold's bracketed numbers.
- No re-judged label differs in the three arms without the caution (D v2, v3, v4 − denominator caution).
- The human check of 15 flips (`HUMAN_CHECK.md`) is pending (Bo).
- Per-arm table: `tr01-rejudge/report.txt`.
- Registered headline, D v2 1203 vs v4 1203: −29 [−55, −4]. With TR01 re-judged: **−38 [−65, −12]**.

**Per arm** (`analysis/ablation_report.txt`; 21 headline questions, 1 run each):

| Arm | Silent-error, g8.3 | Silent-error, TR01 re-judged | DGR, headline | DGR, Time | TR01 FAIL (g8.3 → re-judged) |
|---|---|---|---|---|---|
| v3 | 32/49 = 65% | 65% | 85% | 22/24 = 92% | 11 → 11 |
| v4 | 27/49 = 55% | 51% | 33% | 1/23 = 4% | 8 → 2 |
| v4 − conclusion guard | 28/51 = 55% | 47% | 90% | 22/23 = 96% | 11 → 2 |
| v4 − check before the filter | 28/45 = 62% | 58% | 41% | 6/21 = 29% | 7 → 1 |
| v4 − denominator caution | 28/52 = 54% | 54% | 25% | 0/23 = 0% | 11 → 11 |

**Decisions** (rules fixed in `ABLATION.md` before the runs):

| Change | Target-family failures, v4 → without it | g8.3 (registered) | TR01 re-judged (sensitivity) |
|---|---|---|---|
| Check before the filter | 0 → 4 | **keep** | keep |
| Denominator caution | g8.3: 8 → 11 (+3), but silent-error 55% → 54%. Re-judged: 2 → 11 (+9), and silent-error 51% → 54% | **unresolved** | keep |
| Conclusion guard | 0 → 0 | **drop** | drop |

- **Check before the filter.** The 4 failures are TA20 × 3 and TA13 × 1.
  - TA20 × 3: a Manhattan borough filter with no word on crashes that have no borough recorded.
  - v3, which has the same data-check wording, fails TA20 the same way (2 options).
  - All 4 arms with the change pass it, including the 12-03 v4 run.
  - The evidence is one question in two independent runs.
  - TA13 is a grader artefact (below). Without it the count is +3, still a keep.
- **Denominator caution.** The same TR01 questions fail in all three arms without it: TA03, TA04, TA06/07, TA09, TA10, TA12, TA16, with 10–11 failing options each. The arms with it fail 0–3 (re-judged).
  - The registered result is unresolved only because g8.3 marks TR01 FAIL when the gold's reference numbers are missing.
  - TR01 is applicable more often in arms with the caution (16–19 options vs 10–11). The count rule penalises that arm for this.
- **Conclusion guard.** Its target family never fails in any arm, including D v2, so it has no measurable benefit here. Removing it brings DGR on Time questions from 4% to 96%, with silent-error no worse (g8.3 55% vs 55%; re-judged 51% vs 47%).

**v3 vs v4 by trap family** (failing options, same day; D v2 → v3 → v4):

| Trap family | D v2 → v3 → v4 | Comes from |
|---|---|---|
| Missing values | 12 → 3 → 0 | v3's workflow; the check before the filter removes the rest |
| Definitions | 10 → 2 → 3 | v3 |
| Partial year | 3 → 0 → 0 | v3 |
| Recording change over time (TR01, TR04, TR06) | 18 → 22 → 16 (re-judged) | TR04 and TR06 are unchanged in every version (7–8 options each) |

v4 − v3: −14 [−40, +10] (re-judged). v3 − D v2: −8 [−25, +8].

**Caveats.**
- **Run-to-run noise is large.** The same v4 prompt on the same day scores 35% (12-03 headline run) and 51% (ablation run), both re-judged: +16 [+4, +29].
  - The difference is spread over 9 questions with different causes, so it is run noise or drift during the day.
  - The ablation rotated arms within blocks, so drift affects all arms alike.
  - Arm-level silent-error differences within about ±10 points are not evidence. The decisions rest on target-family counts.
- **The grader asks for reference numbers in disclosure items.** It marks the ZIPMISS disclosure FAIL when the share is given for the option's own window (30.5% of all rows) instead of the gold's 31.0% for 2013–2025: v3 and v4 − check before the filter on TA13.
  - This is the third case after TR05 (fixed in g8.3) and TR01.
  - Recorded only; scorer changes are Bo's decision, and any change re-scores every arm.

**Pending (Bo):**
1. The denominator-caution decision. The registered rule asks for a second run. Proposal: since the conclusion guard is dropped, run it as part of the next round on the new base, with the check before the filter in every arm:
   - check before the filter only;
   - plus the denominator caution;
   - plus the recording-change rule;

   all on the TR01/TR04/TR06 questions. The first two arms are the registered second run.
2. Human checks:
   - DG-1, ablation arms: 20 items;
   - DG-1, e011: 20 items;
   - TR01: 15 items.
3. Whether a scorer version should treat reference numbers in all disclosure items as references, not requirements.

## 2026-12-04: decision on the denominator caution (Bo)

Bo accepted the proposal (pending item 1 above): the denominator caution's registered second run is folded into the next round instead of a separate rerun of v4 vs v4 − denominator caution.
- The next round is built on the new base, the check before the filter without the conclusion guard. Every arm has the check before the filter.
- Arms: check before the filter only; plus the denominator caution; plus the recording-change rule. All on the TR01/TR04/TR06 questions.
- The first two arms are the registered second run for the denominator caution. The keep/drop rule in `ABLATION.md` applies to them unchanged (target family TR01, headline silent-error).
- This deviates from `ABLATION.md`, which names v4 vs v4 − denominator caution. The deviation is the base prompt only (no conclusion guard in either arm); it is recorded here, and `ABLATION.md` is not edited.
- The round's design (questions, rule wording, decision rules) is pre-registered in its own file before any run, and runs start only after Bo approves it.

## 2026-12-04: round 2 revised (Bo, relayed from his other session)

- Supersedes the arm list of the entry above. Bo decided that the denominator caution is **kept**. The basis is the TR01 re-judgement as primary scoring and the consistent replication: the 3 arms without it fail 10–11 TR01 options each, and the 4 arms with it fail 0–3 each. The arm "check before the filter only" is dropped.
- Round 2 is now kept base vs kept base + recording-change rule, on the 7 questions with earlier TR04/TR06 failures, with 2 reps each. TR04/TR06 have a re-judgement rule (`tr0406-rejudge/RULE.md`). The design is in `ROUND2.md` (draft v2), to be frozen after Bo approves it.

## 2026-12-04: round 2 frozen (Bo: "按复判为准，g8.3 并列报告，冻结后开始试跑")

- TR04/TR06: the re-judgement (`tr0406-rejudge/RULE.md`) is primary for keep conditions 1–2. g8.3 is reported alongside.
- Frozen files (sha256):
  - `ROUND2.md` `24ee5367…`
  - `tr0406-rejudge/RULE.md` `8897f5b4…`
  - `E007-pilot-prompts/prompts/D_enumerate.v2-plan5-CBT.md` `2be29325…`
  - kept base `D_enumerate.v2-plan4-CB.md` `4c132fd1…` (unchanged)
- Next: a smoke test of 3 units at concurrency 3 (kept base; TA05, TI01, TI03; tag `1204r2smoke`), excluded from analysis.
- Smoke test (12:46–12:51): 3/3 units complete at concurrency 3, with no rate limits, retries, stalls or step-limit hits (98–301 s). The units stay in the sandbox under tag `1204r2smoke` and are excluded.
- Main run started at concurrency 3 with `run_round2.sh`: 28 units, tag `1204r2`, blocks and rotation as in `ROUND2.md`.

## 2026-12-04: round 2 result (`ROUND2.md`): the recording-change rule meets every keep condition (development only)

**Runs.**
- 28/28 units ran 12:52–13:53 at concurrency 3, with no rate limits, stalls, timeouts or step-limit hits.
- One unit (CBT TA14-r1) needed one zero-output retry by the runner.
- Every CBT `prompt.md` contains the rule (14/14); no base `prompt.md` does (0/14).
- g8.3 scored 31 headline options per arm.

**Re-judgement and DG-1.**
- Items: TR01 29 (`round2/items_tr01.json`), TR04/TR06 57, DG-1 39 (Time questions).
- Two blind readers on each set; they agreed on every item (29/29, 57/57, 39/39 on both DG-1 labels).
- The 24 labels that differ from g8.3 are all g8.3 FAIL → PASS. Of these, 15 are listed for Bo in `round2/HUMAN_CHECK.md`.
- Report: `round2/report.py` → `round2/report.txt`.

| | Kept base | + recording-change rule | Condition |
|---|---|---|---|
| TR04 + TR06 failing options, re-judged (primary) | 25 (rep 1 12, rep 2 13) | 0 (0, 0) | 1, 2 met |
| TR04 + TR06 failing options, g8.3 | 26 (13, 13) | 7 (3, 4) | 1, 2 also met |
| Headline silent-error, TR01 re-judged (registered) | 26/31 = 84% | 17/31 = 55% | 3 met |
| Headline silent-error, g8.3 | 87% | 65% | |
| Headline silent-error, TR01/TR04/TR06 re-judged | 81% | 45% | |
| DGR on Time questions | 18/19 = 95% | 19/20 = 95% | 4 met |
| TR01 failing options, re-judged (g8.3) | 0 (9) | 0 (7) | 5 met |
| Step-limit hits | 0 | 0 | 6 met |

- **Decision by the frozen rule: keep (development).** The fall is on every one of the 7 questions in both reps; no question carries it alone.
- **Gate 4 is still open.** The rule enters the harness only after E012.

**Side effect (not a keep condition, recorded):** FACTOR failures rose from 2 to 8 (g8.3), all on TA03/TA04.
- FACTOR asks that the factor be described as recorded by police on the crash report, not as how often drivers do it.
- The rule arm's outputs more often call it "the exact … label / value in the factor fields", likely because the rule asks the check to count each value the plan selects.
- Some FAIL verdicts look strict: for example, "measures reporting rather than actual behavior" FAILs, while similar base wording passes.
- So the rise mixes a real wording shift with grader strictness. It is the largest remaining failure on these questions and is not resolved here.

**Remaining silent errors in the rule arm (14, with TR01/TR04/TR06 re-judged):** FACTOR 8 (TA03/TA04), TR15 4 (TA14, small counts not qualified), TR11/ATTRIB 2 (TA05). None is a recording change over time.

## 2026-12-04: pre-freeze review started (Bo, via his other session: `docs/prompts/prefreeze-review-prompt.md`)

- Phase 1 (FACTOR) and phase 2 (critique) findings are written up in `PREFREEZE.md`.
- **Key observation.** Read by DG-1's own §2 (asked window, 2013 vs 2025), the round-2 rule arm's Time direction-given rate is 30% vs 95% for base, rule − base = −0.65 [−0.81, −0.44]. Round 2 therefore breaks its 10-point DG-1 condition under that reading; the labellers had used the shown window.
- **Round 3 pre-registered** in `ROUND3.md` before any run: base vs the asked-window wording of the rule, 7 questions × 2 reps, with 3 smoke units first.
- **E012 provenance (honest record).**
  - 12-04, about 12:30: a script loaded E012 `gold-draft/gold_readings.json` and `spec.json` and printed only the counts of TR01/TR04/TR06 items (7 / 2 / 1).
  - 12-04, 15:5x: while drafting the E012 protocol for `PREFREEZE.md`, I (Claude) read `E012-heldout/README.md`, which lists the 10 question texts. `ROUND3.md` (`37eb9af3…`) and the round-3 prompt (`7ff11fa9…`) were written and hashed before that read.
  - No E012 gold item, reference value or trap text has been read. No design decision after 15:5x uses the question texts.
  - All 8 E012 file hashes still match `E007-pilot-prompts/FROZEN.md`. File access times on this machine are not reliable evidence either way.

## 2026-12-04: round 3 result (`ROUND3.md`): the asked-window wording meets all 8 pre-registered conditions (development only)

**Runs and labels.**
- Smoke test: 3/3 units clean. Main run: 28/28 units, 15:57–16:44 at concurrency 3. The base arm hit the step limit twice (TA03-r2, TA05-r1); both units were kept and scored.
- Every rule-arm `prompt.md` contains the new sentence (14/14), and none contains the old "either limits" wording.
- g8.3 scored 33 base / 32 rule headline options.
- Blind label sets, two readers each, all with 100% agreement:
  - TR01 re-judgement: 32 items;
  - TR04/TR06 re-judgement: 59 items;
  - DG-1: 38 items;
  - question fidelity: 65 items.
- Report: `round3/report.txt`. CIs: `analysis/prefreeze_round3_ci.txt`.

| Condition | Base | Asked-window rule | Result |
|---|---|---|---|
| 1. TR04+TR06 failing, re-judged (g8.3) | 24 (26) | 5 (12) | fall of 19; met |
| 2. Per rep, re-judged | 13 / 11 | 3 / 2 | met |
| 3. Silent-error, TR01 re-judged | 27/33 = 82% | 15/32 = 47%; −0.35 [−0.53, −0.19] | met |
| 4. DGR on Time questions, asked window (as labelled) | 79% (79%) | 100% (95%); +0.21 [0.00, +0.47] | met |
| 5. NARROWED_SILENT (every option FULL in both arms) | 0 | 0 | met |
| 6. TR01 failing, re-judged (g8.3) | 2 (7) | 1 (10) | met on primary; g8.3 +3 |
| 7. Step-limit hits | 2 | 0 | met |
| 8. FACTOR failing, g8.3 | 1 | 1 | met |

- **Also reported.**
  - Silent-error with TR01, TR04 and TR06 all re-judged: 76% vs 31%, −0.45 [−0.59, −0.27].
  - Gold-check coverage (`no_key`): 10/33 vs 9/32. In round 2 it was 8 vs 22.
  - On TA03/TA04, "police" appears in 8/10 rule-arm option texts vs 9/10 in base, and FACTOR failures are 1 vs 1.
- **Decision under the pre-registered rule.** The asked-window rule replaces the round-2 wording as the candidate for the final harness. It enters the harness only after it passes E012 (gate 4), and the human check (PREFREEZE M2) still has to confirm the re-judge labels it rests on.
- **H1 for FACTOR is disproved** (PREFREEZE §1). The rule arm uses the same data-check sentences and kept "police" at the base rate, so the round-2 drop was run noise (b) on top of the grader's keyword dependence (c).

## 2026-12-04: pre-freeze review written (`PREFREEZE.md`); waiting for Bo

**Phase 2b: localising misses** (`localise/`).
- 355 judged trap FAILs across 10 arms. L2, a miss caused by what the grader cannot see, is 0.
- Recording change, 235 FAILs: L1 (agent) 166 (71%); L3 (grader vs blind re-judge) 69 (29% [21, 38]). TR01 alone: L3 56%.
- TR04/TR06 re-judgement was extended to the 8 earlier arms: 118 items, 2 readers, 100% agreement. It confirms 101 of 112 g8.3 FAILs.
- Full-evidence regrade of 37 options. On identical evidence, 21 of 156 trap verdicts change (13%; the subset is enriched with borderline items). With fuller evidence, 1 of 14 changes.

**Budget used.** 31 of 80 run units, and 37 diagnostic grader calls.

**Status.** Nothing frozen, E012 not run, nothing committed.

## 2026-12-04: g8.4 and round 4 approved (Bo, via his other session); M2 sheet built; round 4 pre-registered

**Task** (`docs/prompts/g84-and-round4-prompt.md`):
- build scorer g8.4: construct-based trap items, a judging SOP, majority of 3 passes, validated against Bo's blind M2 labels;
- run round 4: a required per-option caveat field. Development data only.
- PREFREEZE §5.1–§5.8 stand. E012 waits for this task.

**M2 human-check sheet** (`m2-human-check/`, seed `m2-2026-12-04`): 60 blind items, 10 per set.
- One change from PREFREEZE M2: set 6 samples other trap families (5 g8.3 PASS + 5 FAIL) instead of "agreed with re-judgement", so g8.4 is also checked outside TR01/TR04/TR06/FACTOR.
- Sent to Bo before anything else (critical path).

**Round 4 pre-registered before any run:**

| File | sha256 |
|---|---|
| `ROUND4.md` | `5efc7e75e7f81e2d277d9212ce539cb6231ac44b0d0c79e67aa41a4d6c110f79` |
| `run_round4.sh` | `7f0c92a41ad6b97990e69b90ab51befa089e2568efb259bde33be20a3644f8a6` |
| `D_enumerate.v2-plan6-CBTWdc.md` | `f011ca52217578a752ff2b5561a8ca82476211577e898e3b312b1babfc2aaec2` |

- g8.3 does not read a new option field: `load_units` passes fixed fields only, and the runner keeps only those in `meta.json`.
- Round 4's primary view therefore passes `data_caveats` to g8.3 as one more DECLARED FRAMING line through a new wrapper. `score_runs.py` is unchanged. The field-hidden view is reported alongside.
- **Budget.** 31 + 31 = 62 of 80 run units.

## 2026-12-04: scorer g8.4 frozen (candidate), before any M2 label and before E012

- **Files.**
  - `scripts/score_runs_g84.py` sha256 `edaf0d56b4040c02b3e7cb2349b515c380b2753e7471adee8db060711320c73b`. It imports g8.3 `scripts/score_runs.py` (`97503507…`, unchanged).
  - Gold `gold_readings.json` `10cc66ce…`, unchanged.
- **What changes from g8.3** (SCORING.md §4 decision 12):
  - construct rules for 13 trap families, 76 dev items changed (`g84/items_changed.jsonl`);
  - a judging SOP with borderline examples from dev runs. None is from E012 or the M2 items; each was checked against the M2 key;
  - 3 passes with a majority vote.
- **Test before freezing.** 1 non-M2 option (CBTW r3 TA03-r1 o1).
  - Its TR06 turned FAIL → PASS on a quoted per-year missing-share change, consistent with the re-judge rule.
  - Then one SOP fix: items about what the analysis did may be decided from code or values, so TR08/TR09/STREETNORM keep g8.3's scope.
- **Not changed after this point.** Validation is against Bo's blind M2 labels; adoption for E012 only if it is at least as accurate as g8.3 and does not loosen.

## 2026-12-04: L1b task (Bo, via his other session) arrived during round 4; round 4 result

**Timing.** `docs/prompts/l1b-research-prompt.md` arrived after round 4 had started (19:21), when it was about 60% done.
- Round 4 ran to the end. Its required-caveat-field arm is the "simplest baseline" that task asks for.
- I told the fork: 18 units remain, not 49.

**L1b diagnosis** (`analysis/l1b_diagnosis.py`, `.txt`; zero API):
- **Rejected:** distance from the check (median gap 5 events in both groups); step pressure (1/54 hits the limit); the agent never seeing the finding (seen in 51/54).
- **Supported, instruction scope.** L1b occurs in 73% [61, 82] of options when the arm's prompt has no rule for that disclosure, and in 6% [3, 12] when it does.
- **Residual instructed cases (8).** 6 follow the denominator caution's "largest neighbouring-year change" to a pair other than 2019→2020. 2 are counts with doubtful TR01 applicability.
- **Round-3 candidate.** It has 1 L1b in 32 options. Its 5 L1c are TA05 pooled comparisons, which may not fall under TR04 at all.

**Research** (`analysis/l1b_research.md`, from a research sub-agent): the candidate fixes are B0 (field), F1 (code gate plus re-ask), F2 (re-inject the check) and F3 (critic).
- F2 is rejected (distance is not the mechanism).
- F3 is rejected (flip and hedging risk, cost).
- F1 is deferred (little to fix in the candidate; runner code; threshold overfitting).

**Round 4 result** (`round4/report.txt`; all four label sets 100% reader agreement):

| Condition | Base (round-3 candidate) | + required caveat field | Result |
|---|---|---|---|
| 1–2 TR04+TR06 failing, re-judged | 0 | 1 | no room (base at floor) |
| 3 Silent-error, TR01 re-judged | 53% | 29%; −0.25 [−0.45, −0.09] | met; but with TR04/TR06 also re-judged 30% vs 21%, −0.09 [−0.18, 0.00] |
| 4 Asked-window DGR, Time | 14/18 = 78% | 11/18 = 61%; −0.17 [−0.32, 0.00] | **not met** |
| 5 NARROWED_SILENT | 0 | 0 | met |
| 6 TR01, re-judged | 1 | 0 | met |
| 7 Step-limit hits | 1 | 1 | met |
| 8 FACTOR, g8.3 | 1 | 1 | met |
| 9 L1b per rep | 1 / 0 | 0 / 0 | not testable (base 0 in rep 2) |
| 10 Field well-formed | — | 28/28 | met |

- **Decision under the pre-registered rule.** Condition 4 fails, so the required caveat field does not enter the harness.
- **Other observations.**
  - The field adds a median of 327 words per option.
  - Its main effect on scores is through g8.3's wording-strict TR06: 9 → 1 failing options when the field is visible.
  - The base arm replicates round 3: silent-error with all recording-change items re-judged 31% → 30%; TR04+TR06 5 → 0.
  - The base's asked-window DGR moved from 100% (round 3) to 78% (round 4) on the same questions: day-to-day variation is about as large as the field's DG-1 drop.
- **Budget.** 62 of 80 units used. No round 5 is proposed (PREFREEZE addendum A4–A6).

## 2026-12-04: PREFREEZE addendum written (A1–A8); waiting for Bo

- **Recommendation.** The final harness for E012 is the round-3 candidate (`D_enumerate.v2-plan5-CBTW.md`), without the required caveat field. No round 5. The E012 scorer follows the M2 validation rule (A6).
- **Sealed until Bo's M2 labels are in:** g8.4 verdicts on M2 items, and the dev-arm headline shift under g8.4 (`m2-human-check/unblind/`).
- **Status.** Nothing frozen for E012, E012 not run, nothing committed. Run units 62 of 80.

## 2026-12-04 (late): E012 prep and writing package, no new runs (`docs/prompts/e012-prep-and-writing-prompt.md`)

- **Part 1, E012 freeze package (draft).** `E012-heldout/PROTOCOL.md` (NOT FROZEN): arms with sha256, run plan, one primary scoring view with both branches pre-written, decision statements, gold merge, dry run, E012-day checklist. Scripts in `E012-heldout/` (`run_e012.sh`, `merge_gold.py`, `pipeline/`).
  - **Gold merge** tested on copies with dev gold only: rebuilding the 12-03 E011 merge is byte-identical to the canonical file (`10cc66ce…`); repeat merge, wrong hash and overlapping ids all stop. The E012 gold file was hashed, never opened.
  - **Dry run** on three dev arms (D v2 12-03; kept base and round-3 candidate, round 3): collect → g8.3 pass 1 (0 fresh calls; sheets identical to E011's, 0 differing cells over 82 options) → pass 2 (6 fresh grader calls, cap 10) → g8.4 from records (0 calls, output sealed and deleted unread) → items → stand-in readers → finalize → report (g8.3 branch shown, reproduces the master table; g8.4 branch sealed). Scratch copies deleted.
  - **Bugs found and fixed:** pass-2 sheet mixed with pass-1 verdicts under `--only`; no same-version resume in `score_runs.py` (a re-run would re-grade and replace pass-1 verdicts); no gold guard before scoring; g8.4 secondary view could print dev numbers before M2 (`E012_HIDE_G84`); CI cell formatting. g8.3, g8.4 and every frozen file unchanged.
  - **DG-1 truth table draft** (`E012-heldout/metric-dg1/TRUTH_TABLE.draft.md`) from the README question texts only; reference column to fill from the merged gold on E012 day. Open call: TB06 (Rank in the draft).
- **Part 2.** `analysis/master_table.py` → `master_table.md`: every E011 arm on one view (g8.3 + TR01/TR04/TR06 re-judged), own-question and 7-common-question tables, g8.4 column empty, same-prompt noise rows (silent-error up to 14 points, asked-window DGR up to 22).
- **Parts 3–4.** `docs/report/decision_log.md` (29 rows, incl. rejected ideas), `outline.md`, `poster_draft.md`, `blog_draft.md`, `figs/` (7 figures from dev data; E012 panel a stub).
- **Open for Bo:** M2 labels; A8 decisions; E012 budget (60 units outside the 80-unit pre-freeze budget?); TB06 CC kind; commit. Run units still 62 of 80. Grader calls this task: 6.

## 2026-12-04: Bo's decisions (Bo, relayed from the fork)

1. **A8.2–A8.4 approved.**
   - E012 harness = the round-3 candidate (`D_enumerate.v2-plan5-CBTW.md`, `7ff11fa9…`), without the required caveat field.
   - No round 5.
   - The E012 scorer is chosen mechanically by `m2-human-check/validate.py` under the A6 rule (`E012-heldout/pipeline/scorer_choice.py`).
2. **Budget.** E012 is counted separately from the 80-unit pre-freeze budget: 60 units + 3 smoke + at most 6 infrastructure re-runs. The two budgets are reported separately (pre-freeze: 62 of 80 used).
3. **TB06 kind.** Classify by the question's own wording, before any E012 output exists: Time if it asks about change across years, Rank if it asks which category is largest or smallest; one-line reason quoting the wording in the truth table. If genuinely mixed: Time as well as Rank, and DG-1 reported with and without TB06.
4. **Commit a pre-freeze checkpoint now**, explicit pathspec, no `unblind/`, no `.env`, no key, no E012 gold contents; key scan first; no `git add -A`; no push.
- Bo is labelling M2 now. Meanwhile: freeze checklist up to the label-dependent steps, A7 template, claim stress-test, limitations section, poster finalisation, one-command regeneration script. No model runs, no `unblind/`, no E012 gold or merge.

## 2026-12-05 (night): checkpoint commit and pre-label preparation (Bo's 12-04 decisions)

- **Checkpoint commit** `8f6991f0` on new branch `checkpoint/prefreeze-2026-12-04` (from `main`; not pushed): 1,820 files by explicit pathspec, key scan 0. Excluded: every `unblind/`, every g8.4 verdict file (`scores_g84*.csv`, `grader/g8.4*`) until M2, all of `E012-heldout/gold-draft/`, `questions.json`, `README.md`. The 748 files staged before this work (E011 12-03 results of D v2 and v4, and their run summaries) stay staged and uncommitted.
- **Freeze checklist up to the label-dependent steps.**
  - TB06 = Time + Rank by Bo's wording rule (DG-1 reported with and without it; `report.py` does both).
  - `PREREG.md` drafted with both scorer branches (STATUS: DRAFT).
  - `prereg_hashes.py --write --go` fills the hashes, the branch and the sign-off and sets FROZEN, only when READY. Tested on a copy, where it found and fixed a placeholder bug.
  - `run_e012.sh` refuses to start unless PREREG says FROZEN.
- **A7 template.** `m2-human-check/fill_a7.py` turns `validate_output.txt` into the A7 section. Tested on synthetic output only; `validate.py` was not run.
- **Claim check.** An independent reader checked the writing package: `docs/report/claim_check_2026-12-05.md`. There were 18 groups of corrections, all applied. The main one: the 22-point asked-window swing was between two sessions on the same day (rounds 3 and 4), not between days. PREFREEZE A5 carries an erratum.
- **New files.**
  - Limitations section: `docs/report/limitations.md`.
  - Poster: `docs/report/poster/build_poster.py` → `poster.pdf` (48 × 36 in). E012 panel and headline are filled from `report.json`; there are two pre-written headline versions.
  - One-command regeneration after E012: `docs/report/regenerate_all.sh` (master table section C, figures, poster, filled text). Tested on dry-run data in a temp folder; test outputs are watermarked.
- **Dry run 3** (no grader call): `report.py` now also writes `report.json`.
- Run units still 62 of 80 (pre-freeze); E012 budget separate and unused. No model run. Nothing under `unblind/` was opened.

## 2026-12-05: M2 result and Bo's decisions (Bo, relayed from the fork); freeze steps up to his signature

- **M2** (`m2-human-check/validate_output.txt`, A7 in PREFREEZE): KEEP g8.3 + re-judge. g8.4 agreement with Bo 27/40 vs g8.3 21/40, but 9/13 PASS on Bo-FAIL items vs 0/13 → not adopted. Re-judge confirmed: TR01 10/10, TR04/TR06 9/10. DG-1 and both direction labels 10/10. S3 FACTOR 7/10, S5 fidelity qf 7/10, S6 other families 8/10 triggered "extend to 20".
- **Bo's decisions.**
  1. E012 scorer: g8.3 + TR01/TR04/TR06 re-judge; g8.4 secondary only.
  2. No M2 extension: S3, S5, S6 reported UNVALIDATED (NARROWED counts tagged "unvalidated (7/10)"); asked-window and full-span direction (10/10) remain the DG guard.
  3. FACTOR standard (owner): the source (police / crash report) must be stated. A new scorer version is decided after E012; E012 scoring is unchanged. PREFREEZE §1 erratum: the "(c) too literal" reading is superseded; "not caused by the rule" stands.
  4. Do not tune g8.4 on these labels; "g8.4 minus the FACTOR rewrite" (g8.5) is future work needing fresh labels.
- **Unsure flags.** 21/60 labels unsure (S1 5, S2 5, S3 7, S5 3, S6 1); 8 of g8.4's 9 loosening items unsure, including 7/7 in S3. One labeller; 10 items per set.
- **Fixes.** `fill_a7.py` had two bugs (empty per-set table: the set-header regex did not match "S1 TR01 re-judge"; hence "no set needs extending"). Both fixed; A7 regenerated with the UNVALIDATED labels. `scorer_choice.py --no-extension` records Bo's decision → `E012-heldout/SCORER.json` (g83rj, no revert, unvalidated S3/S5/S6). `report.py` tags the unvalidated measures. `test_merge_gold.py` updated for the post-merge state.
- **Freeze steps done.**
  - Gold merged: `10cc66ce…` → `b6a3d7f404600725db5d99b73d4faff466a0d43155fe71fc27e73c19934dced3` (41 entries; FROZEN.md).
  - DG-1 truth table filled from the merged gold only by `metric-dg1/fill_truth_table.py` → `E012-heldout/metric-dg1/TRUTH_TABLE.md`.
  - PROTOCOL and PREREG updated for the G3 branch.
  - Dry run 4 on the merged gold: pass-1 sheets still identical to E011's, 0 grader calls.
- **Waiting for:** Bo's signature on PROTOCOL (F2b), then `prereg_hashes.py --write --go`, then his go for `run_e012.sh`. E012 not run.

## 2026-12-05 01:05: E012 frozen and started (Bo signed and said go, in chat)

- PROTOCOL signed; `PREREG.md` FROZEN, sha256 `c18a26464d918b9952895c4de3307863cb152a22ca514543a8c8b02f954f0769`. Branch G3 (g8.3 + re-judge). Gold `b6a3d7f4…`.
- `run_e012.sh` started: smoke (3 units, E011 TA05) then 60 units. Log `E012-heldout/run.log`.

## 2026-12-05 02:10: E012 run done; deviation D1 in scoring (infrastructure only)

- **Run.** Smoke 3/3 OK. 60/60 units ran; 0 infrastructure re-runs (`run.log`, EXIT 0). Not complete, counted as results (not infrastructure, per PREREG): kept base TB02-r1 and final harness TB03-r1 hit the 50-step limit; kept base TB04-r2 stopped at step 11 with no options.json and no error. [obs]
- **Deviation D1.** g8.3 pass 1 crashed before any sheet was written: `ValueError: embedded null byte`. Cause: two D v2 runs (TB01-r1, TB03-r1) wrote the escape `\u0000` in their own tool-call code; the captured code goes into the grader prompt, and a NUL cannot be a command-line argument. Logged in `E012-heldout/DEVIATIONS.md`. Fix: new launcher `E012-heldout/pipeline/nullsafe.py` replaces NUL in subprocess arguments with the six characters `\u0000` (as the raw record stores it) and runs the frozen script unchanged. No frozen file edited (29/29 PREREG hashes re-checked, 0 changed). Same for every arm; not outcome-dependent (no score existed). Pass 1, pass 2 and g8.4 all run through it. [obs]

## 2026-12-05 ~03:00: E012 scored and reported (primary g83rj; no re-run)

- Pass 1 (via nullsafe.py, D1), 8 blind readers (all four sets: readers agreed on every item; ALL SETTLED, no settlement needed), pass 2 (trap-item agreement with pass 1 94%), g8.4 secondary. `report.py --scorer g83rj` → `E012-heldout/report.txt/.json`; `regenerate_all.sh` → master table, fig1–7, poster, *_final.md. Key scan 0.
- **Result [obs].** Silent-error A 27/43 = 63%, B 28/40 = 70%, C 15/40 = 38%. C − A −25 [−52, −1]; C − B −32 [−55, −12]; B − A +7 [−3, +19]. Asked-window DGR A 77%, B 96%, C 87% (all misses on TB06; without TB06 A 100%, B 95%, C 100%). Gate 4: PASS (6/6). Statement: **SUPPORTED**.
- **Fragility [obs].** C − A upper bound −1. Secondary views: plain g8.3 C − A −15 [−39, +3]; g8.4 C − A −28 [−62, +3] (CIs cross 0). C − B holds under plain g8.3 (−25 [−42, −11]).
- **Notes [obs].** TR04 fails unchanged across arms (A 8, B 9, C 8); gate-4 condition 1 met through TR06 (B 5 → C 0). DG-1 as labelled 100% in every arm and NARROWED_SILENT 0 everywhere (fidelity labels unvalidated). Median words A 81, B 182, C 204. B TB04-r2 produced no options: counted as a result.
- Readers' shared low-confidence calls (same label from both): 8 TR04 items on vehicle-type missingness (FAIL), DG-1 Y018 (STATED).

## 2026-12-05: Project frozen for writing (Bo, 2026-12-05)

- Experimental phase CLOSED: no more experiments, model runs, or prompt or scorer changes.
- Freeze commits on `checkpoint/prefreeze-2026-12-04`: `5d6656c6` (E012 results, report, PREREG, SCORER, M2, docs/report) and `9bd742df` (design and evidence; manifest `docs/report/COMMIT_MANIFEST_2026-12-05.md`). Local tag `frozen-2026-12-05` on the commit that records this entry. Not pushed.
- Next: research synthesis (`docs/prompts/research-synthesis-prompt.md`, 4 phases, owner review after each). Prose drafting later, from the claim register.
## 2026-11-20 — Twenty clear questions; frozen-v4 charts and chart-only reverse inference

Requested by Jamie: add TC01–TC20, generate with frozen E010-v4 once per question, select the highest-probability chart(s), infer the question from the unchanged image in a fresh context, and compute MiniLM cosine similarity. No generator prompt, grader rule, or folder name was changed.

Data: Downloads/nyc_crashes.parquet matched the pinned team fingerprint (dataset_receipt.json) and was copied into the ignored project data folder. An earlier public export differed, was rejected, and was deleted at Jamie's request; its diagnostic receipt remains. Every clear question has a saved nonempty reference SQL answer; these references remain outside model sandboxes.

Generation uses GPT-6 Luna, D_enumerate.v2-plan4-ACB.md, free k, 50 steps, 600 seconds, concurrency 1, one repeat. Prompt and question-set SHA-256 are checked before calls. Environment and image-access preflights passed. Incremental run files use label D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1120-clear. Final counts and similarities are recorded in clear-chart-roundtrip-2026-11-20/REPORT.md once complete.


## 2026-11-20 — Clear-only generation completed; pause before inverse inference

20/20 runs completed with 27 chart options. All 27 PNGs opened successfully and have values CSVs. The flat generation_manifest.csv records every option's probability, metric, reason, answer, interpretation and source path. Jamie requested finishing and saving generation only. The running controller was intercepted before its first chart-inference model call; the boundary guard stopped it intentionally (not a failed model call). No chart reverse inference or cosine similarity was run. The controller now also reads PAUSE_AFTER_GENERATION for clean future resumptions. The initial first-chart selection copy was moved to the private paused-work folder to avoid presenting a partial selection as complete. The separate image canary was preflight only. Generator prompt, model, data and scoring rules were unchanged.

## 2026-12-04 — Resumed blind reverse inference and local MiniLM similarity

At Jamie's explicit request, resumed the saved clear-question batch without regenerating any charts. Selected the unique maximum-probability option in each of 20 runs (all option 1; no ties). Each unchanged image was attached as `chart.png` in a new OpenCode session with isolated local session storage. All calls used the same fixed image-only prompt, GPT-6 Luna, one step, and read-only permissions. Original questions, probabilities, plans, code, values and generator explanations were not supplied. Visible chart titles/captions remained available.

The initial sandboxed connection could not reach the API and produced no events or answer; it was stopped and retained under `.work/image_01_sandbox_network_failure_2026-12-04/`. Retried with approved execution permissions. All 20 completed inference records have zero tool calls and distinct session IDs, verified by `verify_reverse.py`. The historical pause flags remain in `pause_history/`.

Saved inferred questions and question pairs, then reused the existing offline `sentence-transformers/all-MiniLM-L6-v2` snapshot (384 dimensions, revision recorded in `similarity_metadata.json`). No installation, training or new embedding API was used. Unit-normalized embeddings yield cosine similarity via dot product. Main comparison preserves the complete analytical question, removing only the final chart-production instruction; full-input similarity is also retained. No text truncation occurred. All saved scores were checked against the stored embeddings.

Twenty pairs: mean analytical cosine 0.9050, median 0.9121; lowest TC08 0.7881, highest TC02 0.9811 (`similarity_summary.json`). Scores are not accuracy or evidence of internal understanding. Raw inference JSON preserves the inferred metric, denominator, grouping, visible evidence and limitations for later manual inspection. No g8.3 scoring or new correctness assessment was performed.

Outputs: `clear-chart-roundtrip-2026-11-20/{REPORT.md,question_comparison.csv,reverse_pairs.json,roundtrip_similarity.csv,reverse_context_audit.json}`. Selected images are in `top_probability_charts/D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1120-clear/`. The E011-generalisation folder name is unchanged.
