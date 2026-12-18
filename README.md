# Poppy — when can we trust an AI-generated chart?

NYU Center for Data Science × Honda Research Institute (99P Labs) capstone, Fall 2026.

An AI agent can pull the right rows, do the arithmetic and draw a clean chart, and still leave the reader with a conclusion the data cannot support. We call that a **silent error**: a chart and written answer that mislead but look complete. Poppy is an agent that answers vague questions about NYC crash data with charts, and an evaluation that counts its silent errors.

**Status:** complete (December 2026).

## Result

Pre-registered held-out test: 9 new questions × 2 runs, GPT-6 Luna.

| Agent | What it does | Chart options with a silent error |
|---|---|---|
| Baseline | Lists the possible readings of the question, each with a probability | 63% (27/43) |
| Checked | Adds Plan → Check → Finalize, a missing-value check and a denominator note | 70% (28/40) |
| **Final** | Adds year-by-year recording checks and requires the answer to name any recording change | **38% (15/40)** |

- Final vs. Checked: −32 percentage points, 95% interval [−55, −12].
- Final vs. Baseline: −25 [−52, −1]. Under two other scoring methods this interval includes zero.
- Separate test on 20 clear questions: a fresh model session shown only the chart recovered a question close to the original (mean cosine similarity 0.905, range 0.788–0.981). This measures whether the chart communicates the question, not whether its numbers are right.

Limits: one model, one dataset, nine questions. Vehicle-coding errors were not fixed (8, 9 and 8 failures). Whether readers are actually misled was not tested.

## How the final agent works

![Final agent architecture](docs/report/capstone/figures/agent_architecture.svg)

The agent samples several readings of the question, then takes each one through Plan, Check, Finalize, Run and Review. Orange marks the two additions in the final agent.

## Final deliverables

| Deliverable | Where |
|---|---|
| Report, as submitted (author emails removed) | [`docs/report/capstone/final/Report_final.pdf`](docs/report/capstone/final/Report_final.pdf) |
| Poster, as presented (36 × 24 in) | [`docs/report/capstone/final/poppy_poster.pdf`](docs/report/capstone/final/poppy_poster.pdf) |
| Blog, published by 99P Labs on Medium | [The crash counts were right. What could the chart actually tell us?](https://medium.com/99p-labs/the-crash-counts-were-right-what-could-the-chart-actually-tell-us-ba4007ef7a0f) · [repository copy](docs/report/capstone/blog.md) |
| Methods supplement | [`docs/report/capstone/methods_supplement.pdf`](docs/report/capstone/methods_supplement.pdf) |
| Final agent: runs the final configuration on one question | [`final-code/`](final-code/) |
| Held-out test: pre-registration, outputs, scoring and report | [`experiments/E012-heldout/`](experiments/E012-heldout/) |
| Claims and evidence: every reported number linked to the file that produced it | [`docs/report/capstone/claims.md`](docs/report/capstone/claims.md) |
| Experiments log: every experiment, including the ones that failed | [`experiments/LOG.md`](experiments/LOG.md) |
| Learnings field guide: 20 lessons for a future builder | [`docs/FIELD_GUIDE.md`](docs/FIELD_GUIDE.md) |

Earlier versions with LaTeX source, same held-out results: [`report.pdf`](docs/report/capstone/report.pdf) / [`report.tex`](docs/report/capstone/report.tex) (four pages, before the reverse-inference question was added) and [`poster.pdf`](docs/report/capstone/poster.pdf) / [`poster.tex`](docs/report/capstone/poster.tex).

## What we learned

1. **Check the claim, not the number.** A check on 307 numbers found no real errors; the numbers were right and the conclusions were wrong.
2. **Give the agent a step to do, not facts to know.** A data summary in the prompt did not help. A required check step did.
3. **Finding a problem is not reporting it.** The agent often found a recording change in its own check and left it out of the answer, unless a rule required it.
4. **Pair the error metric with a guardrail.** One rule cut silent errors by making the agent stop stating trends (22 of 23 answers without the rule, 1 of 23 with it). We removed it.
5. **Audit the grader.** A grader that agreed with the human more often also passed 9 of 13 answers the human had failed. We rejected it.

The full list is in the [field guide](docs/FIELD_GUIDE.md).

## Run the final agent

See [`final-code/README.md`](final-code/README.md). One command takes one question and saves every chart option with its values, plan, data checks and answer. It needs an API key for GPT-6 Luna, kept outside the repository.

## Earlier phases

The project began in October as a study of when an agent should ask, enumerate readings, or proceed. These documents record that phase.

![Phase 1 workflow](docs/figures/phase1-workflow.svg)

| Document | What it holds |
|---|---|
| [`docs/status-2026-10-14.md`](docs/status-2026-10-14.md) | Status on 2026-10-14, how one run works, why runs got stuck, how to try it yourself |
| [`docs/phase1-abc-design.md`](docs/phase1-abc-design.md) | Phase 1: experiments A (baseline), B (add a review step), C (self-check prompt) — story, workflow, controls, evaluation, predictions |
| [`docs/mentor-brief-2026-10-09.md`](docs/mentor-brief-2026-10-09.md) | Brief prepared for the 2026-10-09 mentor meeting |
| [`docs/direction-v1.md`](docs/direction-v1.md) | Core research question, agent behavior, evaluation layers, baselines |
| [`docs/scenario-data-v1.md`](docs/scenario-data-v1.md) | Scenario (NYC traffic safety, journalist / fact-checker persona), data bundle, trap catalog TR01–TR17 |
| [`docs/decide-layer-v1.md`](docs/decide-layer-v1.md) | Decision layer (`decide()`) backends: local LLM logprobs, Jev, Clef-flash |
| [`AGENTS.md`](AGENTS.md) | Rules for coding agents working in this repo |

## Layout

```
docs/            direction, scenario, design notes, field guide
experiments/     one folder per experiment (TASK.md, scripts, results, REPORT.md) + LOG.md
final-code/      the final agent as a standalone command
data/raw/        downloaded source files (git-ignored)
data/processed/  derived Parquet (git-ignored)
```

## Reproduce the data

```bash
curl -L -o data/raw/nyc_crashes_h9gi-nx95.csv "https://data.cityofnewyork.us/api/views/h9gi-nx95/rows.csv?accessType=DOWNLOAD"
python3 experiments/E001-data-card/run_experiment.py   # needs duckdb (pip install duckdb)
```

The NYC source froze updates at 2026-06-15; results here use the snapshot downloaded on 2026-10-03.

## Team

Bo Yu, Chloe He and Jintong Li (NYU Center for Data Science). Mentors: Ryan Lingo and Rajeev Chhajer (Honda Research Institute, 99P Labs).
