# Poppy — agentic data visualization for vague questions

NYU Center for Data Science × Honda Research Institute (99P Labs) capstone, Fall 2026.

Poppy is an agent that receives a **vague analytical question** over public data, decides whether to **ask** a clarifying question, **enumerate** legitimate interpretations, or **proceed**, then produces visualizations with rationale and flags data traps that would mislead the answer. About 80% of the work is evaluation.

**Status:** complete (December 2026). The final report, poster, blog and agent are listed below. The documents further down record earlier phases.

## Final deliverables

| Deliverable | Where |
|---|---|
| Report, as submitted (author emails removed) | [`docs/report/capstone/final/Report_final.pdf`](docs/report/capstone/final/Report_final.pdf) |
| Report, earlier four-page version with LaTeX source (same held-out results; the submitted version adds the reverse-inference question) | [`docs/report/capstone/report.pdf`](docs/report/capstone/report.pdf) |
| Methods supplement | [`docs/report/capstone/methods_supplement.pdf`](docs/report/capstone/methods_supplement.pdf) |
| Poster (36 × 24 in) | [`docs/report/capstone/poster.pdf`](docs/report/capstone/poster.pdf) |
| Blog | [`docs/report/capstone/blog.md`](docs/report/capstone/blog.md) |
| Claims and evidence: every reported number linked to the file that produced it | [`docs/report/capstone/claims.md`](docs/report/capstone/claims.md) |
| Final agent: runs the final configuration (PCF-final) on one question | [`final-code/`](final-code/) |
| Held-out test: pre-registration, outputs, scoring and report | [`experiments/E012-heldout/`](experiments/E012-heldout/) |
| Experiments log: every experiment, including the ones that failed | [`experiments/LOG.md`](experiments/LOG.md) |
| Learnings field guide: 20 lessons for a future builder | [`docs/FIELD_GUIDE.md`](docs/FIELD_GUIDE.md) |

## Earlier phases

![Phase 1 workflow](docs/figures/phase1-workflow.svg)

| Document | What it holds |
|---|---|
| [`docs/status-2026-10-14.md`](docs/status-2026-10-14.md) | Status on 2026-10-14, how one run works, why runs got stuck, how to try it yourself |
| [`docs/phase1-abc-design.md`](docs/phase1-abc-design.md) | Phase 1: experiments A (baseline), B (add a review step), C (self-check prompt) — story, workflow, controls, evaluation, predictions |
| [`docs/mentor-brief-2026-10-09.md`](docs/mentor-brief-2026-10-09.md) | Brief prepared for the 2026-10-09 mentor meeting |
| [`docs/direction-v1.md`](docs/direction-v1.md) | Core research question, agent behavior, evaluation layers, baselines |
| [`docs/scenario-data-v1.md`](docs/scenario-data-v1.md) | Scenario (NYC traffic safety, journalist / fact-checker persona), data bundle, trap catalog TR01–TR17 |
| [`docs/decide-layer-v1.md`](docs/decide-layer-v1.md) | Decision layer (`decide()`) backends: local LLM logprobs, Jev, Clef-flash |
| [`experiments/LOG.md`](experiments/LOG.md) | Experiments log |
| [`docs/FIELD_GUIDE.md`](docs/FIELD_GUIDE.md) | Learnings field guide |
| [`AGENTS.md`](AGENTS.md) | Rules for coding agents working in this repo |

## Layout

```
docs/            direction, scenario, design notes, field guide
experiments/     one folder per experiment (TASK.md, scripts, results, REPORT.md) + LOG.md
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
