# E012 pre-registration

STATUS: FROZEN

Prepared 2026-12-04 from `PROTOCOL.md` (draft) and Bo's decisions of 2026-12-04 (`E011-generalisation/ITERATIONS.md`). It becomes binding when `pipeline/prereg_hashes.py --write` prints READY, fills the hash table and the scorer branch below, and sets the status line to FROZEN, after Bo's go. `run_e012.sh` refuses to start unless the status line reads FROZEN and no fill-in placeholder remains. No E012 output exists when this file is frozen.

## 1. Question and hypotheses

- **Question.** Does the final harness (round-3 candidate) generalise to 10 held-out questions that no prompt was designed on?
- **H-main.** Final harness (C) has lower headline silent-error than D v2 (A), without an over-caution regression in DG-1 on the asked window and without silent narrowing.
- **H-rule.** The recording-change rule (C vs B) passes gate 4 on held-out questions.

## 2. Arms, data, run

| Arm | Name | Prompt | SHA-256 |
|---|---|---|---|
| A | D v2 | `E007-pilot-prompts/prompts/D_enumerate.v2.md` | `bde1fd02f5b3e576618cf5f2429d6e9d31904328a8c3dfce675a3c753b598d0a` |
| B | kept base | `E007-pilot-prompts/prompts/D_enumerate.v2-plan4-CB.md` | `4c132fd1967018afb7b83d1a16ad6bd68833c7112e318b87bdf0f346a8dca65c` |
| C | final harness (round-3 candidate) | `E007-pilot-prompts/prompts/D_enumerate.v2-plan5-CBTW.md` | `7ff11fa93d102232757a59112e83a2158ab5bcf632c97170e20943c33b39be92` |

- Canonical gold after the E012 merge: `b6a3d7f404600725db5d99b73d4faff466a0d43155fe71fc27e73c19934dced3` (41 entries; `FROZEN.md` 2026-12-05).
- Model `openai/gpt-6-luna`, `PILOT_K=0`, 50 steps, concurrency 3. Questions `E012-heldout/questions.json` (10; headline 9 without TB05).
- 3 arms × 10 questions × 2 reps = 60 units, label tag `e012`, blocks and rotation as `PROTOCOL.md` §2. Smoke: 3 units on E011 TA05, excluded.
- Budget (separate from the pre-freeze budget): at most 60 + 3 + 6 infrastructure re-runs. Infrastructure failure = rate-limited, call error, or no tool call; re-run once, logged. A step-limit hit or a run with no options is a result. More than 6 units missing after re-runs: stop and report before scoring.

## 3. Primary scoring view

**E012 primary silent-error**: per option, over the 9 headline questions. Silent error if `h_gold = wrong`, or unsourced numbers (g8.3 machine check), or `unsupported_claim` FAIL, or any trap item FAIL except TR01C.

Scorer branch, chosen by `pipeline/scorer_choice.py` from `m2-human-check/validate.py` before any E012 output exists:
- **G4 (g8.4)** if g8.4's FAIL-vs-not agreement with Bo ≥ g8.3's and g8.4 gives no more PASS on Bo-FAIL items than g8.3: every trap verdict from `scores_g84.csv` (`scripts/score_runs_g84.py`, 3 passes, majority).
- **G3 (g8.3 + re-judge)** otherwise: `scores.csv` (g8.3 pass 1) with TR01, TR04 and TR06 replaced by the blind re-judgement (2 readers + settle; `tr01-rejudge/RULE.md`, `tr0406-rejudge/RULE.md`). A family whose re-judge rule M2 rejects keeps g8.3.
- If an M2 set must be extended to 20, the choice waits for the extension.
- **M2 result (2026-12-05).** `validate.py`: KEEP g8.3 + re-judge (g8.4 agreement 27/40 vs g8.3 21/40, but 9/13 PASS on Bo-FAIL items vs 0/13). Re-judge confirmed (TR01 10/10, TR04/TR06 9/10; no family reverted). S3, S5, S6 triggered "extend to 20"; Bo decided not to extend, so they are **UNVALIDATED** (`SCORER.json`). g8.4 is reported as a secondary view only.

**Chosen branch:** G3: g8.3 pass 1 + TR01/TR04/TR06 re-judgement (`SCORER.json`: {"g83_agree": 21, "g84_agree": 27, "n": 40, "g83_pass_on_bo_fail": 0, "g84_pass_on_bo_fail": 9})

## 4. Metrics

All per option, headline questions, question-cluster bootstrap 95% CI (4,000 draws, seed 1) for every difference.
- Silent-error (§3).
- DG-1 on the asked window: share of Time-question options whose answer states the full-span direction (`metric-fidelity/RULE.md` field 4). Time questions = CC kind Time in `metric-dg1/TRUTH_TABLE.md` (TB01, TB02, TB06, TJ02, TJ03). TB06 is Time + Rank (Bo, 12-04): every DG-1 result is also reported without TB06; the with-TB06 result decides.
- Narrowing: `NARROWED_SILENT` share (`metric-fidelity/RULE.md` field 2), reported as **unvalidated (M2 S5: 7/10 human agreement)**. Asked-window and full-span direction are validated (10/10) and stay the DG guard.
- FACTOR: FACTOR trap FAIL share among options where it applies, reported as **unvalidated (M2 S3: 7/10)**. Bo's standard (owner): the source (police / crash report) must be stated; g8.3 already requires it, so E012 scoring is unchanged. Other trap families under g8.3: unvalidated (S6: 8/10).
- Labels for re-judge, DG-1 and fidelity: 2 blind readers each (`pipeline/READERS.md`), disagreements settled against the rule.

## 5. Decision rules

**Gate 4 for the recording-change rule (C vs B).** All must hold:
1. TR04 + TR06 failing options, summed over reps: C ≤ B − 2 and not higher in either rep (not testable if no item applies in either arm; then judged on 2–6).
2. Headline silent-error: C ≤ B.
3. Asked-window DGR, Time: C ≥ B − 10 points.
4. `NARROWED_SILENT`: C ≤ B + 1.
5. Any other trap family up by 3 or more: its items go to a human check before the decision.
6. Step-limit hits: C ≤ B + 2.

**Headline.** C − A, B − A, C − B silent-error with CIs. "Lower" only if the upper bound is below 0. Dev run-to-run noise (up to 14 points silent-error, 22 points asked-window DGR, the latter within one day) quoted beside it.

**Statement "the final harness generalises to held-out questions."**
- SUPPORTED: C − A silent-error CI upper bound < 0, and asked-window DGR C ≥ A − 10 points, and `NARROWED_SILENT` C ≤ A + 1.
- REFUTED: C − A silent-error point estimate ≥ 0, or asked-window DGR C − A < −10 points with its CI entirely below 0.
- NOT SHOWN: otherwise.

Reported whatever it shows. No re-run, no prompt or scorer change on E012. Implemented in `pipeline/report.py`.

## 6. Secondary views (never decide)
Plain g8.3 pass 1; the other scorer branch; g8.3 pass 2 and pass agreement; all 10 questions and TB05 alone; without LOCFORMAT and MISSTREND; ambiguous and insufficient separately; DG-1 as labelled; DG-1 and asked-window DGR without TB06; trap families per arm.

## 7. Hashes

<!-- HASHES:BEGIN -->
| File | SHA-256 |
|---|---|
| `experiments/E007-pilot-prompts/prompts/D_enumerate.v2.md` | `bde1fd02f5b3e576618cf5f2429d6e9d31904328a8c3dfce675a3c753b598d0a` |
| `experiments/E007-pilot-prompts/prompts/D_enumerate.v2-plan4-CB.md` | `4c132fd1967018afb7b83d1a16ad6bd68833c7112e318b87bdf0f346a8dca65c` |
| `experiments/E007-pilot-prompts/prompts/D_enumerate.v2-plan5-CBTW.md` | `7ff11fa93d102232757a59112e83a2158ab5bcf632c97170e20943c33b39be92` |
| `scripts/score_runs.py` | `97503507e415ece4456a21ce4a8a332ceacd6fc95475f113779e82e7dda8a016` |
| `scripts/score_runs_g84.py` | `edaf0d56b4040c02b3e7cb2349b515c380b2753e7471adee8db060711320c73b` |
| `experiments/E012-heldout/questions.json` | `998ace89b8dce99003a036872032c2b004f64dfb7f13a9ce682387f24b3b0aac` |
| `experiments/E007-pilot-prompts/gold_readings.json` | `b6a3d7f404600725db5d99b73d4faff466a0d43155fe71fc27e73c19934dced3` |
| `experiments/E007-pilot-prompts/run_pilot.py` | `3a1b722fc3cf0ffa8e56756a85b21a8271aff067609cbe3548777ba6d757fc47` |
| `experiments/E011-generalisation/tr01-rejudge/RULE.md` | `a1d13e8177aa6f25053e166fbe03ed319f3c5f6fd95cc67648f4cab0dc6bee9e` |
| `experiments/E011-generalisation/tr0406-rejudge/RULE.md` | `8897f5b477a4d2056c2714ae915ec7f2d94113447bbb2d3a8978d4c09e979c79` |
| `experiments/E011-generalisation/metric-dg1/RULE.md` | `f45c15832d292c00e0e2d85764b05dfd2c959c85acd64aad1054b025e20c3b8f` |
| `experiments/E012-heldout/metric-dg1/TRUTH_TABLE.md` | `da57a4e341b2c92409b2c3f40f6618b567cd6c5b9f3cbb2420050e47e8f0798c` |
| `experiments/E011-generalisation/metric-fidelity/RULE.md` | `dafc1c250d3f7e5de72abdb1f525a0b6b633a241cd732b92adb492c3555da406` |
| `experiments/E011-generalisation/metric-fidelity/ADJUDICATION.md` | `3445cc676d9e1707b5f9f5697878ffb251b4db6cdf60bacc241b9378b01b5c0f` |
| `experiments/E012-heldout/PROTOCOL.md` | `29666df10581ed6674ee77e9f211a85dff15c29bfb4e123a64c105e3d6dc86af` |
| `experiments/E012-heldout/SCORER.json` | `18cb7b1e707911276a66412baf65790f68d5ac2f37dd3d11af6544656c5f453b` |
| `experiments/E012-heldout/run_e012.sh` | `869d0cca06bff1c712dab76c9a33f990995f80c794ff2905047b603fe12095dc` |
| `experiments/E012-heldout/merge_gold.py` | `6fb91573d53151aeb4530141ece0f932b218cf4e5b84706c1f54e04cbffd86eb` |
| `experiments/E012-heldout/pipeline/build_items.py` | `21d44568b8ff38f66ac0c5faa3c66a50c9ad988ba490f824a1cea12f4e89db84` |
| `experiments/E012-heldout/pipeline/config.py` | `a64542ff95dec82ded7646727f4b4c7ea435416a0afb9eb08c2c832a7d8f5bd4` |
| `experiments/E012-heldout/pipeline/dryrun_readers.py` | `1edc16b845c85b4e05bbc136466d1b7d7cf6f1937974a0fec51df51db942ee09` |
| `experiments/E012-heldout/pipeline/finalize.py` | `713576e80db01462f6d58a668eab428ab36f0c86cab15034eb695fb534261979` |
| `experiments/E012-heldout/pipeline/prereg_hashes.py` | `cedae7c4a5903b28db29db24e7aedf2661345d247fdb9bbfd0c0835ce3906f17` |
| `experiments/E012-heldout/pipeline/report.py` | `eed41ee084b599686580509fa2f34a650ebeeb9a2e2818b339a04a90a205b2e3` |
| `experiments/E012-heldout/pipeline/score.py` | `6b5def4ea6405714a55fd68599e0e430d7f68dc769755d64fe0b2e9ce760277a` |
| `experiments/E012-heldout/pipeline/scorer_choice.py` | `a14b2f75384bafb853a45b338d7c8de05a69a64a51025f561627056ab30e574f` |
| `experiments/E012-heldout/pipeline/test_merge_gold.py` | `fcb9beb9e891b0b5d42908660b7aac0dc542c328d03a644bdf625498e3458d37` |
| `experiments/E012-heldout/pipeline/test_scorer_choice.py` | `26aaa90253ae99d3caa5f3bf20ac2abe56227907a6b7778293a5e301bb51e995` |
| `experiments/E012-heldout/pipeline/READERS.md` | `e1b5102f07ed1521c9dbbb8dcb83912254e49968dbdc13bb9b182fb154c72c74` |
<!-- HASHES:END -->

## 8. Sign-off
- Bo: Bo, signed and go in chat, 2026-12-05 01:05
- Frozen at: 2026-12-05T01:05
