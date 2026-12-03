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
