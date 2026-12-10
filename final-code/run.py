#!/usr/bin/env python3
"""One question -> final-harness agent -> all options + highest-probability chart."""
import argparse
from datetime import datetime
import hashlib
from importlib import metadata
import json
import os
from pathlib import Path
import platform
import shutil
import subprocess
import sys
from uuid import uuid4
from zoneinfo import ZoneInfo

from artifacts import export, select_best
from engine import call_agent, sandbox_shims

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
SETTINGS = json.loads((HERE / 'settings.json').read_text())
WORK_ROOT = REPO.parent / 'poppy-sandbox' / 'final-code'
FREE_K = 'as many as a careful analyst would consider defensible, and no more (usually two to five)'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def save(path, value):
    path.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n')


def credentials(path):
    """Read Poppy's external credential; never export it into the calling shell."""
    path = path.expanduser().resolve()
    if path.is_relative_to(REPO.resolve()):
        raise ValueError('Keep credentials outside the repository.')
    if not path.is_file():
        raise ValueError(f'Poppy credential file missing: {path}. Do not put the key in the repo.')
    for line in path.read_text().splitlines():
        line = line.strip()
        if line and not line.startswith('#') and '=' in line:
            k, v = line.split('=', 1)
            if k.strip() == 'OPENAI_API_KEY':
                value = v.strip().strip('"').strip("'")
                if value:
                    return value
    raise ValueError('External credential file has no OPENAI_API_KEY value.')


def render(question):
    prompt = HERE / SETTINGS['prompt']
    dictionary = HERE / SETTINGS['dictionary']
    for path, key in [(prompt, 'prompt_sha256'), (dictionary, 'dictionary_sha256')]:
        if sha(path) != SETTINGS[key]:
            raise ValueError(f'Frozen source changed: {path.name}. Create a new version before using it.')
    return prompt.read_text().format(dictionary=dictionary.read_text(), question=question, k=FREE_K)


def check_data(path):
    import duckdb
    if not path.is_file():
        raise ValueError(f'Team data missing: {path}')
    sql = '''SELECT count(*) AS rows, sum(collision_id) AS sum_collision_id,
        min(crash_date) AS min_date, max(crash_date) AS max_date,
        sum(number_of_persons_killed) AS sum_killed,
        sum(number_of_persons_injured) AS sum_injured FROM read_parquet(?)'''
    with duckdb.connect() as con:
        result = con.execute(sql, [str(path)])
        found = dict(zip([c[0] for c in result.description], result.fetchone()))
    found = {k: str(v) if k in ('min_date', 'max_date') else int(v) for k, v in found.items()}
    if found != SETTINGS['data_fingerprint']:
        raise ValueError('Data does not match the pinned team snapshot. The harness will not download or replace it.')
    return {'path': str(path), 'fingerprint': found, 'verified': True, 'verification_query': sql}


def executable():
    path = Path.home() / '.opencode/bin/opencode'
    if not path.is_file():
        found = shutil.which('opencode')
        if not found:
            raise ValueError('OpenCode is missing. Use the existing team installation instructions.')
        path = Path(found)
    version = subprocess.run([str(path), '--version'], capture_output=True, text=True,
                             timeout=30, check=True).stdout.strip()
    if version != SETTINGS['expected_opencode_version']:
        raise ValueError(f'OpenCode {version}: expected {SETTINGS["expected_opencode_version"]}.')
    return path


def preflight(data, credential_path, work):
    if sys.platform != 'darwin' or not Path('/usr/bin/sandbox-exec').exists():
        raise ValueError('This frozen harness uses the team macOS sandbox.')
    minor = '.'.join(map(str, sys.version_info[:2]))
    if minor != SETTINGS['expected_python_minor'] or Path(sys.prefix).resolve().is_relative_to(REPO.resolve()):
        raise ValueError('Use the external team interpreter: ~/.poppy/venv/bin/python')
    for package, wanted in SETTINGS['packages'].items():
        actual = metadata.version(package)
        if actual != wanted:
            raise ValueError(f'{package} {actual}: expected {wanted}; use the existing team venv.')
    render('Preflight only')
    binary = executable()
    key = credentials(credential_path)
    for name in ('opencode.json', 'opencode.jsonc'):
        global_file = Path.home() / '.config/opencode' / name
        if global_file.exists():
            text = '\n'.join(line for line in global_file.read_text().splitlines()
                             if not line.strip().startswith('//'))
            if any(f'"{k}"' in text for k in ('permission', 'agent', 'tools', 'model', 'provider', 'mcp', 'plugin')):
                raise ValueError('Global OpenCode run settings would affect the frozen setup: ' + str(global_file))
    receipt = check_data(data)
    bindir = sandbox_shims(work, REPO)
    probe = r'''import os, socket
from pathlib import Path
import duckdb, pandas, pyarrow, matplotlib
assert 'OPENAI_API_KEY' not in os.environ
for target in [Path(os.environ['POPPY_PROBE_REPO']) / 'AGENTS.md',
               Path(os.environ['POPPY_PROBE_CREDENTIAL'])]:
    try:
        target.read_bytes()
    except PermissionError:
        pass
    else:
        raise RuntimeError('sandbox allowed protected-file access')
try:
    socket.create_connection(('1.1.1.1',53),1)
except PermissionError:
    pass
else:
    raise RuntimeError('sandbox did not deny the network')
print('sandbox PASS')'''
    env = dict(os.environ, OPENAI_API_KEY=key, POPPY_PROBE_REPO=str(REPO),
               POPPY_PROBE_CREDENTIAL=str(credential_path.expanduser().resolve()))
    r = subprocess.run([str(bindir / 'python3'), '-c', probe], cwd=work, env=env,
                       capture_output=True, text=True, timeout=60)
    if r.returncode or 'sandbox PASS' not in r.stdout:
        raise ValueError('Sandbox probe failed: ' + r.stderr[-1000:].replace(key, '[REDACTED]'))
    print('Checks passed: pinned environment, original data, external key, sandbox.', flush=True)
    return binary, key, receipt


def copy_data(data, work):
    target = work / 'data/crashes.parquet'
    target.parent.mkdir()
    # APFS clone, with ordinary-copy fallback. Never symlink into the denied repository.
    r = subprocess.run(['/bin/cp', '-c', str(data), str(target)], capture_output=True)
    if r.returncode:
        shutil.copy2(data, target)
    target.chmod(0o444)


def scrub(folder, key):
    """Defense in depth for generated text; the key is never included in prompts."""
    for path in folder.rglob('*'):
        if path.is_file() and not path.is_symlink() and path.suffix in ('.json', '.jsonl', '.md', '.log', '.py', '.csv', '.txt'):
            data = path.read_bytes()
            if key.encode() in data:
                path.write_bytes(data.replace(key.encode(), b'[REDACTED]'))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('question', nargs='?', help='An analytical question about the NYC crash data.')
    parser.add_argument('--question-file', type=Path, help='Read a question from a UTF-8 text file.')
    parser.add_argument('--data', type=Path, default=REPO / 'data/processed/nyc_crashes.parquet')
    parser.add_argument('--credentials', type=Path, default=Path(SETTINGS['credentials_file']))
    parser.add_argument('--output-dir', type=Path, default=HERE / 'outputs')
    parser.add_argument('--check', action='store_true', help='Local checks only; no model API calls.')
    parser.add_argument('--dry-run', action='store_true', help='Save the rendered prompt; no model API calls.')
    args = parser.parse_args()
    if args.question is not None and args.question_file is not None:
        parser.error('Use a question OR --question-file, not both.')
    question = args.question_file.read_text().strip() if args.question_file else (args.question or '').strip()
    if not args.check and not question:
        question = input('Your question: ').strip()
    if not args.check and not question:
        parser.error('A nonempty question is required.')
    data = args.data.expanduser().resolve()
    run_id = datetime.now(ZoneInfo('America/New_York')).strftime('%Y%m%d-%H%M%S') + '-' + uuid4().hex[:8]
    work = WORK_ROOT / run_id
    work.mkdir(parents=True, exist_ok=False)
    binary, key, receipt = preflight(data, args.credentials, work)
    if args.check:
        print('READY. No API call made.')
        return 0
    destination = args.output_dir.expanduser().resolve() / run_id
    destination.mkdir(parents=True, exist_ok=False)
    prompt = render(question)
    (work / 'out').mkdir()
    (work / 'prompt.md').write_text(prompt)
    config = json.loads((HERE / 'config/opencode.json').read_text())
    if config['agent']['build']['steps'] != SETTINGS['steps']:
        raise ValueError('Configuration and settings disagree about the step cap.')
    save(work / 'opencode.json', config)
    (destination / 'question.txt').write_text(question + '\n')
    save(destination / 'data_receipt.json', receipt)
    meta = {'status': 'dry_run' if args.dry_run else 'running', 'run_id': run_id,
            'question': question, 'model': SETTINGS['model'], 'prompt_version': SETTINGS['prompt_version'],
            'step_cap': SETTINGS['steps'], 'timeout_seconds': SETTINGS['timeout_seconds'],
            'k': 'free', 'workspace': str(work), 'output_folder': str(destination),
            'python': platform.python_version(), 'opencode': SETTINGS['expected_opencode_version'],
            'source_sha256': {str(p.relative_to(HERE)): sha(p) for p in [
                HERE / 'run.py', HERE / 'engine.py', HERE / 'artifacts.py', HERE / 'settings.json',
                HERE / SETTINGS['prompt'], HERE / SETTINGS['dictionary'], HERE / 'config/opencode.json']},
            'rendered_prompt_sha256': hashlib.sha256(prompt.encode()).hexdigest(),
            'credentials_inside_repo': False, 'api_key_recorded': False}
    save(destination / 'run.json', meta)
    print('Output folder:', destination, flush=True)
    if args.dry_run:
        export(work, destination)
        print('Dry run saved. No API call made.')
        return 0
    copy_data(data, work)
    print(f'Calling {SETTINGS["model"]}; up to {SETTINGS["steps"]} steps / {SETTINGS["timeout_seconds"]}s.', flush=True)
    try:
        text, result = call_agent(work, REPO, binary, SETTINGS['model'], prompt, key, SETTINGS['timeout_seconds'])
        meta.update(result)
        meta['hit_step_limit'] = result['steps'] >= SETTINGS['steps']
        scrub(work / 'out', key)
        export(work, destination)
        if ((result['exit_code'] != 0 and not result['answered_no_exit'])
                or result['timed_out'] or result['errors']):
            raise ValueError('Agent did not complete normally. All partial files are retained; no best.png exported.')
        answer = text.rsplit('ANSWER:', 1)[-1].strip() if 'ANSWER:' in text else ''
        if len(answer) < 15 or 'maximum steps' in text.lower():
            raise ValueError('Missing final ANSWER. Partial outputs are retained.')
        selection = select_best(destination)
        meta.update(status='complete', selection=selection)
        save(destination / 'run.json', meta)
        scrub(destination, key)
        save(args.output_dir.expanduser().resolve() / 'latest.json',
             {'run_id': run_id, 'folder': str(destination), 'best_chart': str(destination / 'best.png')})
        print(f'COMPLETE: {selection["n_options"]} option(s); highest probability {selection["maximum_probability"]:g}.')
        print('Selected chart:', destination / 'best.png')
        print('All backup charts:', destination / 'all-options')
        if selection['tie']:
            print('Exact tie: all maximum-probability charts retained in best-options/.')
        return 0
    except BaseException as error:
        export(work, destination)
        scrub(destination, key)
        meta.update(status='interrupted' if isinstance(error, KeyboardInterrupt) else 'failed',
                    failure=str(error).replace(key, '[REDACTED]'))
        save(destination / 'run.json', meta)
        print('Run incomplete; inspect retained files:', destination, file=sys.stderr)
        raise


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print('Stopped. Partial files were retained.', file=sys.stderr)
        sys.exit(130)
    except Exception as error:
        # Never dump the credential file or an environment dictionary.
        print(f'ERROR: {error}', file=sys.stderr)
        sys.exit(1)
