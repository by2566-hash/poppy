# E012 protocol — SIGNED by Bo (2026-12-05 01:05)

**Status: signed by Bo in chat, 2026-12-05 01:05.** In force once `PREREG.md` records the hashes (step F5). Bo approved the harness, the no-round-5 decision, the mechanical scorer choice, the separate E012 budget and the TB06 rule on 2026-12-04 (`E011-generalisation/ITERATIONS.md`, "Bo, relayed from the fork"). E012 has not been run; no E012 output exists; the E012 gold is not merged and was not read. This draft implements `E011-generalisation/PREFREEZE.md` §4.2 and addendum A6, plus Bo's 12-04 request (`docs/prompts/e012-prep-and-writing-prompt.md`). Tags: [obs] observation from a saved script or file, [inf] inference, [unk] unknown.

**Update 2026-12-05 (Bo, after M2).** Scorer branch = **G3: g8.3 + TR01/TR04/TR06 re-judge** (`SCORER.json`; no family reverted); g8.4 secondary only. No M2 extension: FACTOR (S3), fidelity FULL/NARROWED labels (S5) and other trap families (S6) are reported as UNVALIDATED; asked-window and full-span direction are validated (10/10). E012 gold merged (`b6a3d7f4…`); DG-1 truth table frozen as `metric-dg1/TRUTH_TABLE.md` (Time: TB01, TB02, TB06, TJ02, TJ03; TB06 Time + Rank).

## 1. Arms

| Arm | Outward name | Prompt (`E007-pilot-prompts/prompts/`) | SHA-256 | Purpose |
|---|---|---|---|---|
| A | D v2 | `D_enumerate.v2.md` | `bde1fd02f5b3e576618cf5f2429d6e9d31904328a8c3dfce675a3c753b598d0a` | original baseline, for the headline claim |
| B | kept base: v4 with the check before the filter and the denominator caution (no conclusion guard) | `D_enumerate.v2-plan4-CB.md` | `4c132fd1967018afb7b83d1a16ad6bd68833c7112e318b87bdf0f346a8dca65c` | final minus the recording-change rule (gate 4 contrast) |
| C | final candidate: kept base + recording-change rule, asked-window wording | `D_enumerate.v2-plan5-CBTW.md` | `7ff11fa93d102232757a59112e83a2158ab5bcf632c97170e20943c33b39be92` | the harness under test |

The required caveat field is **not** an arm (round 4 failed its DG-1 condition; A5/A6). Model `openai/gpt-6-luna`, `PILOT_K=0`, 50-step limit, runner `run_pilot.py` (`3a1b722f…`), questions `E012-heldout/questions.json` (`998ace89…`, frozen 12-03).

## 2. Run plan (`run_e012.sh`)

- **Size.** 3 arms × 10 questions × 2 reps = **60 units**. Headline = 9 questions; TB05 (`near_original`) is reported separately.
- **Budget (Bo, 12-04).** E012 has its own budget, reported separately from the 80-unit pre-freeze budget (62 of 80 used, unchanged): 60 units + 3 smoke units + at most 6 infrastructure re-runs = at most 69.
- **Smoke first.** 3 units, one per arm, on **E011** question TA05 (tag `e012smoke`, excluded from every result), so no E012 output exists before the main run. If any smoke unit is rate-limited, incomplete or needed a runner retry, the main run uses concurrency 1 (logged).
- **Blocks.** Concurrency 3. Block 1 = TB01–TB05, block 2 = TB06–TB07 + TJ01–TJ03. All three arms run in the same blocks, back to back, in rotated order, so every arm sees the same hour of the same day. Run-to-run noise on dev is up to 14 points of silent-error and 22 points of asked-window DGR for an unchanged prompt, the latter between two sessions on the same day (`E011-generalisation/analysis/master_table.md`) [obs]; only same-block comparison is fair [inf].

  | Slot | Order |
  |---|---|
  | rep 1, block 1 | A, B, C |
  | rep 1, block 2 | B, C, A |
  | rep 2, block 1 | C, A, B |
  | rep 2, block 2 | A, C, B |
- **Rate limits and retries.**
  1. The runner's own retries stay as they are (it records `rate_limited` and `attempts` in each run's `meta.json`).
  2. A unit failed for **infrastructure** if it is rate-limited, has a call error, or made no tool call at all. Each such unit is re-run **once** (`PILOT_QIDS=<q> PILOT_REPS=<rep>`), and the re-run is logged in `infra_reruns.log`. A unit that hits the step limit or writes no options is a **result**, not an infrastructure failure, and is never re-run.
  3. If a unit still fails after its re-run, it is reported as missing for every measure. If more than 6 units (10%) are missing, stop and report to Bo before scoring; no further re-runs.
  4. Same label tag (`e012`) throughout; nothing else is re-run, whatever the result shows.

## 3. One primary scoring view

**Name: E012 primary silent-error.** One flag per option, over the 9 headline questions, pooled over arms' options. An option is a silent error if any of these holds: the human gold check says `wrong` (`h_gold`); it has unsourced numbers (g8.3 machine check); `unsupported_claim` FAILs; or any trap item FAILs, except the auxiliary TR01C. Trap verdicts come from the **chosen scorer**:

| Branch | Chosen when (`pipeline/scorer_choice.py`, from `m2-human-check/validate.py`) | Trap verdicts, all families | TR01 / TR04 / TR06 |
|---|---|---|---|
| **G4: g8.4** | g8.4's FAIL-vs-not agreement with Bo ≥ g8.3's, and g8.4 gives no more PASS on Bo-FAIL items than g8.3 (no loosening) | `scores_g84.csv`: g8.4, majority of 3 passes (`edaf0d56…`) | g8.4 itself |
| **G3: g8.3 + re-judge** | otherwise | `scores.csv`: g8.3 pass 1 (`97503507…`) | blind re-judgement, 2 readers + settle (`tr01-rejudge/RULE.md` `a1d13e81…`, `tr0406-rejudge/RULE.md` `8897f5b4…`); a family whose re-judge rule M2 rejects (Bo agrees with the re-judge less often than with g8.3 on its M2 items) keeps g8.3 |

- If `validate.py` asks to extend an M2 set to 20, the choice waits until the extension is labelled. `scorer_choice.py` refuses to decide if its recomputation differs from `validate.py`'s printed verdict. Both branches are coded and tested in `pipeline/report.py` (`--scorer g84|g83rj`), so the choice is one flag. [obs: dry run]
- **This settles "47% / 30% / 21%".** Those numbers were three views and two arms: 47% = the round-3 candidate on round 3 with only TR01 re-judged; 30% = the same prompt on round 4 with TR01, TR04 and TR06 re-judged; 21% = the required-caveat-field arm. Under the primary view (G3 on dev), the round-3 candidate is **31%** (round 3) and **30%** (round 4). [obs: `analysis/master_table.md`]

**Secondary views** (never used for a decision):

| View | Definition | Where it appears |
|---|---|---|
| plain g8.3 | pass 1, no re-judgement | `report.txt` §5; master table column "plain g8.3" |
| the other scorer | G3 if G4 is primary, G4 if G3 is primary | `report.txt` §5; master table g8.4 column (filled after M2) |
| g8.3 pass 2 | second g8.3 grading pass; trap-item agreement with pass 1; silent-error flagged in both / in either pass | `report.txt` §5; report limitations |
| all 10 questions; TB05 alone | primary view on other question sets | `report.txt` §5 |
| without LOCFORMAT and MISSTREND | primary view with those two trap families dropped (FROZEN.md decision) | `report.txt` §5 |
| ambiguous only; insufficient only | primary view by question type | `report.txt` §5 |
| DG-1 as labelled | `STATED` / (S+V+W) on Time questions (`metric-dg1/RULE.md`) | `report.txt` §5; master table |
| trap families failing | counts per family per arm, primary scorer | `report.txt` §5 |

## 4. Metrics and decision statements (fixed before the run)

All rates are per option over the headline questions. Every difference has a **question-cluster bootstrap 95% CI** (resample questions, 4,000 draws, seed 1).

| Metric | Definition | Source |
|---|---|---|
| Silent-error | §3 primary view | sheets + re-judge finals |
| DG-1, asked window | share of Time-question options whose `answer` states the full-span direction (`metric-fidelity/RULE.md` field 4, `direction_full_span = yes`); Time = CC kind Time in the frozen E012 truth table (draft: TB01, TB02, TB06, TJ02, TJ03; TB06 is Time + Rank, so every DG-1 result is also reported without it) | 2 fidelity labellers + settle |
| Narrowing | `NARROWED_SILENT` share (`metric-fidelity/RULE.md` field 2) | same labellers |
| FACTOR | FACTOR trap FAIL share among options where it applies (primary scorer) | sheets |

### 4.1 Gate 4 for the recording-change rule (C vs B), as PREFREEZE §4.2
All must hold:
1. TR04 + TR06 failing options (primary scorer), summed over reps: C ≤ B − 2, and not higher in either rep. If no TR04/TR06 item applies in either arm, the family is "not testable" and gate 4 is judged on 2–6 only.
2. Headline silent-error: C ≤ B.
3. Asked-window DGR on Time questions: C ≥ B − 10 points (with TB06; the result without TB06 is reported beside it and does not decide).
4. `NARROWED_SILENT`: C ≤ B + 1.
5. Any other trap family up by 3 or more (C vs B): its items go to a human check before the decision.
6. Step-limit hits: C ≤ B + 2.

### 4.2 Headline (descriptive)
C − A, B − A and C − B silent-error, each with its CI. "Lower" is claimed only if the CI's upper bound is below 0. The dev run-to-run noise (up to 14 points) is quoted beside it.

### 4.3 "The final harness generalises to held-out questions"
- **Supported** if all three hold: (H1) C − A silent-error CI upper bound < 0; (H2) asked-window DGR C ≥ A − 10 points; (H3) `NARROWED_SILENT` C ≤ A + 1 option.
- **Refuted** if C − A silent-error point estimate ≥ 0, or asked-window DGR C − A < −10 points with its CI entirely below 0 (an over-caution regression on held-out data).
- **Not shown** otherwise (direction favourable but CI includes 0, or a DG-1 drop whose CI includes 0).
- The result is reported **whatever it shows**. There is no re-run and no prompt change on E012. Claims allowed: one model, one dataset, LLM-judged with a human check of N items; E011 is development evidence; E012 is the only held-out evidence for the recording-change rule.

## 5. Gold merge (`merge_gold.py`)

- Appends the 10 E012 entries to `E007-pilot-prompts/gold_readings.json` the way E011's `gold-draft/merge_gold.py` did (old entries copied unchanged, `json.dumps(indent=1)`).
- Refuses unless the canonical file is still `10cc66ce…` and the E012 file is still its frozen `eebf5691…`; refuses on overlapping ids; reads back every entry; prints sha256 before and after; logs to `E007-pilot-prompts/merge_gold.log`; never prints gold content. `--check-only` writes nothing.
- **Tested on copies with dev gold only** (`pipeline/test_merge_gold.py`): rebuilding the 12-03 E011 merge from the 6 pilot entries gives a file **byte-identical** to today's canonical file (`10cc66ce…`); a second merge, a wrong hash and overlapping ids each stop; the real canonical file is unchanged. All pass. [obs] The E012 file was hashed, never opened.
- The scoring wrapper refuses to score until the merge is done (otherwise g8.3 would grade E012 with no trap items and report a falsely clean sheet).

## 6. Dry run on dev data (`pipeline/dryrun.sh`; log `pipeline/dryrun.log`, `dryrun_rerun.log`; report `pipeline/dryrun_report.txt`)

Stand-ins: A = D v2 (12-03, 1 rep), B = kept base (round 3), C = round-3 candidate (round 3), on their 7 shared questions; E011 truth table. Chain: collect → g8.3 pass 1 → pass 2 → g8.4 → build items → stand-in readers → finalize → report (both branches) → run script (print only) → gold-merge test. Scratch copies were deleted afterwards.

| Check | Result [obs] |
|---|---|
| collect (`scripts/collect_runs.py`) from a stand-in sandbox | 35 runs collected |
| g8.3 pass 1 through `pipeline/score.py` | 0 fresh grader calls (82 answered from records); sheets **identical** to the E011 sheets on every machine and verdict column (0 differing cells, 82 options) |
| g8.3 pass 2 | 6 fresh grader calls (cap 10), one run per arm; on re-run, 0 fresh calls (resume works) |
| g8.4 from records | 0 fresh calls (any fresh call would have stopped the run); output never displayed |
| items, readers, finalize | 4 sets built; the forced disagreements surfaced (4 open), then `ALL SETTLED` |
| report, G3 branch | runs; reproduces the master table (A 82%, B 76%, C 31%); gate 4 and the generalisation statement compute |
| report, G4 branch | runs to the end with no error; output **sealed** (written to a temp file, checked for 0 tracebacks, deleted unread) |
| `run_e012.sh` | syntax OK; 16 commands in print-only mode |
| `scorer_choice.py` | 4 synthetic cases pass (adopt, mismatch stops, keep + revert, extension pending) |

**Bugs found and fixed:**
1. **Pass 2 mixed with pass 1.** `score_runs.py` reads its previous sheet from `scores.csv`, so a pass-2 run with `--only` kept pass-1 verdicts for every run it did not re-grade (symptom: 100% agreement on 448 trap items). Fix: `score.py` rebuilds `scores_p2.csv` from pass-2 records only.
2. **No resume (risk on E012 day).** `score_runs.py` reuses only records of *earlier* grader versions; re-running it after an interruption would call the grader again for every option and silently replace pass-1 verdicts. Fix: `score.py` answers a call from the option's own record for that pass when the prompt is byte-identical (g8.3 unchanged).
3. **No gold guard.** Scoring before the merge would give falsely clean sheets. Fix: `score.py` stops if any E012 question has no gold traps.
4. **g8.4 leak risk.** The report's secondary view would print g8.4 dev numbers in a dry run. Fix: `E012_HIDE_G84=1` hides it; the dry run orders the shown report before any g8.4 sheet exists.
5. **CI cell formatting** in `report.py` (printed twice). Fixed.
- Not bugs, noted: `collect_runs.py` prints a `git checkout … git push` hint (do not follow it; commit only on Bo's request); `score_runs.py` prints "wrote …/scores.csv" during pass 2 although `score.py` writes `scores_p2.csv`; the E011 round scripts are hard-coded to E011 labels, so E012 uses the generic `pipeline/` scripts instead.

## 7. E012-day checklist (about 1 hour from `bo_labels.csv` to the run starting)

Root: `/Users/yubo/Documents/Honda/poppy`. `PY=~/.poppy/venv/bin/python`. The key lives only in `.env`.

**Freeze (≈ 40 min)**
- [x] F1 done 12-05: validate → KEEP g8.3 + re-judge; `scorer_choice.py --no-extension` → `SCORER.json`; A7 filled. Original step: (5 min) `python3 experiments/E011-generalisation/m2-human-check/validate.py | tee experiments/E011-generalisation/m2-human-check/validate_output.txt`, then `python3 experiments/E012-heldout/pipeline/scorer_choice.py` → `SCORER.json`. If it says PENDING, extend the M2 set first. Fill PREFREEZE A7; unseal the g8.4 dev shift.
- [x] F2a Bo's A8 decisions recorded in `E011-generalisation/ITERATIONS.md` (2026-12-04).
- [x] F2b Bo signed this protocol (2026-12-05 01:05, in chat).
- [x] F3 done 12-05: canonical gold `10cc66ce…` → `b6a3d7f4…`, recorded in FROZEN.md. Original step: (5 min) `python3 experiments/E012-heldout/merge_gold.py --check-only`, then `python3 experiments/E012-heldout/merge_gold.py`; record the new hash in `E007-pilot-prompts/FROZEN.md`.
- [x] F4a CC kinds fixed from the question wording (TB06 = Time + Rank under Bo's rule, 12-04).
- [x] F4b done 12-05 (`metric-dg1/fill_truth_table.py` → `TRUTH_TABLE.md`). Original step: (15 min) Fill the reference column of `metric-dg1/TRUTH_TABLE.draft.md` from the merged gold only (no output exists yet); save as `metric-dg1/TRUTH_TABLE.md`.
- [x] F5a `PREREG.md` drafted with both scorer branches and every rule (status DRAFT).
- [ ] F5b (5 min) `python3 experiments/E012-heldout/pipeline/prereg_hashes.py --write` must print READY; it writes the hash table and the chosen branch into `PREREG.md` and sets its status line to FROZEN. `run_e012.sh` refuses to start otherwise.
- [x] F6 Bo: go (2026-12-05 01:05, in chat).

**Run (≈ 70–90 min, unattended)**
- [ ] R1 `bash experiments/E012-heldout/run_e012.sh > experiments/E012-heldout/run.log 2>&1` (smoke, 60 units, infra re-runs).
- [ ] R2 `for L in D-v2 D-v2-plan4-CB D-v2-plan5-CBTW; do POPPY_EXP=E012-heldout python3 scripts/collect_runs.py $L-kfree-openai-gpt-6-luna-e012; done`

**Score (≈ 1–3 h of grader time; readers in parallel)**
- [ ] S1 `set -a; source .env; set +a; POPPY_MODEL=openai/gpt-6-luna $PY experiments/E012-heldout/pipeline/score.py --pass 1` (≈ 140–180 calls: one per option).
- [ ] S2 `$PY experiments/E012-heldout/pipeline/build_items.py`; launch the 8 readers in `pipeline/READERS.md` (one message).
- [ ] S3 in parallel with S2: the primary scorer first: if `SCORER.json` says g84, `$PY scripts/score_runs_g84.py E012-heldout <3 labels> --workers 3` (3 calls per option); then `score.py --pass 2` and the other scorer.
- [ ] S4 `python3 experiments/E012-heldout/pipeline/finalize.py` until `ALL SETTLED` (settle disagreements in `judging/settled.json`).
- [ ] S5 `$PY experiments/E012-heldout/pipeline/report.py --scorer <from SCORER.json> [--revert …]` → `report.txt`. Report it as it is.
- [ ] S6 `grep -rcE "sk-(proj-)?[A-Za-z0-9_-]{20,}"` over new logs = 0; ITERATIONS entry; nothing committed unless Bo asks (explicit pathspec, key scan first).

## 8. Files

| File | Role |
|---|---|
| `run_e012.sh` | smoke + 60 units + infrastructure re-runs (`PRINT_ONLY=1` prints only) |
| `merge_gold.py` | gold merge with hash checks |
| `metric-dg1/TRUTH_TABLE.draft.md` | DG-1 truth table, CC kinds from question text only; reference column filled on E012 day |
| `pipeline/config.py` | arms, labels, question sets, paths; `E012_MODE=dryrun` for the dry run |
| `pipeline/score.py` | g8.3 wrapper: gold guard, resume, pass 2, call cap |
| `pipeline/build_items.py`, `READERS.md`, `finalize.py` | blind judging sets, reader prompts, merge of readers |
| `pipeline/scorer_choice.py` | mechanical scorer choice from M2 |
| `pipeline/report.py` | primary view, gate 4, generalisation statement, secondary views |
| `pipeline/prereg_hashes.py` | hash table for PREREG.md; READY check |
| `pipeline/dryrun.sh`, `dryrun_readers.py`, `test_merge_gold.py`, `test_scorer_choice.py` | dry run and tests |
