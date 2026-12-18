"""Reproducible offline replay against the saved E012 final-harness runs (20 runs: 10 questions x 2 reps).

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
    experiment = REPO / 'experiments/E012-heldout'
    source = experiment / 'results/D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-e012'
    questions = json.loads((experiment / 'questions.json').read_text())['questions']
    report = []
    for question, rep in [(q, r) for q in questions for r in (1, 2)]:
        run = source / f"{question['id']}-r{rep}"
        options = json.loads((run / 'out/options.json').read_text()).get('options') or []
        if not options:   # E012 counts a run with no options as a result; nothing to export
            report.append({'question_id': question['id'], 'rep': rep, 'n_options': 0, 'skipped': 'no options'})
            continue
        assert render(question['text']) == (run / 'prompt.md').read_text()
        with tempfile.TemporaryDirectory() as tmp:
            destination = Path(tmp)
            export(run, destination)
            selection = select_best(destination)
            expected = max(o['probability'] for o in options)
            assert selection['maximum_probability'] == expected
            assert len(list((destination / 'all-options').glob('option_*.png'))) == len(options)
            for option in options:
                name = f'option_{option["id"]}.png'
                assert (destination / 'all-options' / name).read_bytes() == (run / 'out' / name).read_bytes()
            report.append({'question_id': question['id'], 'rep': rep, 'n_options': len(options),
                           'selected_option_ids': selection['selected_option_ids'],
                           'maximum_probability': expected, 'rendered_prompt_identical': True,
                           'all_backup_pngs_byte_identical': True})
    result = {'n_runs': len(report), 'n_backup_pngs': sum(r['n_options'] for r in report),
              'no_api_calls': True, 'runs': report}
    (HERE / 'replay_validation.json').write_text(json.dumps(result, indent=2) + '\n')
    print(f"PASS: {result['n_runs']} saved final-harness runs, {result['n_backup_pngs']} original PNGs; prompt/selection/export checks passed.")


if __name__ == '__main__':
    main()
