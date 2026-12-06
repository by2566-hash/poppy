#!/usr/bin/env python3
"""Audit saved blind inference records and summarize computed similarity scores."""
import csv
import hashlib
import json
from pathlib import Path
import statistics

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    pairs = json.loads((HERE / 'reverse_pairs.json').read_text())
    expected = (HERE / 'reverse_prompt.md').read_text()
    sessions = []
    audit = []
    for row in pairs:
        record = HERE / 'reverse_inference' / row['blind_id']
        meta = json.loads((record / 'meta.json').read_text())
        got = json.loads((record / 'inference.json').read_text())
        assert (record / 'prompt.md').read_text() == expected
        assert not meta['original_question_provided']
        assert meta['tool_calls'] == 0 and meta['exit'] == 0
        assert not meta['errors'] and not meta['timed_out']
        assert got['image_readable'] and got['inferred_question'] == row['inferred_question']
        assert meta['image_sha256'] == row['chart_sha256']
        work = HERE / '.work' / row['blind_id']
        assert sha(work / 'chart.png') == row['chart_sha256']
        assert not (work / '.ocdata').is_symlink()
        events = [json.loads(line) for line in (record / 'events.jsonl').read_text().splitlines() if line.strip()]
        ids = {e['sessionID'] for e in events if e.get('sessionID')}
        assert len(ids) == 1
        session = ids.pop()
        sessions.append(session)
        audit.append({'question_id': row['question_id'], 'blind_id': row['blind_id'],
                      'session_id': session, 'tool_calls': 0, 'image_sha256': row['chart_sha256'],
                      'same_fixed_prompt': True, 'original_question_provided': False})
    assert len(sessions) == len(set(sessions)), 'A session was reused across images.'
    scores = json.loads((HERE / 'roundtrip_similarity.json').read_text())
    assert len(scores) == len(pairs) == 20
    summary = {'n_question_pairs': len(scores), 'n_distinct_sessions': len(set(sessions)),
               'reverse_model': 'openai/gpt-6-luna', 'embedding_model': 'sentence-transformers/all-MiniLM-L6-v2',
               'metric': 'cosine_similarity_analytical', 'n_generation_runs_repeated': 0,
               'mean': statistics.mean(r['cosine_similarity_analytical'] for r in scores),
               'median': statistics.median(r['cosine_similarity_analytical'] for r in scores)}
    for label, fn in [('lowest', min), ('highest', max)]:
        row = fn(scores, key=lambda r: r['cosine_similarity_analytical'])
        summary[label] = {'question_id': row['question_id'], 'score': row['cosine_similarity_analytical']}
    (HERE / 'reverse_context_audit.json').write_text(json.dumps(audit, indent=2) + '\n')
    (HERE / 'similarity_summary.json').write_text(json.dumps(summary, indent=2) + '\n')
    fields = ['question_id', 'original_analytical_question', 'inferred_question',
              'cosine_similarity_analytical', 'cosine_similarity_full_input']
    with (HERE / 'question_comparison.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(scores)
    print(json.dumps(summary, indent=2))


if __name__ == '__main__':
    main()
