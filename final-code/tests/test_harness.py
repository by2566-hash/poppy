"""Offline regression tests: ranking/export integrity and final-agent completion."""
import json
from pathlib import Path
import sys
import tempfile
import unittest

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from artifacts import export, select_best, validate_options
from engine import completion_signal
from run import render, credentials


def make_option(root, oid, probability, grouping=None):
    out = root / 'out'
    out.mkdir(exist_ok=True)
    Image.new('RGB', (20, 20), (oid * 50, 0, 0)).save(out / f'option_{oid}.png')
    (out / f'values_{oid}.csv').write_text('year,count\n2025,1\n')
    return dict(id=oid, probability=probability, metric='crash count', denominator='none',
                grouping=grouping or f'group {oid}', chart_type='bar', reason='Comparison',
                answer='One recorded crash.', interpretation='Records, not exposure-adjusted risk.')


class HarnessTests(unittest.TestCase):
    def test_best_and_backup_are_exact_copies(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); work = root / 'work'; work.mkdir()
            opts = [make_option(work, 1, .3), make_option(work, 2, .7)]
            (work / 'out/options.json').write_text(json.dumps({'options': opts}))
            (work / 'analysis.py').write_text('# retained code\n')
            dest = root / 'result'; dest.mkdir()
            export(work, dest)
            chosen = select_best(dest)
            self.assertEqual(chosen['selected_option_ids'], [2])
            self.assertEqual((dest / 'best.png').read_bytes(), (work / 'out/option_2.png').read_bytes())
            for oid in (1, 2):
                self.assertEqual((dest / f'all-options/option_{oid}.png').read_bytes(),
                                 (work / f'out/option_{oid}.png').read_bytes())
            self.assertTrue((dest / 'analysis-code/analysis.py').is_file())

    def test_ties_are_preserved_and_display_choice_is_stable(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            opts = [make_option(root, 2, .5), make_option(root, 1, .5)]
            (root / 'out/options.json').write_text(json.dumps({'options': opts}))
            dest = root / 'result'; dest.mkdir()
            export(root, dest)
            chosen = select_best(dest)
            self.assertTrue(chosen['tie'])
            self.assertEqual(chosen['selected_option_ids'], [1, 2])
            self.assertEqual(chosen['best_png_option_id'], 1)
            self.assertEqual(len(list((dest / 'best-options').glob('*.png'))), 2)

    def test_invalid_probability_and_missing_plot_do_not_export_best(self):
        for failure in ('nan', 'missing_png', 'duplicate_id', 'bad_sum'):
            with self.subTest(failure=failure), tempfile.TemporaryDirectory() as tmp:
                root = Path(tmp)
                opts = [make_option(root, 1, .5), make_option(root, 2, .5)]
                if failure == 'nan': opts[0]['probability'] = float('nan')
                if failure == 'missing_png': (root / 'out/option_2.png').unlink()
                if failure == 'duplicate_id': opts[1]['id'] = 1
                if failure == 'bad_sum': opts[1]['probability'] = .1
                (root / 'out/options.json').write_text(json.dumps({'options': opts}))
                dest = root / 'result'; dest.mkdir()
                export(root, dest)
                with self.assertRaises((ValueError, OSError)):
                    select_best(dest)
                self.assertFalse((dest / 'best.png').exists())

    def test_symlink_cannot_be_exported_as_a_chart(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            opt = make_option(root, 1, 1)
            (root / 'out/option_1.png').unlink()
            Image.new('RGB', (20, 20)).save(root / 'elsewhere.png')
            (root / 'out/option_1.png').symlink_to(root / 'elsewhere.png')
            (root / 'out/options.json').write_text(json.dumps({'options': [opt]}))
            with self.assertRaises(ValueError): validate_options(root / 'out')

    def test_done_signal_requires_final_answer_step_without_tools(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp); (root / 'out').mkdir()
            (root / 'out/options.json').write_text('{"options":[{"id":1}]}')
            events = [{'type': 'step_start'}, {'type': 'text', 'part': {'text': 'ANSWER: one.'}},
                      {'type': 'step_finish', 'part': {'reason': 'stop'}}]
            self.assertEqual(completion_signal(root, events), 'stop')
            events.insert(1, {'type': 'tool_use'})
            self.assertIsNone(completion_signal(root, events))

    def test_question_is_not_treated_as_a_format_template(self):
        question = 'What does {my_group} mean in 2025?'
        prompt = render(question)
        self.assertTrue(prompt.endswith('Question: ' + question + '\n'))
        self.assertNotIn('{dictionary}', prompt)

    def test_external_credential_loading_does_not_export_into_environment(self):
        import os
        before = dict(os.environ)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / 'credential'
            path.write_text('OPENAI_API_KEY=local-test-placeholder\n')
            self.assertEqual(credentials(path), 'local-test-placeholder')
        self.assertEqual(dict(os.environ), before)


if __name__ == '__main__':
    unittest.main()
