# Clear-question charts and image-only reverse inference

Jamie requested this batch on 2026-11-20. Keep the experiment folder named E011-generalisation.

**Historical instruction (2026-11-20): finish and save generation, then pause.**
**Resumed by Jamie on 2026-12-04:** run image-only reverse inference in fresh contexts, save the inferred
questions, and compute MiniLM cosine similarity. The old pause flags are retained in `pause_history/`.
The generation stage is complete and is not repeated. Use `resume_reverse.py` for this continuation.

- Add twenty explicit questions TC01–TC20 to questions.json, preserving the existing TA/TI entries;
  also save questions.clear.json and clear_questions.md.
- Validate each question with independently saved DuckDB SQL on the pinned team Parquet.
- Generate with frozen E010-v4 (D_enumerate.v2-plan4-ACB.md), GPT-6 Luna, free k, 50 steps,
  600 seconds, concurrency 1, one repetition per question. Preserve failures and traces.
- Select the maximum-probability image per complete run, retaining every exact tie.
- In fresh read-only contexts, give Luna only one anonymously named chart image at a time.
  Do not supply the original question, probability, values, answer, explanation, plan or checks.
- Compare the saved inferred question with the original using the same locally cached MiniLM as E011-question-similarity.
  Report cosine similarity for the analytical question and full original input. No LLM alignment judge or g8.3 scoring.

Questions are saved and SHA-256 frozen before model calls. No generator prompt is changed.
This is a chart-only check: titles and captions remain visible. It is distinct from the values-only T3 protocol.
Same model family generates and reads the chart, with separate contexts. Similarity is not correctness.

The public CSV downloaded initially differed from the pinned snapshot and was deleted at Jamie's request.
The original Parquet supplied in Downloads was fingerprint-verified and copied into data/processed.
Receipt and rejected-download history are retained here. No credentials enter prompts or results.

Credential handling updated 2026-12-04: Jamie's key was moved out of the repository to
`~/.config/poppy/credentials.env` (mode 0600); the repository `.env` was removed. Environment setup
and model configuration code were not changed. For future API runs, load that external file only
inside a single-run subprocess, without exporting the key into the parent shell or other projects.

Run from the repository root with the external team venv:

    ~/.poppy/venv/bin/python experiments/E011-generalisation/clear-chart-roundtrip-2026-11-20/run_pipeline.py

The pipeline resumes saved generation and reverse-inference records. The existing embedding environment is reused;
no package installation or training is part of this batch. Results are saved incrementally.
