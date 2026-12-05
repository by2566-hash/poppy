# E011: clear-question chart generation — paused before reverse inference

20/20 runs completed, with 27 saved chart options. Every PNG opens successfully and has a plotted-values CSV.

Generator: GPT-6 Luna; frozen E010-v4; one run per question, free number of options, 50-step cap. The team data fingerprint and environment checks passed. Independent SQL answers were saved before generation.

**Paused at Jamie's request. No reverse inference on these charts and no cosine similarity were performed.** The separate image-access canary is a preflight only.

| Question | Completed | Chart options | Steps | Seconds |
|---|---|---:|---:|---:|
| TC01 | True | 1 | 21 | 94.2 |
| TC02 | True | 2 | 21 | 134.3 |
| TC03 | True | 1 | 18 | 114.3 |
| TC04 | True | 2 | 23 | 134.3 |
| TC05 | True | 1 | 17 | 108.3 |
| TC06 | True | 1 | 17 | 126.3 |
| TC07 | True | 2 | 30 | 238.6 |
| TC08 | True | 1 | 20 | 118.3 |
| TC09 | True | 1 | 30 | 164.4 |
| TC10 | True | 2 | 32 | 186.5 |
| TC11 | True | 1 | 20 | 112.3 |
| TC12 | True | 1 | 20 | 114.3 |
| TC13 | True | 1 | 22 | 134.3 |
| TC14 | True | 1 | 40 | 214.6 |
| TC15 | True | 2 | 34 | 298.9 |
| TC16 | True | 1 | 27 | 180.4 |
| TC17 | True | 2 | 23 | 166.4 |
| TC18 | True | 1 | 22 | 132.3 |
| TC19 | True | 1 | 20 | 146.4 |
| TC20 | True | 2 | 20 | 200.5 |

## Output files

- All run outputs: `../results/D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1120-clear/` (one folder per question).
- Input questions: `../clear_questions.md`, `../questions.clear.json`.
- `generation_manifest.csv` / `.json`: each chart with its probability, reason, conclusion, explanation and source path.
- `pipeline_state.json`: machine-readable saved counts and pause state.

Completion and PNG verification are artifact checks; they do not establish numerical correctness or visualization quality. Reference SQL validates answerability, not every model-generated calculation.
