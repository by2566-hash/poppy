#!/usr/bin/env python3
"""Pair original stored prompts with verbatim restored chart-reader questions."""
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
SOURCE = REPO/'experiments/E009-enumerate/results/D-v2-kfree-openai-gpt-6-luna'
EXPORT = REPO.parent/'D_v2_Run1_Top_Probability'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    restored = json.loads((HERE/'restored_inferred_questions.json').read_text())
    with (EXPORT/'selection.csv').open(encoding='utf-8-sig', newline='') as f:
        selection = {(r['question_id'], int(r['option_id'])): r for r in csv.DictReader(f)}
    rows = []
    for item in restored['questions']:
        qid, option = item['question_id'], item['option_id']
        chosen = selection[(qid, option)]
        image = EXPORT/chosen['filename']
        if sha(image) != chosen['sha256']:
            raise ValueError(f'Selected chart changed: {image.name}')
        prompt = SOURCE/f'{qid}-r1'/'prompt.md'
        original = prompt.read_text().rsplit('\nQuestion: ', 1)[1].strip()
        core, mark, tail = original.partition('?')
        if not mark:
            raise ValueError(f'Original question has no question mark: {qid}')
        output_request = tail.strip()
        if output_request and not output_request.startswith('Make a chart'):
            raise ValueError(f'Unexpected instruction suffix: {qid}')
        rows.append({'pair_id': f'{qid}-option-{option}', 'question_id': qid,
                     'option_id': option, 'repeat': 1,
                     'original_question_full': original,
                     'original_analytical_question': core+'?',
                     'original_output_instruction': output_request,
                     'inferred_question': item['inferred_question'],
                     'chart_filename': image.name, 'chart_sha256': sha(image),
                     'original_prompt_source': str(prompt.relative_to(REPO)),
                     'original_prompt_sha256': sha(prompt),
                     'inference_provenance': restored['provenance']})
    (HERE/'question_pairs.json').write_text(json.dumps(rows, ensure_ascii=False, indent=2)+'\n')
    with (HERE/'question_pairs.csv').open('w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    lines = ['# Original and chart-inferred question pairs', '', restored['provenance'], '',
             '| Chart | Original question (complete input) | Question inferred from the image |', '|---|---|---|']
    for row in rows:
        lines.append(f"| {row['pair_id']} | {row['original_question_full']} | {row['inferred_question']} |")
    (HERE/'question_pairs.md').write_text('\n'.join(lines)+'\n')
    print(f'Paired {len(rows)} chart readings across {len({r["question_id"] for r in rows})} original questions.')


if __name__ == '__main__':
    main()
