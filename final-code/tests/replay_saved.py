"""Reproducible offline replay against the existing E011 generation artifacts.

This optional check uses saved experiments for validation only. run.py does not
import or depend on them. No model calls or modifications to old runs are made.
"""
import json
from pathlib import Path
import sys
import tempfile

HERE = Path(__file__).resolve().parents[1]
REPO = HERE.parent
sys.path.insert(0, str(HERE))
from run import render
from artifacts import export, select_best


def main():
    experiment = REPO / 'experiments/E011-generalisation'
    source = experiment / 'results/D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1120-clear'
    questions = json.loads((experiment / 'questions.clear.json').read_text())['questions']
    report = []
    for question in questions:
        run = source / (question['id'] + '-r1')
        assert render(question['text']) == (run / 'prompt.md').read_text()
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp)
            export(run, destination)
            selection = select_best(destination)
            options = json.loads((run / 'out/options.json').read_text())['options']
            expected = max(o['probability'] for o in options)
            assert selection['maximum_probability'] == expected
            assert len(list((destination / 'all-options').glob('option_*.png'))) == len(options)
            for option in options:
                name = f'option_{option["id"]}.png'
                assert (destination / 'all-options' / name).read_bytes() == (run / 'out' / name).read_bytes()
            report.append({'question_id': question['id'], 'n_options': len(options),
                           'selected_option_ids': selection['selected_option_ids'],
                           'maximum_probability': expected, 'rendered_prompt_identical': True,
                           'all_backup_pngs_byte_identical': True})
    result = {'n_runs': len(report), 'n_backup_pngs': sum(r['n_options'] for r in report),
              'no_api_calls': True, 'runs': report}
    (HERE / 'replay_validation.json').write_text(json.dumps(result, indent=2) + '\n')
    print(f"PASS: {result['n_runs']} existing runs, {result['n_backup_pngs']} original PNGs; prompt/selection/export checks passed.")


if __name__ == '__main__':
    main()
