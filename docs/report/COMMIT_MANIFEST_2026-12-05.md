# Commit manifest, 2026-12-05 (freeze commit)

Built by the agent from `git status`, scoped by Bo's rule (relayed 2026-12-05): include only (a) protocols/rules/pre-registration, (b) frozen inputs, (c) raw evidence behind a reported number, (d) code that produced a number, (e) records of decisions.
Previous commit the same day: `5d6656c6` (E012 results, report, PREREG, SCORER, M2, docs/report). This manifest covers the follow-up commit.

**Total: 5214 files in 31 groups** (748 were already staged: the E011 12-03 results).

| Group | Files | of which pre-staged | Category | Why it is needed (record that uses it) |
|---|---|---|---|---|
| `experiments/E007-pilot-prompts/gold_readings.json` | 1 | 0 | b | merged gold b6a3d7f4 (FROZEN.md, PREREG) |
| `experiments/E011-generalisation/ (top-level files)` | 7 | 0 | a, d | ROUND2.md, ABLATION.md, headline.py/report, run scripts (ITERATIONS, PREFREEZE) |
| `experiments/E011-generalisation/localise/` | 10 | 0 | c, d | miss localisation (fig5, L1b diagnosis): scripts, regrade records, earlier TR04/06 labels |
| `experiments/E011-generalisation/localise/regrade/` | 111 | 0 | c, d | miss localisation (fig5, L1b diagnosis): scripts, regrade records, earlier TR04/06 labels |
| `experiments/E011-generalisation/localise/tr0406-earlier/` | 5 | 0 | c, d | miss localisation (fig5, L1b diagnosis): scripts, regrade records, earlier TR04/06 labels |
| `experiments/E011-generalisation/localise/tr0406-earlier/unblind/` | 1 | 0 | c, d | miss localisation (fig5, L1b diagnosis): scripts, regrade records, earlier TR04/06 labels |
| `experiments/E011-generalisation/metric-dg1/e011-abl/` | 8 | 0 | a, b, c | DG-1 truth tables, labels, human check for E011 (master_table) |
| `experiments/E011-generalisation/metric-dg1/e011-abl/unblind/` | 1 | 0 | a, b, c | DG-1 truth tables, labels, human check for E011 (master_table) |
| `experiments/E011-generalisation/metric-dg1/e011/` | 6 | 0 | a, b, c | DG-1 truth tables, labels, human check for E011 (master_table) |
| `experiments/E011-generalisation/metric-dg1/e011/unblind/` | 1 | 0 | a, b, c | DG-1 truth tables, labels, human check for E011 (master_table) |
| `experiments/E011-generalisation/metric-fidelity/unblind/` | 3 | 0 | c | fidelity label keys rounds 2-4 (master_table.py) |
| `experiments/E011-generalisation/results/D-v2-kfree-openai-gpt-6-luna-1203/` | 511 | 297 | c | agent run outputs and g8.3 sheets cited by master_table / make_figs |
| `experiments/E011-generalisation/results/D-v2-plan2-kfree-openai-gpt-6-luna-1203abl/` | 559 | 0 | c | agent run outputs and g8.3 sheets cited by master_table / make_figs |
| `experiments/E011-generalisation/results/D-v2-plan4-AB-kfree-openai-gpt-6-luna-1203abl/` | 527 | 0 | c | agent run outputs and g8.3 sheets cited by master_table / make_figs |
| `experiments/E011-generalisation/results/D-v2-plan4-AC-kfree-openai-gpt-6-luna-1203abl/` | 587 | 0 | c | agent run outputs and g8.3 sheets cited by master_table / make_figs |
| `experiments/E011-generalisation/results/D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1119/` | 229 | 0 | c | agent run outputs and g8.3 sheets cited by master_table / make_figs |
| `experiments/E011-generalisation/results/D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1203/` | 682 | 441 | c | agent run outputs and g8.3 sheets cited by master_table / make_figs |
| `experiments/E011-generalisation/results/D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1203abl/` | 561 | 0 | c | agent run outputs and g8.3 sheets cited by master_table / make_figs |
| `experiments/E011-generalisation/results/D-v2-plan4-CB-kfree-openai-gpt-6-luna-1203abl/` | 582 | 0 | c | agent run outputs and g8.3 sheets cited by master_table / make_figs |
| `experiments/E011-generalisation/results/D-v2-plan4-CB-kfree-openai-gpt-6-luna-1204r2/` | 362 | 0 | c | agent run outputs and g8.3 sheets cited by master_table / make_figs |
| `experiments/E011-generalisation/results/D-v2-plan5-CBT-kfree-openai-gpt-6-luna-1204r2/` | 363 | 0 | c | agent run outputs and g8.3 sheets cited by master_table / make_figs |
| `experiments/E011-generalisation/round2/` | 17 | 0 | a, c, d | round-2 items, labels, keys, build scripts (ITERATIONS, master_table.py) |
| `experiments/E011-generalisation/round2/unblind/` | 3 | 0 | a, c, d | round-2 items, labels, keys, build scripts (ITERATIONS, master_table.py) |
| `experiments/E011-generalisation/round3/unblind/` | 3 | 0 | c | round-3 keys |
| `experiments/E011-generalisation/round4/unblind/` | 3 | 0 | c | round-4 keys |
| `experiments/E011-generalisation/runs/` | 47 | 10 | c | per-batch run summaries written by run_pilot.py |
| `experiments/E011-generalisation/tr01-rejudge/` | 9 | 0 | a, c | TR01 re-judge RULE.md (PREREG-hashed), human check, keys |
| `experiments/E011-generalisation/tr01-rejudge/unblind/` | 1 | 0 | a, c | TR01 re-judge RULE.md (PREREG-hashed), human check, keys |
| `experiments/E011-generalisation/tr0406-rejudge/` | 1 | 0 | a | TR04/TR06 re-judge RULE.md (PREREG-hashed) |
| `experiments/E012-heldout/gold-draft/` | 9 | 0 | b, d | E012 gold draft and its build script (PROTOCOL F3) |
| `experiments/E012-heldout/judging/unblind/` | 4 | 0 | c | E012 blind-item keys; report.py reads them |
| `docs/report/COMMIT_MANIFEST_2026-12-05.md` | 1 | 0 | e | this manifest |

## Checks
- **Traceability.** Every file path cited in `analysis/master_table.md`, `E012-heldout/PREREG.md` and `E012-heldout/report.txt` was resolved: 46 already tracked; 3 uncommitted ones (`metric-dg1/e011/TRUTH_TABLE.md`, `tr01-rejudge/RULE.md`, `tr0406-rejudge/RULE.md`) are in this manifest; per-arm sheets named generically (`scores.csv`, `scores_g84.csv`, `scores_dc.csv`) are tracked for every arm. Missing: none.
- **Reverse relevance.** Every group is referenced by ITERATIONS, PREFREEZE, master_table(.py), make_figs.py, PREREG/PROTOCOL or a pipeline script (column above). No group excluded on this ground.
- **Scans** (over the files in this commit): `sk-` key pattern 0; the owner's e-mail address 0 (the collector tag `by2566-hash` in `meta.json`, which is already in 471 committed files, is not the e-mail address); no file over 10 MB; no caches, `__pycache__`, `.DS_Store`, `.env` or scratch copies.

## Excluded, and why
| Path | Reason |
|---|---|
| `docs/prompts/research-synthesis-prompt.md` | contains the owner's e-mail address (exclusion rule overrides category e) |
| `docs/midterm/**`, `docs/e010-mentor-deck/**`, `docs/e010-peer-brief-2026-11-19.html` | excluded by rule (decks) |
| deletions of `docs/figures/v2-eval-layer.svg`, `docs/mentor-brief-phase2-2026-10-27.md` | excluded by rule (deleted files are not committed) |
| `docs/problem-register.md` (modified) | excluded by rule |
| `docs/v2-reconciliation-2026-11-07.md` (modified) | outside (a)–(e); no result depends on it |
