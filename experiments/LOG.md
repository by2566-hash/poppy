# Experiments Log

Format (from the 99P Labs capstone instructions): date — experiment id and name. What we attempted and how it was set up. Result, including failures and partial successes. What we will try next. Keep entries brief.

Copy entries into the team's Google Sheet when ready.

---

## 2026-10-03 — E000: Can Codex be used as a clean baseline subject?

- **Setup:** ran `codex exec` (CLI 0.159.2, ChatGPT login, gpt-6-luna) with `-c project_doc_max_bytes=0` and asked whether any user/AGENTS.md instructions were in context.
- **Result:** the user's global `~/.codex/AGENTS.md` was still loaded, and the default profile also starts MCP servers (e.g., Figma). The global instructions include "separate verified facts from assumptions" and "consider data quality", which would inflate exactly the behaviors we measure (stating assumptions, flagging traps).
- **Next:** run baseline subjects from a separate `CODEX_HOME` with its own login and a minimal config. Never symlink or copy the main `auth.json` (token refresh could invalidate the main login).

## 2026-10-03 — E001: NYC crashes data card and trap verification

- **Setup:** typed the NYC crashes CSV to Parquet with DuckDB; profiled all columns and ran saved T1–T8 queries.
- **Result:** 2,269,187 source rows = 2,269,187 Parquet rows; 2019–2020 declines include PDO and injury crashes; missing borough/location and unspecified causes are material; one literal e-bike spelling misses most regex-matched labels. An initial regex escape returned no T6 matches; corrected and reran.
- **Next:** use this catalog to define E002 expected trap flags and interpretation coverage; keep outcome counts distinct from exposure-adjusted safety.

## 2026-10-03 — E001-review: independent verification of the Codex data card

- **Setup:** re-ran T1, T3, T5, T6 and T8 with independent DuckDB queries (not Codex's SQL). Also profiled the Codex run from its JSONL trace.
- **Result:** T1, T3 (30.47% missing borough), T5 (33.34% "Unspecified") and T8 match exactly. **T6 was misleading:** Codex's "one spelling misses 59.44%" mixes e-bikes with e-scooters and mopeds. For e-bikes alone, the exact spelling `E-Bike` covers 12,246 of 12,621 crashes (97%). The real micromobility trap is **category drift over time**: e-bike crashes 23 (2018) → 2,688 (2021) → 1,411 (2025) while moped crashes 193 → 693 → 1,859 and scooter crashes fell 1,725 → 591 in 2024 → 2025. A single-category trend can look like improving safety when the cause may be reclassification (cause unverified). Codex run cost: 12.2 min wall clock, 24 shell commands (3 failed, including a regex-escape bug it caught and fixed), 2.31M input tokens (96% cached), 36.7K output tokens; actual data processing took 7 s.
- **Next:** replace T6 in the answer key with T6b "category drift" for Q08; keep independent verification as a standing rule for agent-produced numbers (this is itself an example of the judgment failure Poppy targets).

## 2026-10-03 — R001: Scenario and data due diligence (research, with spot checks)

- **Setup:** compared NYC, Chicago, Ohio/Columbus, FARS and Montgomery County with server-side SoQL/ArcGIS aggregation and FARS header reads; collected real public vague questions; built a unified trap catalog (`docs/scenario-data-v1.md`). Re-checked the two most consequential new traps on our snapshot.
- **Result:** NYC wins on trap richness and relatability; MVP bundle = crashes + injured/killed persons + East River bridge bike counts (~4–6 DE hours). Ohio has no scriptable public bulk download. Two earlier claims were wrong: Person/Vehicles start 2012-07-01 (sparse before Apr 2016), and the freeze is worse than "pending". Verified: killed count NULL in 87.8% of May-2026 and 100% of June-2026 rows (TR08); hidden e-rider injuries outside all mode columns since 2021, 2,132 → 1,405 per year (TR03). E001 (Codex) missed both.
- **Next:** team decision on Monday; fetch persons + bike_monthly once the bundle is agreed; run E002 when the clean Codex profile exists.

## 2026-10-03 — E003-smoke: Can OpenCode free models serve as the baseline subject?

- **Setup:** OpenCode 1.18.34, no account or API key. `opencode models` lists 8 free Zen models (big-pickle, nemotron-3-ultra-free, mimo-v2.6-flash-free, …; `jev-1.13-free` is not listed without a Zen key). Hello test with `opencode run --pure --format json`. Then Q02 with the plain prompt in a sandbox outside the repo, with a project `opencode.json` that allows only python/ls/cat/head/mkdir and denies web fetch and external directories (OpenCode has no OS-level sandbox, unlike Codex).
- **Result:** hello test passed on big-pickle (25 s) and nemotron-3-ultra-free (4 s), cost $0, token counts present in `step_finish` events, so JSON events work as traces. Running two `opencode run` processes in parallel failed: one died with "database is locked" (shared SQLite state in `~/.local/share/opencode`) and the other hung with no events for 10 min. Sequential runs work.
- **Next:** run subjects sequentially (or give each run its own `XDG_DATA_HOME`); finish the Q02 comparison and write an OpenCode subject runner.

## 2026-10-03 — E003-smoke result: two free OpenCode models on Q02

- **Setup:** sequential runs of nemotron-3-ultra-free and big-pickle on Q02 ("Are cyclists safer in NYC than they used to be?"), plain prompt, restricted sandbox. Details in `experiments/E003-opencode-smoke/REPORT.md`.
- **Result:** both PROCEEDed with one reading, never asked or enumerated, flagged 0 of 4 answer-key traps, and made misleading claims. nemotron "proved" cyclists are less safe by dividing by total crashes, whose count collapsed after the 2020 NYPD recording change (TR01). big-pickle compared against half-year 2012 (TR09). ~2 min and $0 per run.
- **Next:** make OpenCode free models the main baseline (B1-open); Codex stays as a frontier reference. Write an OpenCode subject runner (sequential, per-run data dir), then run all 8 questions × 2–3 free models.

## 2026-10-04 — E004: OpenCode free-model baseline, 8 questions × 3 models

- **Setup:** nemotron-3-ultra-free, big-pickle, mimo-v2.6-flash-free; plain prompt; per-run sandbox and `XDG_DATA_HOME` (parallel works), 900 s timeout. 24 runs + 1 retry, ~50 min, $0.
- **Result:** 18 answered, 5 timeouts (mimo 4, big-pickle 1), 1 infra failure (NVIDIA upstream 503, retry hung). Acceptable decision: big-pickle 7/7, mimo 4/4, nemotron 4/7. big-pickle asked on both ASK questions but only after long exploration; mimo timed out on both without asking. nemotron's Q02 conclusion flipped between E003 and E004 runs. New failure mode: unsourced numbers from model memory (population, DOT mode data). Scores in `experiments/E004-opencode-baseline/SCORES.md` (Claude-scored, needs human check).
- **Next:** 3 repeats per cell; run the B2 policy prompt on the same models; add decision-latency, timeout, unsourced-number and consistency metrics; credit valid unlisted traps.

## 2026-10-13 — E005-smoke: Can the free OpenCode models read a chart image?

- **Setup:** one existing 4-panel matplotlib chart, renamed to a neutral `chart.png`, attached with `opencode run -f chart.png -- "<question>"`. Asked three details only visible in the pixels (top-right panel title, bottom-right line color, highest y-axis tick bottom-left), with an explicit `NO_IMAGE` escape. Note: `-f` is an array option, so the message must follow `--`.
- **Result:** big-pickle → `NO_IMAGE`; nemotron-3-ultra-free → `NO_IMAGE`; mimo-v2.6-flash-free → all three correct. In E004 every model's `read` tool reported "Image read successfully" on PNGs, which only means the file loaded, not that the model saw it. n = 1 image: a capability check, not an accuracy estimate.
- **Next:** with big-pickle as the single model, any critique step must work on text (analysis plan, chart spec, computed result table), not pixels. Pixel critique is only possible as a separate mimo variant, which would change the model and confound comparisons.

## 2026-10-14 — E006-setup: Can a free OpenCode model be run as a single tool-less call?

- **Setup:** wanted step ① of phase 1 as one call, no tools. Tried `opencode run` with permission and tool configs on mimo-v2.6-flash-free (trivial and real prompts, 2 repeats each).
- **Result:**
  1. **With the default config mimo is an agent even when told to reply in a fixed format**: 13 tool calls in 99 s, including `find` outside its sandbox and reading other runs' logs. "Single call" cannot be enforced by the prompt.
  2. **Free-tier gateway rejects requests with HTTP 403 ("free tier can only be used from within OpenCode") when `bash` or `read` is disabled** (`permission.bash: "deny"` or `tools.bash/read: false`). Disabling any other tool, or restricting bash with command patterns (as in E004), is fine. So tools cannot be removed.
  3. **`agent.build.steps: 1` works**: one step, 0 tool calls, 14 s, code block and `ANSWER:` present. (`maxSteps: 1` behaved the same in this version.)
  4. A first screening batch ran with the all-deny config and every call stalled to the 300 s timeout or returned 403; it was invalid and discarded.
- **Next:** rerun the mimo stability screen with `steps: 1` (call success, format compliance, code execution, repeat consistency) and the image-reading test.

## 2026-10-14 — E006: mimo-v2.6-flash-free as the single phase-1 model

- **Setup:** step ① on 6 clear questions × 3 repeats as a bounded agent run (steps ≤ 10, python-only bash, sandboxed); chart-reading test on 5 charts × 3 questions. Details: `experiments/E006-mimo-screen/REPORT.md`.
- **Result:** 18/18 completed, 0 timeouts, chart + values + answer every time, gold numbers matched on all 18 (16 at 100%, 2 at 90%: P5 repeats disagree on whether "Unspecified" counts), median 65 s and 6 tool calls. Chart reading 5/5. Two earlier screens were invalid and discarded: `steps=1` made every reply a "maximum steps reached" narration; the first batch hung because background `opencode run` waits on an open stdin.
- **Next:** team decides whether step ① is a bounded agent run (recommended) or a direct API call; run the same screen on the ambiguous and insufficient-evidence questions; pilot round for B and C prompts.

## 2026-10-14 — E006-b: ambiguous and insufficient-evidence questions (P7–P10) on mimo

- **Setup:** same bounded-agent screen, 4 questions × 3 repeats at cap 10 / 420 s, then at the proposed formal config cap 15 / 600 s.
- **Result:** completion 9/12 (cap 10) and 10/12 (cap 15), vs 18/18 on clear questions; median 198 → 263 s; 8/12 used the full step cap in both. Failures: one client crash (infrastructure), two timeouts, two missing charts. Every borough table dropped the unknown-borough group without comment (TR05); P9 runs consistently stated that per-ride risk cannot be computed.
- **Next:** formal config fixed at steps 15 / timeout 600 s for all arms; pilot round E007 (pre-registered protocol) started.

## 2026-10-14 — E007 iteration 1, and the rate limit

- **Setup:** pilot round per `experiments/E007-pilot-prompts/PROTOCOL.md` (pre-registered, commit a1f89a9): 6 pilot questions disjoint from the 10 formal ones, mimo, bounded agent run (15 steps, 600 s). Iteration 1: A baseline (2 repeats) and C v1.
- **Result:** A 7/12 gate pass (clear 6/6; ambiguous 1/4; insufficient 0/2), C v1 4/6 with no flips; C used ~60% more steps on clear questions with no gate change. On the insufficient-evidence item both arms imported recalled mileage numbers (unsourced), and runs that reached the step cap ended in "maximum steps reached" narration (counted as non-completion).
- **Failure:** B v1 and C v2 produced empty critiques and 6/6 timeouts. Cause: free-tier rate limiting (`Rate limit exceeded`), invisible in the event stream because OpenCode retries silently; mimo and big-pickle limited for ≥ 45 min, nemotron still served. Batch discarded, harness fixed to detect it.
- **Next:** wait for mimo's quota or switch the single model after a stability screen (decision for the team); then re-run B v1 and C v2.

## 2026-10-14 — E007 scope v2, B v2 and team setup

- **Setup:** pilot narrowed to A and B (C written after the freeze); A frozen at v1. B v2: the review run cannot execute code and gets A's chart attached plus values, answer and code embedded; it returns a numbered `ISSUES:` list or `ISSUES: NONE`; the revise run happens only if issues were reported and must keep unflagged parts unchanged. Team tooling: `requirements.txt`, `scripts/check_env.py` (OpenCode 1.18.34, data content fingerprint), config templates in `experiments/E007-pilot-prompts/config/`, `scripts/collect_runs.py` (runs into the repo via PR), concurrency default 1.
- **Result:** pipeline test on one item with nemotron (mimo rate-limited): review used 1 step and 0 tool calls and raised 2 specific, verifiable wording issues; revise kept every number and listed each change. Not a pilot result. A-v1 and C-v1 runs collected into `results/`.
- **Next:** B v2 iteration on mimo when quota allows; one teammate checks whether the rate limit is per machine.

## 2026-10-15 — E007: B v2 iteration 1 on mimo; the model could reach the internet

- **Setup:** Chloe ran B v2 (review + revise) on A-v1 r1 for the 6 pilot items on her machine, mimo, OpenCode 1.18.34 (`results/B-v2-validation/`). Claude re-checked each item against `values.csv`, gold and DuckDB, and scanned every committed event trace for external calls.
- **Result:** 4 items ran (K1, K2, K3, A2), review used 0 tools, 0 correct numbers changed. Real errors found and fixed on K2, K3 and A2 (A2: `SUM(injured + killed)` silently dropped rows with NULL killed; corrected values match DuckDB). Weaknesses: "cannot verify" remarks are numbered as issues, so the review never says NONE and a revise run is triggered on a correct item (K1, 7 steps); no critique records what it saw in the chart. A1, I1 not run: A had no answer. The sandbox leaked: A-v1 I1 r1/r2 downloaded vehicle-mile data (`websearch` tool, `urllib` in python), and E004 big-pickle Q02/Q03 used `websearch`; `webfetch: deny` covers neither.
- **Next:** `websearch: deny` plus python under `sandbox-exec` without network (checked by `check_env.py`); I1 r1/r2 void and re-run; B runs only when A produced an answer; B v3 prompts (Bo) against agreed acceptance criteria.

## 2026-10-15 — E007: B contract, sandbox v2, B v3 draft end-to-end

- **Setup:** acceptance redefined as the B contract (inputs, outputs, boundaries, end states), checked by `check_contract.py`. Audited every committed trace for out-of-folder access; red-teamed OpenCode tools and the OS sandbox with nemotron; ran B v3 draft end-to-end on mimo (A-v1 K1-r2, K2-r2) and re-ran the void A-v1 I1 under the new sandbox.
- **Result:** boundary gaps found and closed: python could read gold answers and write into the repo, the review folder inherited the analysis permissions, C-v1 I1 listed the repo root. Sandbox v2 (all commands under sandbox-exec, own data copy, isolated review folder) blocks every tested escape. B v3 draft: 2/2 items pass the contract; unsupported causal claims now routed to ISSUES and removed by revise without touching numbers. I1 re-runs complete in 8 and 11 steps without network but still claim a per-mile decline from crash data alone.
- **Next:** Bo finalizes v3 prompts; B iteration 2 on the six pilot items (A-v1 r1 inputs) under the contract.

## 2026-10-15 — E007: B v3 iteration 2 on mimo

- **Setup:** B v3 prompts (Bo approved), A-v1 r1 inputs (I1 re-run under sandbox v2), six items, contract check plus Claude's human checks; team second review pending.
- **Result:** K1, K3 NONE (A carried forward); K2 one real issue fixed; I1 three real issues fixed, one visible only in the chart; A1 skipped (no A answer); A2 review timed out after one step with no output (B fails the item). No boundary violation, no invented issue, no unflagged change, values.csv unchanged everywhere. Whether A2's non-completion counts as the one allowed slip is a team decision.
- **Next:** team second review (`check_contract.py results/B-v3-v3 --show`); decide on A2; freeze B v3 or run iteration 3.

## 2026-10-16 — E007: B v4 iteration 3; prompts frozen

- **Setup:** Bo's decisions after iteration 2: two critique edits (removed "finding no problems is a normal result…"; CHART CHECK asks what is seen, not overlap checks), zero-output timeout retried once, iteration 3 is the last. Prompts committed before the run (281692d). Six pilot items, A-v1 r1 inputs.
- **Result:** contract passes on all 5 runnable items (A1 skipped): no boundary violation, no invented issue, no unflagged change, no stall, no retry, every review one step. K1, K2, A2, I1 revised with real issues; K3 NONE. A2's review finished in 164 s. B frozen: critique v4 + revise v3 (`FROZEN.md` with SHA-256).
- **Next:** team second review of the records; Bo writes C; formal run plan (10 questions × 3 repeats, split across three machines).

## 2026-10-19 — E007: C fixed (v3) and format-checked; phase-1 comparison set decided; harness for Luna and arm D

- **Setup:** team decided the phase-1 comparison set is the 6 pilot questions (P1–P10 held out for phase 2). Bo fixed C at v3 (A + one self-check sentence mirroring the review's categories); one format-check run on mimo, no tuning. Harness: provider-qualified model ids, `.env` key loading, `POPPY_EXP`/`POPPY_QSET` switches, arm D (`run_pilot.py D`), `check_model_vision.py`.
- **Result:** C-v3 on mimo: 2/6 complete under the strict rule (K1, K3); K2, A2, I1 produced chart and values but hit the 15-step cap on extra verification passes; A1 drifted like A. The self-check sentence roughly doubles steps on clear questions. No boundary violation. The step cost is C's result on this model, not a format defect.
- **Next:** teammates run A/B/C on GPT-6 Luna (E008-lite); Bo measures D's step need on K1 and A2 with Luna, sets the cap, then tunes the D prompt on the 6 pilot questions (E009-lite); slides updated to frozen-version outputs.

## 2026-10-19 — E009-lite: arm D measurement runs on GPT-6 Luna; token accounting fixed

- **Setup:** Luna pre-checks passed (key from git-ignored `.env`, model listed, reads an attached chart). Arm D draft prompt (C v3 + "give 3 framings", options.json + 3 charts and value files) on K1 and A2, step cap 30 only to measure.
- **Result:** both complete in 11–12 steps, 76–108 s. K1: three chart types of the same correct series (only encoding varies, as expected for a clear count question). A2: three different analytic framings (counts, share of harmful crashes, people harmed per 100 crashes), each stating that exposure data is missing; the harm rate matches DuckDB and avoids the NULL-sum error mimo's A made in iteration 1. Found a harness defect: only input/output tokens were summed; Luna reports ~99% of input as cache, so costs were understated ~40×. Fixed; older runs recomputable from events.
- **Next:** Bo sets D's step cap; acceptance round on the 6 pilot questions; distinctness reported with and without chart type; framings coded by hand for scoring.

## 2026-10-19 — E009-lite: arm D acceptance on GPT-6 Luna; D v1 frozen

- **Setup:** D v1 (C v3 + three framings with probabilities, options.json + three charts and value files), step cap 25, six pilot questions, one run each, GPT-6 Luna. Prompt and cap committed before the run.
- **Result:** 6/6 complete in 10–14 steps (80–128 s), 0 network calls, 0 duplicate framings, three analytically distinct framings on every item; spot-checked numbers match DuckDB. Every ambiguous / insufficient answer states that exposure-based risk cannot be judged. Remaining silent framing errors: A1 drops crashes with no borough without saying so; two options divide by total reported crashes across the 2020 reporting change without a caveat.
- **Next:** D results join the teammates' Luna A/B/C for the phase-1 comparison; the framing errors seed the phase-2 claim checks and gold plans.

## 2026-10-19 — E009: arms A and B on GPT-6 Luna (6 pilot questions)

- **Setup:** `openai/gpt-6-luna` through the existing OpenCode harness (`run_pilot.run_analysis` / `run_B`, `collect_runs.py`), OpenCode 1.18.34, Python 3.13.13. Frozen prompts: A `A.v1.md`; B critique `B_critique.v4.md` + revise `B_revise.v3.md`, B reviewing A's committed run. Six pilot questions (K1, K2, K3, A1, A2, I1), one run each: 12 runs in `experiments/E009-enumerate/results/A-v1-openai-gpt-6-luna/` and `.../B-v1-openai-gpt-6-luna/`, summaries in `runs/`, same file sets as E007 A/B (plus `prompt.md` in A, as in D). **`B-v1` in the folder name is this workflow (critique v4 + revise v3)**, not E007's `B-v1-v1`; the prompt hashes in each `meta.json` are the record. Prompts, sandbox and OpenCode configs unchanged.
- **Environment:** the repo `.venv` cannot run inside the sandbox: the model's `python` is the launching interpreter under `sandbox-exec`, which denies reads under the repo, so Python fails at start (`realpath: …/.venv/bin/: Operation not permitted`). The first K1 A run failed this way (15-step cap, no code ran, no answer); it was an environment failure, not a model result, and was removed and replaced by the K1 run reported here. Fix: launch from a virtual environment **outside** the repo with the same packages as `.venv` (here `~/venvs/poppy-luna`, Homebrew Python 3.13.13; any external path works, the launcher refuses one inside the repo). Smoke test without a model call: python starts, packages import, data readable, `out/` writable; repo reads, network and writes outside the run folder still blocked.
- **Reproduce:** API key in the git-ignored `.env` (`scripts/check_openai_api.py` checks it without printing it); then, per question, A before B: `<external-venv>/bin/python experiments/E009-enumerate/run_ab_luna.py A <qid>` and `… run_ab_luna.py B <qid>` (qid K1, K2, K3, A1, A2 or I1; default K1). Needs `data/processed/nyc_crashes.parquet` and a writable `../poppy-sandbox/`.
- **Result:** 6/6 A complete (11–13 steps, 130–275 s, 0 network calls); values match gold on K1, K2, K3, A1, I1; A2 used its own framing (night 8pm–5:59am, crash-level injury/fatal rates), reproduced exactly by DuckDB. 6/6 B workflows ran to a defined end state: K2 and A2 `revised` (2 issues each, all marked fixed; changes to wording, a legend, a disclosure note; no plotted value changed); K1, K3, A1, I1 `none_carried_forward` (A's outputs kept by protocol). Not scored: whether B improved anything needs the team's evaluation. Unflagged by the reviewer: A1's 2013-vs-2025 headline on noisy death counts; I1's y-axis starting at 70.
- **Next:** score A vs B with the team's protocol alongside the teammates' Luna runs; D results join the phase-1 comparison.

## 2026-10-19 — E009-lite: D v1 repeats on Luna (3 runs per question)

- **Setup:** r2 and r3 for the six pilot questions, frozen D v1, step cap 25; scoring rules, trap sheet and the fourth silent-error component written beforehand (`E007-pilot-prompts/SCORING.md`, `docs/v2-eval-layer-architecture.md`).
- **Result:** 18/18 complete, 10–22 steps, no network. The top-probability option is the plain count on 5 of 6 questions in all three runs. Systematic framing errors: A1 drops crashes with no borough in 3/3 runs (all options) and uses a per-reported-crash share across the 2020 recording change in 3/3; I1 does the latter in 2/3. Exposure limits are stated in every A1/A2/I1 option.
- **Next:** blind scoring with the team (D-top / D-best / D-all); slides for 10-23.

## 2026-10-20 — Housekeeping: Luna A/B runs filed under E008; one team environment

- **Setup:** Chloe's 12 Luna runs (A-v1, B critique v4 + revise v3, 6 pilot questions) were committed under `E009-enumerate/` with the B folder named `B-v1-…`. Verified: prompt and config hashes in every `meta.json` equal the frozen ones. Moved with `git mv` to `experiments/E008-model-contrast/` (model contrast), B renamed `B-v4-v3-openai-gpt-6-luna`; stored paths inside the moved `meta.json` and run summaries updated; her launcher moved and pointed at E008 with a `PILOT_REP` switch for repeats. Her LOG entry above stands as written.
- **Result:** the sandbox start-up failure she hit (venv inside the repo) is explained by the read deny on repo directories during path resolution; the profile now allows metadata on the interpreter's ancestors, and a team venv at `~/.poppy/venv` (`scripts/setup_env.sh`) plus `check_env.py` checks make the interpreter location, Python minor version and packages the same on all machines.
- **Next:** Luna C runs; repeats r2/r3 per `SCORING.md`; blind scoring.

## 2026-10-20 — E008: C v3 on GPT-6 Luna, pilot repeat 1

- **Setup:** Jamie ran the six pilot questions (K1, K2, K3, A1, A2, I1), one run each, with `openai/gpt-6-luna`, frozen C v3, and concurrency 1 through `E007-pilot-prompts/run_pilot.py`. Team environment checks and the image-reading check passed before the batch. Runs were collected under `E008-model-contrast/results/C-v3-openai-gpt-6-luna/`; the batch summary is `runs/C-v3-openai-gpt-6-luna-K1-K2-K3-A1-A2-I1-r1.json`.
- **Result:** 6/6 complete with chart, plotted values and written answer; 10–15 steps, 44.1–98.2 seconds per question, 370.8 seconds summed across runs. No run was flagged as rate-limited. Completion is the harness output check; numerical correctness and visualization quality have not yet been independently scored. This is a single repeat.
- **Next:** blind scoring against the frozen Luna A/B outputs using `SCORING.md`; additional repeats when time allows.

## 2026-12-05 — E012 held-out test (pre-registered, PREREG c18a2646)
- Setup: 10 held-out questions (9 headline) × 3 arms (D v2, kept base, final harness) × 2 reps, GPT-6 Luna, 50 steps; 60/60 units, 0 infrastructure re-runs. Primary scorer g8.3 + blind re-judge (TR01/TR04/TR06). Deviation D1 (NUL-byte launcher, infrastructure only) in `E012-heldout/DEVIATIONS.md`.
- Result: silent-error D v2 63%, kept base 70%, final harness 38%; final − D v2 −25 points [−52, −1]; asked-window direction 77% vs 87%. Gate 4 PASS; "final harness generalises": SUPPORTED. Secondary scorers' CIs for final − D v2 cross 0 (plain g8.3 −15 [−39, +3], g8.4 −28 [−62, +3]).
- Report: `experiments/E012-heldout/report.txt`. Next: Bo review; no re-run.

## 2026-11-05 — E009: selected D v2 repeat-1 charts, image-only question inference

- **Setup:** Jamie selected the highest-probability option from repeat 1 of each of the six original D v2 pilot questions. Both A1 probability ties were retained. Each of the 7 unchanged images was anonymously attached to a fresh GPT-6 Luna context using the existing read-only OpenCode harness. The inference prompt was saved and SHA-256 frozen locally before calls. This is an exploratory chart-only check, not the full F3 protocol; no commit or push was made.
- **Result:** 7/7 image-only inferences saved, 0 tool calls, 60.0 seconds summed across the inference calls. The separate known-image canary passed. Per Jamie's updated instruction, no original-question comparison was run. Reader prompts contained no original question, probability, generator answer, interpretation, or values file. Verbatim inferred questions are in `E009-enumerate/reverse-inference-top-r1/inferred_questions.md`; structured readings and raw calls are in its `results/`.
- **Limits / next:** Same model family as generation, fresh contexts; image titles and captions remain visible. No claim of numerical correctness or validated question alignment. Any subsequent comparison or broader F3 validation remains separate work.


## 2026-11-05 — E010: reverse inference filed as a separate experiment

- **Setup:** At Jamie's request, moved the complete image-only reverse-inference folder from `E009-enumerate/reverse-inference-top-r1/` to `E010-reverse-inference/`. Updated controller repository resolution and reproduction commands for the new directory depth.
- **Result:** All saved model responses and structured results were verified byte-for-byte unchanged. The earlier LOG entry records the original location; current outputs are `E010-reverse-inference/inferred_questions.md`, `inferred_questions.csv`, and `results/`. Source charts remain under E009. No new model calls or question comparisons were made.
- **Next:** Use E010 for this experiment's further work.


## 2026-11-12 — E011: paired original and reverse-inferred questions, embedding similarity only

- **Setup:** Jamie requested steps 1 and 2 only: pair the original D v2 repeat-1 questions with the prior chart-only inferred questions, then compute embedding cosine similarity. Original questions were read from stored E009 prompts. The earlier reverse-inference folder is absent, so the exact inferred strings were restored from the 2026-11-05 conversation; this provenance is recorded, with no new image inference.
- **Result:** 7 pairs across 6 questions saved in `E011-question-similarity/question_pairs.csv`; continuous similarity and distance scores saved in `results/similarity_results.csv`. Model `sentence-transformers/all-MiniLM-L6-v2`, revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`, normalized 384-dimensional vectors on CPU. Primary scores use the analytical question; full original inputs are also scored as a sensitivity check. No field-level verdicts, thresholds, or LLM judge calls.
- **Environment:** Created an experiment-local `.venv` with system site packages to reuse the existing PyTorch. Installed pinned sentence-transformers, transformers, and huggingface_hub plus dependencies inside it; downloaded public MiniLM weights to the ignored experiment cache. Scoring ran offline. Exact versions and input hashes are saved.
- **Limits / next:** Similarity is not correctness or alignment probability. The two A1 options share an original question. No further analysis beyond pairing and similarity was requested.


## 2026-11-20 — E011 generalisation: 20 clear questions, v4 charts saved, paused before inverse

- **Setup:** TC01–TC20 added to E011-generalisation, frozen before calls and independently SQL-validated on the fingerprint-matching team Parquet supplied in Downloads. Existing TA/TI questions preserved. Frozen E010-v4, GPT-6 Luna, free k, 50 steps, one repeat per question, concurrency 1; environment and image preflights passed.
- **Result:** 20/20 runs complete, 27 saved options; 27 PNGs verified and each has plotted values. Every option's probability, reason, answer and interpretation is indexed in `E011-generalisation/clear-chart-roundtrip-2026-11-20/generation_manifest.csv`; source runs are under `E011-generalisation/results/D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1120-clear/`.
- **Pause:** Jamie requested stopping after generation. No inverse-inference calls on these charts and no cosine similarities were performed. PAUSE_AFTER_GENERATION and pipeline_state.json record the checkpoint. No grading standard was changed and no g8.3 error rate is reported.


## 2026-12-04 — E011 clear-question reverse inference completed

Resumed the saved 2026-11-20 charts at Jamie's request; did not repeat generation. Selected 20 unique maximum-probability charts from 27 options. Read each chart in its own new GPT-6 Luna/OpenCode session, image and fixed prompt only, original question hidden; audited 20 distinct sessions and zero tool calls. One sandbox connection failure produced no answer, was archived, and was retried with approved permissions.

Saved all inferred questions and original/inferred pairs. Local cached all-MiniLM-L6-v2 produced 384-dimensional unit-normalized embeddings; twenty analytical-question cosine scores: mean 0.9050, median 0.9121, range 0.7881–0.9811. Full-input scores and embeddings also saved; no truncation, package installation, new model training, g8.3 grading or correctness claim. Results and executable audit: experiments/E011-generalisation/clear-chart-roundtrip-2026-11-20/.

Credential scope: at Jamie's request, restricted poppy/.env to mode 0600 and documented that its key is for Poppy processes only. No matching key was found in checked shell startup/global OpenCode configuration files. No key value was logged or copied.


### 2026-12-04 — Credential relocated outside the repository

At Jamie's request, moved the Poppy-only key from the ignored repository .env to ~/.config/poppy/credentials.env (directory 0700, file 0600), verified the copy, and removed the repository .env. No environment setup, loader, dependency or model configuration code changed. Git-visible tracked/untracked files were scanned for the exact key before relocation: no matches. The root .env was not tracked and has no entries in the available Git history. Future API commands must inject the external credential into one Poppy subprocess only; verified that the unchanged loader accepts this without copying the key into the repository or parent environment. No credential value was logged. See credential_relocation_receipt.json for the nonsecret receipt.


## 2026-12-04 — Standalone final-code chart harness

At Jamie's request, added final-code/ with its own CLI, execution engine, output validator/selector, README, settings, pinned requirements and frozen prompt/dictionary copies. Fixed remote model: openai/gpt-6-luna; E010-v4 plan4-ACB prompt copied byte-for-byte (80677c7899499bc1ad6cb42831fcb8d19958ea5a65741e7d300deab93d42beae); free k, 50 steps, 600 seconds. Runtime imports no experiment modules. One new session per question; all plots/values/code/plans/explanations retained; best.png exports the maximum probability, preserving exact ties. No automatic retries or reverse inference.

Reads the Poppy-only credential from ~/.config/poppy/credentials.env, passes it only to the OpenCode child, removes it from model shell/Python tools, and denies tool access to the credential file/home/repo and network. New run outputs are Git-ignored. Original setup scripts, frozen experiment prompt, existing runner and data are unchanged; no packages installed.

Validation: 7 offline unit tests passed; 20 E011 saved runs replayed with identical rendered prompts, correct maxima and 27 byte-identical PNG backups. Actual smoke question: How many pedestrians were killed in NYC each year from 2013 to 2025? Completed in 19 steps / 159.9 seconds, 1 option. All 13 annual counts match independent DuckDB SQL saved with the run. Local preflight passed after the initial nested sandbox restriction was resolved by approved execution. Key scan found 0 occurrences in final-code files. Evidence and reproducible scripts: final-code/VALIDATION.md, replay_validation.json, live_validation.json and tests/. No commit or push performed.


---

# Backfill for 2026-10-21 to 2026-12-05 (written 2026-12-18)

These entries were written after the project froze, from records saved at the time (`docs/report/SYNTHESIS.md` §1.3, `E010-loop/ITERATIONS.md`, `E011-generalisation/ITERATIONS.md`, `PREFREEZE.md`, `ABLATION.md`, `m2-human-check/`). No new runs and no new numbers. Earlier entries stand as written.

Name key (report and poster names → names used in earlier entries): **Baseline** = Enumerate agent = D v2. **Checked** = PCF-base = kept base. **Final** = PCF-final = final harness. PCF = Plan–Check–Finalize. **Silent-error rate** = share of chart options with at least one misleading claim a reader could not detect from the output. All runs: GPT-6 Luna.

## 2026-10-21 — Eval layer: can a number check find the errors?

- **Setup:** tested two automatic detectors on saved phase-1 outputs. (1) A number check: can every number in an answer be derived from the data? (2) An LLM claim judge. Details: `docs/eval-layer-deep-dive-2026-10-21.md`.
- **Result:** failed as a detector. Of 307 numbers, 99% were derivable and the check produced 0 true positives: the numbers were right, the claims built on them were wrong. The claim judge caught 4 of 7 bad claims and passed 25 of 25 good ones, against labels made by an AI, not a human.
- **Next:** drop the number check. Score claims against a written standard with an LLM grader plus executed checks.

## 2026-11-02 to 11-06 — Rubric grader built (v0 → g8) and the silent-error rate defined

- **Setup:** one scoring script, one gold file (keyed readings plus a trap sheet), an LLM grader (GPT-6 Luna). Each standard decision was written down before re-scoring (decisions 1–7).
- **Result:** v0 repeat agreement 0.964. An AI review pass found two scorer defects: the grader saw the question id instead of the question text, and a tolerance floor produced a false match. A second grader on a free model ran out of quota after 21 of 42 options; a second Luna pass was used instead, which measures stability, not independence. No human labels yet.
- **Next:** use the grader to test changes that prevent errors, not only detect them.

## 2026-11-04 — E009-F1/F2: free number of readings, and paraphrased questions

- **Setup:** Baseline agent with a free number of readings (k) instead of a fixed 3; 6 pilot questions × 3 runs. F2: the same questions paraphrased.
- **Result:** 18/18 complete, median k = 2. Framing errors unchanged: missing-location rows dropped silently in 9/9, the 2020 recording change ignored in 5/5. Silent errors 15/54 (fixed k) vs 15/42 (free k), below the detectable effect. Paraphrasing moved the readings no more than repeating the same question did. A count on 11-07 showed 77 of 80 silent-error options fall in four trap families.
- **Next:** free k becomes the Baseline. Target the four trap families with prevention (E010).

## 2026-11-08 — E010-1: put a data profile in the prompt

- **Setup:** added a generated data profile (missing shares, known recording changes) to the Baseline prompt; 6 development questions × 3 runs.
- **Result:** no effect. Silent-error rate 55% vs 33% for the earlier baseline looked like harm, but a baseline re-run the same day gave 51%. The agent ran fewer missing-value queries of its own (0.7 → 0.1 per run). It found missing data and still did not report it.
- **Next:** profile reverted. Compare only against same-day baselines. Try a required action step instead of facts.

## 2026-11-08 — E010 C1–C4: coverage slot and just-in-time notes

- **Setup:** four prompt variants that make the agent report data coverage (a required slot, or notes injected when a column is used), against the same-day baseline.
- **Result:** silent-error rate rose to 80%, 68%, 45% and 80% vs 51%. Most of the rise was a grader artefact: true coverage numbers the agent computed were scored as unsourced. Counting only trap errors and unsupported claims, the slot variants were 24–30% vs 49%.
- **Next:** fix the standard (a computed check file counts as a source). Read raw outputs before trusting a jump in the metric.

## 2026-11-08 to 11-19 — E010 C5: Plan → Check → Finalize

- **Setup:** Bo's design: write the plan, run a data-quality check as a required step before computing, then finalize the plan. Same-day baseline, 6 development questions × 3 runs.
- **Result:** partial success. Silent-error rate 41% vs 42% under the grader of that day, so not kept by the pre-set rule. Counting trap errors and unsupported claims only: 22% vs 42%. A later standard decision (calendar and unit numbers are not unsourced) made the full metric 22% vs 42%. That decision was made after the result was seen; the report says so.
- **Next:** kept as the architecture (PCF-core). Add safeguards one at a time.

## 2026-11-19 — E010: bundled change reverted, then single-change arms

- **Setup:** first a bundle of two changes on PCF-core. Then nested arms, one change each, scored the same day.
- **Result:** the bundle gave 38% vs 22% and could not be interpreted, so it was reverted. Single changes: PCF-core 19%; + partial-answer guard 36%; + missing-value check before filtering 22%; + denominator note 11%. Locked as PCF-v4. Limits: one batch of 18 runs per arm, development questions only.
- **Next:** test PCF-v4 on new questions (E011).

## 2026-12-02 to 12-03 — E011: first test on 21 new questions

- **Setup:** Baseline vs PCF-v4 on 21 new ambiguous questions, same day. Analysis pre-registered before scoring (after the runs).
- **Result:** silent-error rate 74% → 45% (−29 points [−55, −4]). But reading outputs by hand showed PCF-v4 had stopped stating trends. We added a direction-given rate; on time questions it fell 84% → 18% (−66 [−92, −37]), which tripped the pre-registered regression rule. The metric improved and the answers got less useful.
- **Next:** ablation to find which rule causes it. Keep the direction-given rate as a guardrail metric.

## 2026-12-03 to 12-04 — E011 ablation: which rule made the agent over-cautious?

- **Setup:** five arms (PCF-core, PCF-v4, and PCF-v4 minus each of three rules) × 21 questions, pre-registered.
- **Result:** the partial-answer guard was the cause. With it, 1 of 23 time-question options stated a trend; without it, 22 of 23. Removing it changed the silent-error rate by −4 points [−27, +21]. Two arms with the same prompt differed by +12 points [−4, +27], so same-prompt noise is large.
- **Next:** guard dropped (→ Checked). The final test needs repeats and all arms in the same blocks.

## 2026-12-04 — Development rounds 2–4: recording-change check and disclosure

- **Setup:** Checked vs Checked + a rule to check each used column year by year and name any recording change. 7 questions × 2 runs per round; conditions registered before each round.
- **Result:** Round 2: recording-change errors 25 → 0, but the agent narrowed the years asked for (direction given over the asked years: 30% vs 95%). Round 3, reworded so a disclosure may add a narrower comparison but never replace the asked one: silent-error rate 76% → 31% (−45 [−59, −27]), asked-years direction 79% → 100%. Round 4, a required caveat field: asked-years direction 78% → 61%, failed its gate, not adopted. Diagnosis on saved outputs: where the agent found a recording change in its own check, it left it out of the answer in 73% of cases without a rule vs 6% with one (observational). The grader flipped 21 of 156 verdicts (13%) on identical evidence.
- **Next:** round-3 version becomes Final. No round 5. Audit the graders with human labels before the held-out test.

## 2026-12-05 — Human audit of the graders

- **Setup:** Bo labelled 60 items blind (one human; items picked mostly where graders disagreed or failed, not random). The ensemble grader (majority of 3 passes) was frozen before any label.
- **Result:** blind readers matched the human on 10/10 and 9/10 recording-change items; the rubric grader alone matched 2/10 and 4/10. The ensemble grader agreed with the human more often (27/40 vs 21/40) but passed 9 of 13 items the human failed, vs 0 of 13. Rejected. Three parts of the instrument scored 7–8/10 and stay unvalidated; 21 of 60 labels were marked unsure.
- **Next:** primary scoring = rubric grader + blind readers. Run E012 (entry dated 2026-12-05 above).
