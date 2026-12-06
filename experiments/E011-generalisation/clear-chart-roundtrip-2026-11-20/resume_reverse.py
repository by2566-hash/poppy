#!/usr/bin/env python3
"""Resume only chart-only inference and similarity; never regenerate charts."""
from datetime import datetime
import json
from pathlib import Path
import subprocess
import sys
from zoneinfo import ZoneInfo

import run_pipeline as pipeline

HERE = Path(__file__).resolve().parent


def main():
    pipeline.configure()
    questions = json.loads((pipeline.EXP / 'questions.clear.json').read_text())['questions']
    summaries = []
    for q in questions:
        run = pipeline.EXP / 'results' / pipeline.LABEL / (q['id'] + '-r1')
        meta = json.loads((run / 'meta.json').read_text())
        if not meta.get('complete'):
            raise ValueError('Generation incomplete: ' + q['id'])
        summaries.append(meta)
    manifest = json.loads((HERE / 'generation_manifest.json').read_text())
    # Preserve the generation snapshot and verify that its chart files have not changed.
    for row in manifest:
        image = pipeline.REPO / row['chart_path']
        if pipeline.sha(image) != row['chart_sha256']:
            raise ValueError('Saved chart changed: ' + str(image))
    history = HERE / 'pause_history'
    history.mkdir(exist_ok=True)
    pause = HERE / 'PAUSE_AFTER_GENERATION'
    if pause.exists():
        pause.rename(history / 'PAUSE_AFTER_GENERATION')
    guard = HERE / '.work/image_01/PAUSE_GUARD.txt'
    if guard.exists():
        if list(guard.parent.iterdir()) != [guard]:
            raise ValueError('Unexpected files in the old pause-guard directory.')
        guard.rename(history / 'PAUSE_GUARD.txt')
        guard.parent.rmdir()
    pipeline.save(HERE / 'resume_receipt.json', {
        'timestamp': datetime.now(ZoneInfo('America/New_York')).isoformat(),
        'instruction': 'Run image-only reverse inference, save questions, then MiniLM cosine similarity.',
        'generator_runs_repeated': 0,
        'selection': 'maximum probability per question; retain exact ties',
        'reverse_model': pipeline.MODEL,
        'context': 'one new opencode run and isolated XDG_DATA_HOME per image; no session continuation',
        'original_questions_provided_to_reverse_model': False,
        'embedding_model': 'sentence-transformers/all-MiniLM-L6-v2',
    })
    pipeline.save(HERE / 'pipeline_state.json', {
        'state': 'reverse_inference_running', 'n_generation_runs': len(summaries),
        'n_generated_options': len(manifest), 'cosine_similarity_computed': False,
    })
    pipeline.reverse(questions, summaries)
    embedding_python = pipeline.REPO / 'experiments/E011-question-similarity/.venv/bin/python'
    subprocess.run([str(embedding_python), str(HERE / 'score_similarity.py')],
                   cwd=pipeline.REPO, check=True)
    pairs = json.loads((HERE / 'reverse_pairs.json').read_text())
    pipeline.save(HERE / 'pipeline_state.json', {
        'state': 'complete', 'timestamp': datetime.now(ZoneInfo('America/New_York')).isoformat(),
        'n_questions': len(questions), 'n_complete_generation_runs': len(summaries),
        'n_generated_options': len(manifest), 'n_reverse_inferred_charts': len(pairs),
        'n_original_questions_compared': len({r['question_id'] for r in pairs}),
        'cosine_similarity_computed': True,
        'original_questions_provided_to_reverse_model': False,
    })
    print('Reverse inference and cosine similarity complete.', flush=True)


if __name__ == '__main__':
    main()
