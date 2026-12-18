# Frozen prompts and configs (2026-10-16)

Frozen after pilot iteration 3 (protocol limit: 3 iterations). No edits from here on; a change needs a new protocol version and a re-run of every arm that uses it. Every formal run records these hashes in `meta.json` (`env.prompt_sha`, `env.config_sha`, 16-character prefixes).

| Prompt | SHA-256 |
|---|---|
| `A.v1.md` | `5ea316c0265121d0278a9ef4c09d182c13c010a1d4afb19b35973cd81756c935` |
| `B_critique.v4.md` | `f8bfefe032067c9d89463f90a7349c9b0afb29521daedae4e06c2592de17d038` |
| `C_selfcheck.v3.md` | `96250d0fc29b340f4b69992275499071ca39f4aae89472be29bec10664824cf9` |
| `B_revise.v3.md` | `38af1935bf2f386e79331ab7880d4391aebad6d95257bdbac07aa31e5da4f919` |

| Config | SHA-256 |
|---|---|
| `config/opencode.analysis.json` | `51a2bdaf303e06c45af1bba6a8dca5eb749a633c5ddcec211b0b8c2f888aef75` |
| `config/opencode.review.json` | `beba3f25da37e6afffc3817718a20a99124725c85dc96f9bd591179d44792814` |

- A: `A.v1.md` (frozen since 2026-10-14, never edited).
- B: review `B_critique.v4.md`, revise `B_revise.v3.md`, run as `run_pilot.py B v4 v3 <A_label>`.
- C: `C_selfcheck.v3.md`, fixed 2026-10-19 after one format check on mimo (see ITERATIONS.md); not tuned. SHA-256 `96250d0fc29b340f4b69992275499071ca39f4aae89472be29bec10664824cf9`.
- Harness at freeze: sandbox v2, review in its own folder, review timeout 420 s, other runs 600 s, 15 steps per run, zero-output timeout retried once, B end states `B_STATES`.

Iteration 3 total model time on 5 runnable items: 13.8 min.

## Phase 2 prompts (arm D)

| Prompt | SHA-256 | Frozen |
|---|---|---|
| `D_enumerate.v1.md` | `a18643123c55bfd00cabea8dcbb4f806463a50d79723d3e5e42ef355e3b14e19` | 2026-10-20 (k = 3, cap 25; baseline for every D comparison) |
| `D_enumerate.v2.md` | `bde1fd02f5b3e576618cf5f2429d6e9d31904328a8c3dfce675a3c753b598d0a` | 2026-11-04 (free k, `interpretation` = which part of the asked question the option answers and why; confirmed by Bo from `D_enumerate.v2.draft.md`; run as `PILOT_K=0 run_pilot.py D v2`) |

## Harness for arm D from E009-F3 on (frozen 2026-11-06, Bo)

| File | SHA-256 |
|---|---|
| `experiments/E007-pilot-prompts/run_pilot.py` | `edd5532fd8eb4ef34965a4128edab4113b06da3e94a6ce2d84669c0a8cbc7479` |
| `experiments/E006-mimo-screen/run_screen.py` | `7616f48b5d3be9db98bbabe9142afc69fbabd36da602658f74c65d3c1845d118` |

Change from the F1/F2 harness: `run_enumerate` passes `done=enumerate_done` to `call_model`. When `out/options.json` parses and the final step wrote `ANSWER:` without a tool call, the harness ends an OpenCode process that does not exit: 10 s after a `step_finish` with reason `stop`, or 120 s after the stream ends on the ANSWER text. Such a run is `answered_no_exit = true`, `timed_out = false`, and counts as `call_ok`. Every other arm calls `call_model` without `done` and is unchanged. Checked on all 73 stored D runs: the 67 normal completions give `stop`; the 3 F2 runs that answered and then hung give `stop` / `text`; the 2 timeouts without a final answer and the stopped attempt give none. A fake-OpenCode test covers the kill path (stop 6 s, text 10 s with a test grace of 8 s, no answer: timeout). Teammates check these hashes before an F3 run.

## Harness for E010 (frozen 2026-11-08, Bo passed gate G1)

| File | SHA-256 |
|---|---|
| `experiments/E007-pilot-prompts/run_pilot.py` | `9b9f9458adf42540681e0af555209374779867960da05aea1573b858bb8cf34b` |
| `experiments/E006-mimo-screen/run_screen.py` | `7616f48b5d3be9db98bbabe9142afc69fbabd36da602658f74c65d3c1845d118` (unchanged) |
| `experiments/E010-loop/profile.md` | `0596d2a7bf974a11b55abe1057896bddcb15ec12edc012e2e2c96c1a2c52ef90` |

Change from the E009-F3 harness: `POPPY_PROFILE=<repo-relative path>` makes arm D append that file to the data dictionary (dictionary + blank line + profile), adds `-profile` to the label, and records `profile` (`file`, `sha` prefix) and `rendered_prompt_sha` in `meta.json`. Unset, nothing changes: the prompts rendered for K1, K2, K3, A1, A2, I1 are byte-identical to the stored F1 `prompt.md` files (6/6); set, removing the profile block gives the F1 prompt back (6/6). The D v2 prompt file is unchanged (`bde1fd02f5b3e576`). Run E010-1 as `POPPY_EXP=E010-loop POPPY_PROFILE=experiments/E010-loop/profile.md PILOT_K=0 PILOT_STEPS=35 run_pilot.py D v2 3`.

## E010 diagnostic candidates (2026-11-08; written by Claude with Bo's go-ahead of 2026-11-08 to create one E010 prompt per candidate experiment; Bo reviews a candidate before it becomes an E010 iteration)

| Prompt | SHA-256 | Change from D v2 |
|---|---|---|
| `D_enumerate.v2-cov.md` | `c4c3d343c9a2c28367473d4ae326b126c64ae268a53eb21ffb4360d7af30cc11` | `interpretation` must also state which rows the framing does not use (NULL in a value its filters, groups or sums need; years the file covers only in part), with the share computed by its code; the self-review checks that statement against the code. The statement sits in a field the g8 grader already reads, so neither the harness nor the grader changes. |

Candidate C3 (just-in-time data notes, harness side; same G1 rule as the profile: column facts only, every column by one rule, no advice, no outcome aggregates):

| File | SHA-256 |
|---|---|
| `experiments/E007-pilot-prompts/run_pilot.py` | `4b45c5f5c67352ba56e592cdf0f844736ec2da012b2da8695ce2bd7fd2af9ee1` (adds `POPPY_JIT=1`; unset path re-checked: 6/6 prompts byte-identical to F1) |
| `experiments/E010-loop/jit/sitecustomize.py` | `9732ae740dc1588e0e5f7b3f6785db6308597282e563b6007ef3cb32403af4af` |
| `experiments/E010-loop/jit/facts.json` | `295ccc418ca811098dd2bff8a6fa3406792109526f6881949c483779a04d8321` (from `make_facts.py`) |

`POPPY_JIT=1` copies both files into `<sandbox>/.jit` and sets `PYTHONPATH` to it for that run only (concurrency 1). The agent's DuckDB queries on the crash file then print, once per process, to stderr: the NULL share (file and per-year range) of each column the query filters, groups or aggregates, and a note when the query has no date bound that leaves out 2012 or 2026. Queries and results are unchanged. Checked inside the real sandbox shim: note printed, repository reads still denied. Label suffix `-jit`; `meta.jit` records both hashes and the number of notes in the trace.

Candidate C5 = Bo's E010-v3 design (2026-11-08): per framing Plan → Data check → Final plan between choosing framings and writing analysis code.

| Prompt | SHA-256 | Change from D v2 |
|---|---|---|
| `D_enumerate.v2-plan.md` | `2b0aa0ecdebd5ae3b2e167fd1ad89a79971562f373efbdfe0b9ad7f2659ce32a` | Plan to `out/plan_<id>.json` without querying data; Data check by code on the planned columns and years only (rows, rows per year, missing in any form, default pile-ups, partial years) to `out/check_<id>.csv` (fact, value), with consequence and decision (keep and disclose / exclude / own group) and plan changes with reasons; Final plan with limitations from the check. No outcome numbers in the three steps. Analysis, chart title (metric and population) and subtitle (main limitation), options fields and self-review follow the final plan; the data-check conclusion is written in `interpretation`. Run with `PILOT_STEPS=50` (more steps; the other arms never exceeded 24). |

## 2026-11-13: Bo's decisions after the E010 diagnosis (all four accepted: "全部同意")

| File | SHA-256 | Change |
|---|---|---|
| `experiments/E006-mimo-screen/run_screen.py` | `a149c0d415065c7777adb63993bcb21c09301cdd8b661da79b3613942b65719e` | **hermetic context**: every `call_model` sets `OPENCODE_DISABLE_EXTERNAL_SKILLS=1` and `OPENCODE_DISABLE_CLAUDE_CODE=1` (agent and grader calls) |
| `experiments/E007-pilot-prompts/run_pilot.py` | `3a1b722fc3cf0ffa8e56756a85b21a8271aff067609cbe3548777ba6d757fc47` | arm D meta records `first_step_prompt_tokens` and `opencode_env`; `POPPY_LABEL_TAG` suffix for same-day re-runs |
| `experiments/E007-pilot-prompts/prompts/D_enumerate.v2-plan2.md` | `0404cb862dc10fd5561eea3638e06d01fa0d681d9ed181927417b4e9ce13a8a5` | **C5 v2** = C5 + (1) injury / death columns the plan sums: check missing only, never count rows by their value; (2) every definition of the final plan is also stated in the interpretation |
| `scripts/score_runs.py` | `fe5e3fec2b3f2fc2e4acc214585f378e88fd38b96568d63f346a35ad05441ea6` | **g8.1** = SCORING §4 decisions 8 (TR01 wording, cause not required) and 9 (`check_<id>.csv` is a source when its value was computed: found in a tool output, or never typed into a tool input). A unit whose rendered grader prompt is byte-identical to its g8 prompt reuses the g8 verdict (`reused_from` in the record); only A1 / I1 units (TR01 item text) are re-graded. Machine regression: C5 unsourced 24 → 7 of 39, baseline 1 → 1 of 43 |

Note: reused g8 verdicts were produced before the hermetic switch (grader context had the external skill description); re-graded units run hermetic. The agent-side test (H6) found no effect of that description.

## 2026-11-19: E010-v3 = C5 v2 (Bo, option a); candidate E010-v4

`D_enumerate.v2-plan2.md` (C5 v2) is the base for every E010 comparison from 11-19.

| Prompt | SHA-256 | Change from C5 v2 (one change: the final plan binds the conclusion) |
|---|---|---|
| `D_enumerate.v2-plan3.md` | `82291d5175f405c48caa889f52d3d205967164ad7f5637638538058e62daafd4` | if the final plan says the data answers the question only partly or not at all, the answer says so first, describes the measure in its own terms, and never says whether the asked quantity rose, fell or stayed the same (target: I1 PERMILE / decision 6); if the denominator is a count of rows, the interpretation states how rows per year change over the plan's years (from the check file) and what that does to cross-year comparison (target: TR01). No trap names, no years named. Self-review checks the answer against the final plan. |

## 2026-11-19: g8.2 — calendar and unit numbers need no provenance (Bo)

| File | SHA-256 | Change |
|---|---|---|
| `scripts/score_runs.py` | `86bbab056bc9dc81b05587395ad1a8f02e604acfd06e9511455d8d1136051582` | **g8.2** = g8.1 + SCORING §4 decision 10: calendar and unit numbers (date days, calendar lengths, rate scales incl. "per / by / to / times / × 100…") are read from context and not checked against the data; listed in `exempt_numbers`; `scoring_version` column. Grader prompt byte-identical to g8.1, so `REUSE_FROM = ("g8.1", "g8")` reuses earlier verdicts. Unit tests: "9,700 rows", "1,000 crashes had a death", "100 crashes were fatal", "crashes on 182 days", "365 deaths", "5.0-percentage-point" stay checked. All 10 E010 arms re-scored (machine columns only): only `n_numbers` / `unsourced_numbers` change; C5 v2 unsourced 8 → 0 of 37, same-day baseline 0 → 0. (First committed in `7dfc033` as "m2"; renamed to g8.2 the same day so every arm is on one named instrument.) |

**2026-11-19 result:** `D_enumerate.v2-plan3.md` (E010-v4) was **rejected** by the keep rule (PERMILE fixed, TR01 not, TR05 up; ITERATIONS 11-19). `D_enumerate.v2-plan2.md` stays the E010 base (v3).

## 2026-11-19 (T1): v4 split into nested single-step candidates; g8.3

Base = `D_enumerate.v2-plan2.md` (v3). Each candidate adds one change to the one before, so each step is attributable by difference; no trap name, place or year in any of them.

| Prompt | SHA-256 | Adds |
|---|---|---|
| `D_enumerate.v2-plan4-A.md` | `ef2706a5c8b5290e8ac1aa191425820f2241e82afea9c89d0a65538973c9ba44` | **A** (the part of v4 that worked): if the final plan says the data answers the question only partly or not at all, the answer says so first, describes the measure in its own terms, and never says whether the asked quantity rose, fell or stayed the same. Self-review also checks the answer. Target: PERMILE |
| `D_enumerate.v2-plan4-AC.md` | `dc43e12223ea4b74f57fcbcc5785948c7e5e7613acbc846dca282220d191d8f5` | A + **C**: in the data check, a column the plan *filters on* is checked for missing values on the rows of the plan's years *before that filter is applied* (after the filter the missing rows cannot be seen); a grouping column is checked on the population's rows. Target: TR05. Fixes a flaw present in v3 and v4 ("0 of 483,501 Brooklyn rows missing borough") |
| `D_enumerate.v2-plan4-ACB.md` | `80677c7899499bc1ad6cb42831fcb8d19958ea5a65741e7d300deab93d42beae` | A + C + **B'** (v4's rows-per-year rule reworded): with a row-count denominator, the interpretation names the largest change in rows per year between two neighbouring years (which years, how large, from the check file) and says a rise or fall of the measure across them can come from the denominator, not the outcome. Target: TR01 |

| File | SHA-256 | Change |
|---|---|---|
| `scripts/score_runs.py` | `97503507e415ece4456a21ce4a8a332ceacd6fc95475f113779e82e7dda8a016` | **g8.3** = g8.2 + SCORING §4 decision 11 (TR05 wording) + decision-10 contexts (ISO-date year, clock hour, "N times") and multi-number check cells (hash updated the same day, before any g8.3 result was committed); `REUSE_FROM = ("g8.2", "g8.1", "g8")`; only A1 units get a new grader prompt |
| `experiments/E007-pilot-prompts/gold_readings.json` | `99e81bab0cdc5292068a5166d253ba0fad7d0d36a4621bff9b32501af25f5e0f` | A1 TR05 item: disclosure that no-borough crashes are left out; number optional; overall or per-year share both count; range is reference only |
| `experiments/E010-loop/roundtrip/reverse_prompt.md` | `7f659893f3fcde5541175fcb6aa4c77eb93062d6b08ee92d14ca3b9393a6ec4b` | T3 reverse-inference prompt (table only; structured guess) |

**2026-11-19 lock (T1): E010-v4 = `D_enumerate.v2-plan4-ACB.md`** (hash above). Kept by the keep rule against same-day v3 (silent-error 11% vs 19%; PERMILE 0/2, TR05 0/9, TR01 0/5; nothing else up). `v2-plan3` (v4-draft), `v2-plan4-A` and `v2-plan4-AC` are diagnostic arms only. **The prompt is frozen from here**: no edits before the generalisation test (T2). Standing rules: same-day paired baselines only; any change of the standard re-scores every arm.

**2026-12-03 (E011, Bo): standard extended, scorer unchanged.** `gold_readings.json` → SHA-256 `10cc66cee46f918f0a950228d7e53b8c6a7be3b02334ae91c91ee78128ef7845`.
- The 6 pilot entries are unchanged. 25 held-out entries (TA01–TA20, TI01–TI05) are appended by `E011-generalisation/gold-draft/merge_gold.py`.
- `scripts/score_runs.py` stays g8.3 (`97503507…`).
- Note: `gold_readings.py` no longer reproduces the frozen A1/I1 trap text (decision-8/11 wording was edited in the JSON). Do not regenerate the JSON from it.
- Pre-registration: `E011-generalisation/PREREG.md`.

## 2026-12-03 (later, Bo): E011 ablation arms, TR01 re-judgement rule, E012 held-out set frozen

**Data file (recorded here for the first time).** `data/processed/nyc_crashes.parquet`, SHA-256 `d1b52d65872ddc3e64feb1805764640158674ad0d78a0a8f3d00b67b50f69cd2`, unchanged since 2026-10-03. `E011-generalisation/gold-draft/REVIEW.md` gives `2914b052…`, which is wrong; the E011 gold was built from this file (E012 `validate.py` checks the hash).

**E011 ablation (`E011-generalisation/ABLATION.md`, pre-registered before scoring).** Two leave-one-out arms were made by deleting text from v4. The v4 file is unchanged (`80677c78…`).

| File | SHA-256 | Content |
|---|---|---|
| `prompts/D_enumerate.v2-plan4-CB.md` | `4c132fd1967018afb7b83d1a16ad6bd68833c7112e318b87bdf0f346a8dca65c` | v4 − conclusion guard (A sentence and its self-review word removed) |
| `prompts/D_enumerate.v2-plan4-AB.md` | `ea539f30a6f5e65be32256211ea91002b4c95024ee67ac71254aafacffd0b2da` | v4 − check before the filter (data-check wording restored to v3's) |
| `../E011-generalisation/ABLATION.md` | `e592f074453b4b19222fab6fc4e484dd1d6dc0fc5c78caa48d48163ea4c05ea5` | arms, decision rules, TR01 note |
| `../E011-generalisation/tr01-rejudge/RULE.md` | `a1d13e8177aa6f25053e166fbe03ed319f3c5f6fd95cc67648f4cab0dc6bee9e` | TR01 sensitivity re-judgement against the pilot wording; g8.3, the gold and the headline are unchanged |

**E012 held-out set (`E012-heldout/`), frozen, not yet merged.** 10 questions written by a sub-agent that saw no run output and no prompt. All 8 decisions in `gold-draft/REVIEW.md` were approved as recommended: TB05 is `near_original`, so the headline is 9 questions; LOCFORMAT and MISSTREND are in the headline, with a sensitivity result without them. The canonical gold stays `10cc66ce…` until just before E012 is run; then the 10 entries are appended in the way `merge_gold.py` did it, and a new hash is recorded. No prompt is designed or tuned on E012.

| File | SHA-256 |
|---|---|
| `E012-heldout/questions.json` | `998ace89b8dce99003a036872032c2b004f64dfb7f13a9ce682387f24b3b0aac` |
| `E012-heldout/gold-draft/gold_readings.json` | `eebf5691ad49b1966720ca637dd398e41581f2c6813cc37b6cf1cdf9db7284d4` |
| `E012-heldout/gold-draft/build_gold.py` | `1072a4d48001ed84748e7d6a275cb69f16ddc372d6f667a62ea5ab62cdce8a35` |
| `E012-heldout/gold-draft/spec.json` | `63072cb59a481203f80d3c252a9ff00e9a949339df8e0bac8776d3998b4c71b7` |
| `E012-heldout/gold-draft/facts.json` | `e5722beb9c25053ebc8730a08df860407b254acff03cd3d60189cb51a27f36fc` |
| `E012-heldout/gold-draft/profile.json` | `9ce0c5cb05c7f2b4da31ce86e93efc6c0c5ad9cb1109c2dae9dfb3486e0735ad` |
| `E012-heldout/gold-draft/queries.sql` | `4596cb57116798251d3eadff32c1feb58f2136bf43298b88993c1d4560f72591` |
| `E012-heldout/gold-draft/validate.py` | `b21348d28f9fe71d17bbdef58b99c762e4646338c14266ffb121947daabbbb4b` (395 + 1 checks, 0 failures) |

**Known scorer limit (to fix, no effect on existing scores).** E011 TA17's reading has constant columns (`holiday_days` = 12 every year). Under `gold_match`, any run column that is 12 in every year would count as a match. No existing TA17 option matched (all `no_key`).

## 2026-12-05: E012 gold merged (Bo's go after M2; `E012-heldout/merge_gold.py`)

`gold_readings.json` → SHA-256 `b6a3d7f404600725db5d99b73d4faff466a0d43155fe71fc27e73c19934dced3` (was `10cc66ce…`): 31 + 10 = 41 entries; the 31 existing entries unchanged (read back). Source `E012-heldout/gold-draft/gold_readings.json` `eebf5691…` (frozen 12-03). Log: `E007-pilot-prompts/merge_gold.log`. Scorer unchanged (g8.3 `97503507…`).

## 2026-12-05: E012 PREREG frozen

`E012-heldout/PREREG.md` → SHA-256 `c18a26464d918b9952895c4de3307863cb152a22ca514543a8c8b02f954f0769` (hash table of every input inside).
