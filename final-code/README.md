# Poppy final chart-generation harness

Give the agent one question. It saves every supported chart option, then exports the option(s) with the highest model-assigned probability. One successful run produces `best.png`, its answer and values, and all other options as backups.

## Run a question

From the Poppy repository:

```bash
cd /Users/jamie/Desktop/capstone/poppy
"$HOME/.poppy/venv/bin/python" final-code/run.py "How many pedestrians were killed in NYC each year from 2013 to 2025?"
```

Or start without a question and type it when asked:

```bash
"$HOME/.poppy/venv/bin/python" final-code/run.py
```

For a longer question, create a UTF-8 text file and run:

```bash
"$HOME/.poppy/venv/bin/python" final-code/run.py --question-file /absolute/path/question.txt
```

Each invocation makes one new agent run. It may contain multiple model requests and Python tool calls. It does not continue an earlier conversation. The API run can incur charges. There are no automatic reruns after failures.

## Where the results go

Each run has a new timestamp/UUID folder under `final-code/outputs/`. Existing runs are never overwritten.

```text
outputs/<run-id>/
  best.png                 # highest-probability chart for convenient viewing
  best_values.csv          # numbers plotted in best.png
  best_answer.md           # selected answer, reason and interpretation
  best-options/            # all maximum-probability charts, including exact ties
  all-options/             # ALL charts, values, plans, data checks and options.json
  analysis-code/           # Python written outside out/ (when present)
  question.txt             # your original question
  prompt.md                # full question + dictionary + frozen instructions
  response.md              # agent's final response
  selection.json           # selection IDs, probabilities and tie policy
  data_receipt.json        # verified team-data fingerprint
  run.json                 # status, model, budget, versions, hashes, tool/token counts
  events.jsonl             # model/tool trace
  stderr.log               # local diagnostic log
  opencode.json            # effective run configuration
outputs/latest.json        # points to the latest SUCCESSFUL run
```

The terminal prints the exact result folder and `best.png` path when done. Open that folder in Finder. Python scripts written inside the agent's `out/` are preserved inside `all-options/`; scripts written elsewhere are also collected in `analysis-code/`. If probabilities tie, `best.png` displays the smallest option ID for convenience; `best-options/` preserves every tied maximum. All options, including the selected option, remain in `all-options/`.

**Probability is the model's weight for a framing, not its probability of being correct.** Selecting the maximum does not evaluate the chart. There may be only one defensible option; the prompt forbids padding. No reverse inference or cosine scoring is performed here.

## Final model and workflow

| Item | Frozen setting |
|---|---|
| Model | `openai/gpt-6-luna`, called through OpenCode |
| Generator prompt | E010-v4: `D_enumerate.v2-plan4-ACB.md`, copied byte-for-byte to `prompts/generate.v4.md` |
| Prompt SHA-256 | `80677c7899499bc1ad6cb42831fcb8d19958ea5a65741e7d300deab93d42beae` |
| Options per question | Free k; no fixed three-option requirement |
| Budget | 50 steps; 600 seconds per agent run |
| Data | Original team `data/processed/nyc_crashes.parquet`; verified fingerprint |
| Analysis window | Determined by the question and plan; ask explicitly for 2013–2025 for the complete-year window |
| Python | Existing external `~/.poppy/venv`, Python 3.13.x, pinned packages |
| OpenCode | 1.18.34 |

The model itself is hosted remotely; there are no model weights or training jobs in this folder. `settings.json` records the model ID and configuration.

For each defensible framing, the frozen prompt asks the model to:

1. Write an initial plan: answerability, measure, denominator, population, filters, years and groups.
2. Query data quality for the planned columns/population; check filter-column missingness before filtering. Save check facts without calculating outcome results in this stage.
3. Finalize the plan and limitations. If a question is unsupported, explain that limitation before any supported substitute.
4. Write and execute analysis code locally, saving a PNG and plotted-values CSV.
5. Review its work once, correct problems, and save each option's probability, reason, answer and interpretation.

The Python harness runs the agent, checks output files, and selects the maximum probability. It does not decide the analysis or draw charts itself. Planning and self-review are prompt instructions; the harness does not independently verify that every reasoning step was followed.

## Credentials stay outside Git

The default credential file is `~/.config/poppy/credentials.env`, outside the repository. It contains `OPENAI_API_KEY=...`. **Do not create a key-bearing `.env` inside Poppy.** The harness reads this external file directly and passes the key only to its OpenCode subprocess. It never changes the parent Terminal environment or installs global OpenCode credentials. Model-executed shell/Python commands have `OPENAI_API_KEY` removed and cannot read the credential file.

Generated run folders are Git-ignored. Neither the external credential file nor data are bundled. No existing environment setup, global configuration or original experiment source is modified by this harness.

## Check before spending API calls

```bash
"$HOME/.poppy/venv/bin/python" final-code/run.py --check
```

This checks package/OpenCode versions, data fingerprint, external credentials, sandbox imports, denied credential/repository reads and denied network access for tool-executed Python. It makes no model API call.

To save the rendered prompt without calling the model:

```bash
"$HOME/.poppy/venv/bin/python" final-code/run.py --dry-run "How many pedestrians were killed in NYC each year from 2013 to 2025?"
```

The team environment is already installed on Jamie's computer. `requirements.txt` records its pinned libraries; this folder installs nothing. The implementation currently requires macOS because it uses `sandbox-exec`. If copying this folder to another machine, supply the team Parquet and configure its own external Poppy credential. `--data`, `--credentials` and `--output-dir` accept explicit paths; the data must still match the team fingerprint.

## Code map and provenance

| File | Responsibility |
|---|---|
| `run.py` | CLI, preflight, scoped credential loading, rendering, run records and orchestration |
| `engine.py` | Fresh OpenCode session, offline local tools, step progress, timeout and process cleanup |
| `artifacts.py` | Validate outputs, preserve all files, choose highest probability and handle ties |
| `prompts/generate.v4.md` | Exact frozen generator prompt |
| `prompts/data_dictionary.txt` | Exact dictionary from E006 `common.py` |
| `config/opencode.json` | Enumerate tool permissions and 50-step budget |
| `settings.json` | Final model, hashes, package pins, data fingerprint and timeout |
| `tests/test_harness.py` | Offline regression tests for export, invalid outputs, ties and completion |

No imports from `experiments/` are needed to run. The controller adapts the arm-D execution logic from `experiments/E007-pilot-prompts/run_pilot.py` and `experiments/E006-mimo-screen/run_screen.py`. The generator prompt and dictionary are unchanged. Controller changes: one arbitrary question instead of a question-set experiment, no implicit retries, outside-repo credentials, stronger tool read/environment isolation, PNG/probability validation, backup export and maximum-probability selection. Original experiment code is unchanged.

A run needs a final `ANSWER`, valid options, distinct framing definitions, finite probabilities in [0,1] summing to 1 within 0.05, and readable PNG/nonempty values files. On failure, partial results remain saved, the exit code is nonzero, and `latest.json` is not advanced. These are completion checks, not numerical correctness grading.

Offline tests:

```bash
"$HOME/.poppy/venv/bin/python" -m unittest discover -s final-code/tests -v
```

See `VALIDATION.md` for the completed live example and offline replay evidence.
