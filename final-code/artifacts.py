"""Validate generated options, preserve every chart, and export maximum-probability charts."""
import json
import math
from pathlib import Path
import shutil

from PIL import Image

TEXT_FIELDS = ('metric', 'denominator', 'grouping', 'chart_type', 'reason', 'answer', 'interpretation')


def contained_file(path, root):
    if path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root.resolve()):
        raise ValueError(f'Expected a regular file inside the run: {path.name}')
    return path


def validate_options(out):
    path = contained_file(out / 'options.json', out)
    data = json.loads(path.read_text())
    options = data.get('options') if isinstance(data, dict) else None
    if not isinstance(options, list) or not options:
        raise ValueError('options.json must contain a nonempty options list.')
    ids, framings = set(), set()
    for option in options:
        if not isinstance(option, dict):
            raise ValueError('An option must be a JSON object.')
        oid = option.get('id')
        if type(oid) is not int or oid < 1 or oid in ids:
            raise ValueError('Option IDs must be unique positive integers.')
        ids.add(oid)
        for field in TEXT_FIELDS:
            if not isinstance(option.get(field), str) or not option[field].strip():
                raise ValueError(f'Option {oid} is missing {field}.')
        probability = option.get('probability')
        if (type(probability) not in (int, float) or not math.isfinite(probability)
                or not 0 <= probability <= 1):
            raise ValueError(f'Option {oid} has an invalid probability.')
        framing = tuple(option[f].strip().lower() for f in TEXT_FIELDS[:4])
        if framing in framings:
            raise ValueError('Duplicate framings do not form a complete free-k run.')
        framings.add(framing)
        image = contained_file(out / f'option_{oid}.png', out)
        with Image.open(image) as png:
            if png.format != 'PNG':
                raise ValueError(f'Option {oid} is not a PNG.')
            png.verify()
        values = contained_file(out / f'values_{oid}.csv', out)
        if not values.read_text().strip():
            raise ValueError(f'Option {oid} has empty plotted values.')
    if not math.isclose(sum(o['probability'] for o in options), 1, abs_tol=0.05):
        raise ValueError('Option probabilities must sum to approximately 1 (tolerance 0.05).')
    return options


def copy_tree_safe(source, destination):
    """Keep ordinary generated files only; never follow model-created symlinks."""
    destination.mkdir(parents=True, exist_ok=True)
    for item in source.rglob('*'):
        if item.is_file() and not item.is_symlink() and item.resolve().is_relative_to(source.resolve()):
            target = destination / item.relative_to(source)
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(item, target)


def export(work, destination):
    """All outputs are kept, including partial ones; best.png exists only for a valid run."""
    out = work / 'out'
    if out.exists():
        copy_tree_safe(out, destination / 'all-options')
    for code in work.rglob('*.py'):
        relative = code.relative_to(work)
        if any(p.startswith('.') or p in ('data', 'out') for p in relative.parts):
            continue
        if code.is_symlink() or not code.resolve().is_relative_to(work.resolve()):
            continue
        target = destination / 'analysis-code' / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(code, target)
    for name in ('prompt.md', 'response.md', 'events.jsonl', 'stderr.log', 'opencode.json'):
        p = work / name
        if p.is_file() and not p.is_symlink():
            shutil.copy2(p, destination / name)


def select_best(destination):
    options = validate_options(destination / 'all-options')
    maximum = max(o['probability'] for o in options)
    best = sorted([o for o in options if o['probability'] == maximum], key=lambda o: o['id'])
    preferred = best[0]  # Stable display choice only; preserve every exact tie below.
    for option in best:
        folder = destination / 'best-options'
        folder.mkdir(exist_ok=True)
        for suffix, name in [('png', 'option'), ('csv', 'values')]:
            shutil.copy2(destination / 'all-options' / f'{name}_{option["id"]}.{suffix}',
                         folder / f'{name}_{option["id"]}.{suffix}')
    shutil.copy2(destination / 'all-options' / f'option_{preferred["id"]}.png', destination / 'best.png')
    shutil.copy2(destination / 'all-options' / f'values_{preferred["id"]}.csv', destination / 'best_values.csv')
    selection = {'maximum_probability': maximum, 'selected_option_ids': [o['id'] for o in best],
                 'best_png_option_id': preferred['id'], 'tie': len(best) > 1,
                 'tie_policy': 'Keep all exact maxima; best.png displays the lowest ID.',
                 'n_options': len(options), 'selected_options': best}
    (destination / 'selection.json').write_text(json.dumps(selection, indent=2) + '\n')
    (destination / 'best_answer.md').write_text(
        f'# Selected framing (option {preferred["id"]})\n\n'
        f'Probability weight: {maximum:g}. This is not a correctness probability.\n\n'
        f'**Answer:** {preferred["answer"]}\n\n**Reason:** {preferred["reason"]}\n\n'
        f'**Interpretation:** {preferred["interpretation"]}\n\n'
        f'All maximum-probability IDs: {selection["selected_option_ids"]}. All options are in `all-options/`.\n')
    return selection
