# E011 — Original versus reverse-inferred question similarity

Requested by Jamie on 2026-11-12. Scope is steps 1 and 2 only: build the paired text table,
then compute sentence-embedding cosine similarity. No field-level alignment verdicts, thresholds,
human labels, or LLM-judge calls are part of this experiment.

## Inputs and provenance

Original questions are read from the committed D v2 repeat-1 prompt files under E009.
The selected chart IDs and hashes are checked against Jamie's existing exported selection.
The earlier E010-reverse-inference folder is absent from the current working tree. Its inferred
question strings are restored verbatim from the 2026-11-05 conversation into
restored_inferred_questions.json; this is not a new image inference and does not restore the
missing raw model traces. This provenance is retained in the paired table and report.

## Fixed method

- Model: sentence-transformers/all-MiniLM-L6-v2, selected before scoring for compact local CPU use.
- Preserve the complete original input and inferred question.
- For the primary comparison, use the original text through its first question mark, removing
  only the separate chart-writing instruction that follows it. Preserve that instruction in its
  own column. Do not paraphrase, drop units, lowercase, or remove stopwords in preprocessing.
- Also score the full original input against the same inferred question as a sensitivity check.
- Encode texts with normalized embeddings; similarity is their dot product, equivalent to cosine.
  Cosine distance = 1 - cosine similarity. Report continuous scores; do not call them probabilities.
- Record the downloaded model revision, package versions, input hashes, and vectors.
- Use an isolated experiment venv with the existing system PyTorch; document dependency setup.

## Reproduce

    python3 prepare_pairs.py
    python3 -m venv --system-site-packages .venv
    .venv/bin/python -m pip install -r requirements.in
    .venv/bin/python download_model.py
    HF_HUB_OFFLINE=1 .venv/bin/python run_similarity.py

All commands above run from this experiment folder. Model download uses public weights and no
Luna API. The scorer loads the saved snapshot locally and makes no LLM calls.
