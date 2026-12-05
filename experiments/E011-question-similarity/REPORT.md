# E011 — Question pair cosine similarity

7 paired chart readings from 6 original questions scored locally.

Model: `sentence-transformers/all-MiniLM-L6-v2`; revision `1110a243fdf4706b3f48f1d95db1a4f5529b4d41`. Primary scores compare the analytical question only; full-input scores retain the chart-writing instruction.

| Chart | Cosine similarity: analytical question | Cosine distance | Cosine similarity: full input |
|---|---:|---:|---:|
| K1-option-1 | 0.9976 | 0.0024 | 0.9976 |
| K2-option-1 | 0.7650 | 0.2350 | 0.7650 |
| K3-option-1 | 0.8999 | 0.1001 | 0.8999 |
| A1-option-1 | 0.6831 | 0.3169 | 0.6834 |
| A1-option-3 | 0.6370 | 0.3630 | 0.6021 |
| A2-option-1 | 0.5088 | 0.4912 | 0.5926 |
| I1-option-2 | 0.7821 | 0.2179 | 0.8088 |

## Scope and provenance

Restored verbatim from the GPT-6 Luna image-only inference questions shown in the conversation on 2026-11-05. The original local E010-reverse-inference files are absent; no new inference was performed.

Original questions were read from committed D v2 repeat-1 prompts. Selected image hashes match the existing export manifest. The complete question pair table is in question_pairs.csv and question_pairs.md.

No questions were paraphrased during preprocessing. Only a separate instruction after the first question mark is removed for the analytical-input score; it remains in the full-input sensitivity score. All texts fit the model input length.

Only pairing and embedding scoring were performed. There are no field-level verdicts, thresholds, or LLM-judge calls. Cosine similarity is not the probability of answering the question correctly. Similar language can still contain a different denominator, metric, or population. The two A1 rows share one original question and are not independent observations.

## Environment

A new experiment-local .venv was created with --system-site-packages to reuse existing system PyTorch. Additional dependencies were installed inside that venv; installation freeze is saved in requirements-resolved.txt. The public embedding model was downloaded once to the experiment cache. Scoring ran offline on CPU; no Luna API or dataset download was used.

## Files

- question_pairs.csv / .json / .md: paired questions and provenance.
- results/similarity_results.csv / .json: each pair and continuous similarity scores.
- results/metadata.json: model revision, package versions, and input hashes.
- results/embeddings.npz: normalized vectors and their input texts.
- prepare_pairs.py, download_model.py, run_similarity.py: reproduction scripts.
