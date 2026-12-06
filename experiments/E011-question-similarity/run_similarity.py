#!/usr/bin/env python3
"""Compute continuous cosine similarities only; no LLM calls or alignment judgments."""
import csv
from datetime import datetime
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import platform
import sys
from zoneinfo import ZoneInfo

HERE = Path(__file__).resolve().parent
os.environ['HF_HOME'] = str(HERE/'.cache/huggingface')
os.environ['HF_HUB_OFFLINE'] = '1'
os.environ['TRANSFORMERS_OFFLINE'] = '1'
os.environ['HF_HUB_DISABLE_TELEMETRY'] = '1'
os.environ['TOKENIZERS_PARALLELISM'] = 'false'
import numpy as np
from sentence_transformers import SentenceTransformer


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    rows = json.loads((HERE/'question_pairs.json').read_text())
    snapshot = json.loads((HERE/'model_snapshot.json').read_text())
    model = SentenceTransformer(snapshot['snapshot_path'], device='cpu', local_files_only=True,
                                trust_remote_code=False)
    texts = list(dict.fromkeys(text for row in rows for text in [
        row['original_question_full'], row['original_analytical_question'], row['inferred_question']]))
    vectors = model.encode(texts, normalize_embeddings=True, show_progress_bar=False,
                           batch_size=16, convert_to_numpy=True)
    if not np.isfinite(vectors).all() or not np.allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-5):
        raise ValueError('Non-finite or non-normalized embeddings.')
    if max(len(model.tokenizer.encode(t)) for t in texts) > model.max_seq_length:
        raise ValueError('A question would be truncated by the model.')
    embeddings = dict(zip(texts, vectors))
    results = []
    for row in rows:
        inferred = embeddings[row['inferred_question']]
        primary = float(np.clip(embeddings[row['original_analytical_question']] @ inferred, -1, 1))
        full = float(np.clip(embeddings[row['original_question_full']] @ inferred, -1, 1))
        results.append({**row, 'cosine_similarity_analytical': primary,
                        'cosine_distance_analytical': 1-primary,
                        'cosine_similarity_full_input': full,
                        'cosine_distance_full_input': 1-full})
        print(f"{row['pair_id']}: analytical={primary:.6f} full_input={full:.6f}", flush=True)
    output = HERE/'results'
    output.mkdir(exist_ok=True)
    with (output/'similarity_results.csv').open('w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
    (output/'similarity_results.json').write_text(json.dumps(results, ensure_ascii=False, indent=2)+'\n')
    np.savez_compressed(output/'embeddings.npz', texts=np.asarray(texts), embeddings=vectors)
    metadata = {'timestamp': datetime.now(ZoneInfo('America/New_York')).isoformat(),
                'model': snapshot['model'], 'model_revision': snapshot['revision'],
                'device': 'cpu', 'embedding_dimension': vectors.shape[1],
                'max_sequence_length': model.max_seq_length, 'normalized_embeddings': True,
                'primary_input': 'original_analytical_question vs verbatim inferred_question',
                'sensitivity_input': 'original_question_full vs verbatim inferred_question',
                'python': sys.version, 'platform': platform.platform(),
                'packages': {p: importlib.metadata.version(p) for p in [
                    'sentence-transformers', 'transformers', 'huggingface_hub', 'torch', 'numpy']},
                'input_sha256': sha(HERE/'question_pairs.json'),
                'script_sha256': sha(Path(__file__)),
                'n_chart_pairs': len(rows), 'n_original_questions': len({r['question_id'] for r in rows}),
                'inference_provenance': rows[0]['inference_provenance'],
                'new_llm_calls': 0, 'alignment_labels_computed': False}
    (output/'metadata.json').write_text(json.dumps(metadata, indent=2)+'\n')
    lines = ['# E011 — Question pair cosine similarity', '',
             f"{len(rows)} paired chart readings from {metadata['n_original_questions']} original questions scored locally.", '',
             f"Model: `{snapshot['model']}`; revision `{snapshot['revision']}`. Primary scores compare the analytical question only; full-input scores retain the chart-writing instruction.", '',
             '| Chart | Cosine similarity: analytical question | Cosine distance | Cosine similarity: full input |',
             '|---|---:|---:|---:|']
    for row in results:
        lines.append(f"| {row['pair_id']} | {row['cosine_similarity_analytical']:.4f} | {row['cosine_distance_analytical']:.4f} | {row['cosine_similarity_full_input']:.4f} |")
    lines += ['', '## Scope and provenance', '',
              rows[0]['inference_provenance'], '',
              'Original questions were read from committed D v2 repeat-1 prompts. Selected image hashes match the existing export manifest. '
              'The complete question pair table is in question_pairs.csv and question_pairs.md.', '',
              'No questions were paraphrased during preprocessing. Only a separate instruction after the first question mark is removed for the analytical-input score; it remains in the full-input sensitivity score. All texts fit the model input length.', '',
              'Only pairing and embedding scoring were performed. There are no field-level verdicts, thresholds, or LLM-judge calls. '
              'Cosine similarity is not the probability of answering the question correctly. Similar language can still contain a different denominator, metric, or population. '
              'The two A1 rows share one original question and are not independent observations.', '',
              '## Environment', '',
              'A new experiment-local .venv was created with --system-site-packages to reuse existing system PyTorch. '
              'Additional dependencies were installed inside that venv; installation freeze is saved in requirements-resolved.txt. '
              'The public embedding model was downloaded once to the experiment cache. Scoring ran offline on CPU; no Luna API or dataset download was used.', '',
              '## Files', '',
              '- question_pairs.csv / .json / .md: paired questions and provenance.',
              '- results/similarity_results.csv / .json: each pair and continuous similarity scores.',
              '- results/metadata.json: model revision, package versions, and input hashes.',
              '- results/embeddings.npz: normalized vectors and their input texts.',
              '- prepare_pairs.py, download_model.py, run_similarity.py: reproduction scripts.', '']
    (HERE/'REPORT.md').write_text('\n'.join(lines))
    print('Saved report:', HERE/'REPORT.md', flush=True)


if __name__ == '__main__':
    main()
