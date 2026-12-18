# Validation

## 2026-12-05: switch to the final harness prompt

- `settings.json` now points to `prompts/generate.final.md`, a byte-for-byte copy of `D_enumerate.v2-plan5-CBTW.md` (sha256 `7ff11fa9…`), the final harness tested on held-out questions in E012. The v4 prompt file is kept for the record and no longer used.
- Offline checks, no model calls: 7 unit tests pass; `tests/replay_saved.py` now replays the 20 saved E012 final-harness runs (10 questions × 2 reps): every rendered prompt is byte-identical to the one E012 sent, all 44 option PNGs export byte-identically, and every highest-probability selection matches. See `replay_validation.json`.
- **Not re-done:** the live example below ran on v4. A live run with the final prompt (one API call) has not been made.

## 2026-12-04 (v4 prompt)

The harness completed one real GPT-6 Luna run, and all local/offline checks passed. No original environment setup, model experiment source or frozen prompt was changed. No dependencies were installed.

## Live example

Question: **How many pedestrians were killed in NYC each year from 2013 to 2025?**

- Run `20261204-171803-48873303`: complete, 19 steps, 159.9 seconds, one defensible option with probability 1.
- `best.png` is byte-identical to the selected option; all output files remain in `all-options/`.
- All 13 annual counts match an independent DuckDB query on the original team data. This verification is specific to the example; the harness does not grade future chart correctness automatically.
- `outputs/20261204-171803-48873303/smoke_reference.sql` and `.csv` preserve that independent reference.
- `live_validation.json` records the run, chart hash and checks. Reproduce with `tests/verify_live_example.py` while the example outputs remain available.

## Offline checks

- Seven unit tests passed: highest-probability export with all backups, exact ties, invalid probabilities/missing charts/duplicate IDs, rejected symlink charts, completion detection, question rendering, and scoped credential loading.
- `tests/replay_saved.py` replayed 20 existing E011 runs without model calls. Their rendered prompts match byte-for-byte; all 27 backup PNGs remain byte-identical; every maximum-probability selection matches the saved options. See `replay_validation.json`.
- `run.py --check` passed with the pinned interpreter/packages/OpenCode and original team-data fingerprint. Tool-executed Python imported plotting/data libraries, could not read repository files or the external credential, could not reach the network, and did not inherit the API key. The initial nested Codex sandbox denied sandbox creation; rerunning with the approved execution permission passed.
- A scan found zero occurrences of the actual key in `final-code` files, including the saved live outputs. The repository `.env` remains absent; generated output folders are Git-ignored. No key is stored in this validation record.

This validates the executable workflow, export/selection behavior and one example's arithmetic. It does not establish that the highest-probability framing is always best or that every future answer will be correct. Titles, limitations and interpretation still need review.
