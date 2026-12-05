"""Local OpenCode execution, adapted from Poppy's frozen arm-D runner.

Keep the model's Python offline, isolate each session, and retain the arm-D
ANSWER/options.json completion signal. No experiment modules are imported.
"""
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time


def sandbox_shims(work, repo):
    """Wrap allowed shell commands; deny home/repo reads except this run and Python."""
    work, repo = work.resolve(), repo.resolve()
    quote = lambda p: '"' + str(p).replace('\\', '\\\\').replace('"', '\\"') + '"'
    python_roots = {Path(sys.prefix).resolve(), Path(sys.base_prefix).resolve(),
                    Path(sys.executable).resolve().parent.parent}
    ancestors = {p for base in python_roots for p in base.parents}
    profile = (
        '(version 1)(allow default)(deny network-outbound (remote ip))'
        f'(deny file-read* (subpath {quote(Path.home())}) (subpath {quote(repo)})'
        f' (subpath {quote(repo.parent / "poppy-sandbox")}))'
        f'(allow file-read-metadata {" ".join(f"(literal {quote(p)})" for p in ancestors)})'
        f'(allow file-read* (subpath {quote(work)}) '
        f'{" ".join(f"(subpath {quote(p)})" for p in python_roots)})'
        f'(deny file-write* (subpath {quote(Path.home())}) (subpath "/private/tmp")'
        ' (subpath "/private/var/folders"))'
        f'(allow file-write* (subpath {quote(work)}))'
    )
    profile_path = work / 'sandbox.sb'
    profile_path.write_text(profile)
    commands = {'python': sys.executable, 'python3': sys.executable,
                'ls': '/bin/ls', 'cat': '/bin/cat', 'head': '/usr/bin/head', 'mkdir': '/bin/mkdir'}
    bindir = work / '.bin'
    bindir.mkdir(exist_ok=True)
    import shlex
    for name, executable in commands.items():
        script = bindir / name
        script.write_text(
            '#!/bin/sh\nunset OPENAI_API_KEY\n'
            f'export MPLCONFIGDIR={shlex.quote(str(work / ".mpl"))}\n'
            f'exec /usr/bin/sandbox-exec -f {shlex.quote(str(profile_path))} '
            f'{shlex.quote(str(executable))} "$@"\n')
        script.chmod(0o755)
    return bindir


def events_at(path):
    events = []
    if path.exists():
        for line in path.read_text(errors='replace').splitlines():
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                pass  # The last streaming line may still be incomplete.
    return events


def completion_signal(work, events):
    """Same final ANSWER/no-tools signal used by the existing arm-D harness."""
    try:
        if not json.loads((work / 'out/options.json').read_text())['options']:
            return None
    except (OSError, ValueError, KeyError, TypeError):
        return None
    last = max((i for i, e in enumerate(events) if e.get('type') == 'step_start'), default=-1)
    tail = events[last + 1:]
    if not tail or any(e.get('type') == 'tool_use' for e in tail):
        return None
    if not any(e.get('type') == 'text' and 'ANSWER:' in e.get('part', {}).get('text', '') for e in tail):
        return None
    if tail[-1].get('type') == 'step_finish' and tail[-1].get('part', {}).get('reason') == 'stop':
        return 'stop'
    return 'text' if tail[-1].get('type') == 'text' else None


def terminate(proc):
    if proc.poll() is None:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
    proc.wait()


def call_agent(work, repo, executable, model, prompt, key, timeout):
    """One fresh session. Preserve partial files on failure; never silently rerun a question."""
    bindir = sandbox_shims(work, repo)
    env = dict(os.environ, OPENAI_API_KEY=key, XDG_DATA_HOME=str(work / '.ocdata'),
               OPENCODE_DISABLE_EXTERNAL_SKILLS='1', OPENCODE_DISABLE_CLAUDE_CODE='1',
               PATH=str(bindir) + os.pathsep + os.environ.get('PATH', ''))
    # The frozen generator has no profile or just-in-time hook.
    env.pop('PYTHONPATH', None)
    command = [str(executable), 'run', '--pure', '--print-logs', '--log-level', 'ERROR',
               '--format', 'json', '-m', model, '--dir', str(work), '--', prompt]
    t0 = time.monotonic()
    timed_out, answered_no_exit = False, False
    path = work / 'events.jsonl'
    with path.open('w') as out, (work / 'stderr.log').open('w') as err:
        proc = subprocess.Popen(command, stdout=out, stderr=err, cwd=work, env=env,
                                stdin=subprocess.DEVNULL, start_new_session=True)
        size, changed, shown = 0, t0, 0
        try:
            while proc.poll() is None:
                now = time.monotonic()
                if now - t0 > timeout:
                    timed_out = True
                    terminate(proc)
                    break
                length = path.stat().st_size
                if length != size:
                    size, changed = length, now
                events = events_at(path)
                steps = sum(e.get('type') == 'step_start' for e in events)
                if steps > shown:
                    print(f'  Agent step {steps} ({now - t0:.0f}s)', flush=True)
                    shown = steps
                done = completion_signal(work, events)
                if done and now - changed > (10 if done == 'stop' else 120):
                    answered_no_exit = True
                    terminate(proc)
                    break
                time.sleep(1)
        except BaseException:
            terminate(proc)
            raise
        finally:
            if proc.poll() is None:
                terminate(proc)
    events = events_at(path)
    text = '\n'.join(e.get('part', {}).get('text', '') for e in events if e.get('type') == 'text')
    tokens = dict(input=0, output=0, reasoning=0, cache_read=0, cache_write=0, total=0)
    for event in events:
        if event.get('type') == 'step_finish':
            token = event.get('part', {}).get('tokens') or {}
            for k in ('input', 'output', 'reasoning', 'total'):
                tokens[k] += token.get(k, 0) or 0
            tokens['cache_read'] += (token.get('cache') or {}).get('read', 0) or 0
            tokens['cache_write'] += (token.get('cache') or {}).get('write', 0) or 0
    result = {'exit_code': proc.returncode, 'timed_out': timed_out, 'answered_no_exit': answered_no_exit,
              'seconds': round(time.monotonic() - t0, 1),
              'steps': sum(e.get('type') == 'step_start' for e in events),
              'tool_calls': sum(e.get('type') == 'tool_use' for e in events), 'tokens': tokens,
              'errors': [e for e in events if e.get('type') == 'error'],
              'session_ids': sorted({e['sessionID'] for e in events if e.get('sessionID')})}
    (work / 'response.md').write_text(text.replace(key, '[REDACTED]'))
    for filename in ('events.jsonl', 'stderr.log'):
        p = work / filename
        p.write_text(p.read_text(errors='replace').replace(key, '[REDACTED]'))
    result = json.loads(json.dumps(result).replace(key, '[REDACTED]'))
    return text.replace(key, '[REDACTED]'), result
