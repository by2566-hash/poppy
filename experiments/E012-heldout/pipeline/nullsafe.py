"""Infrastructure shim (deviation D1, 2026-12-05, logged in PROTOCOL.md / ITERATIONS.md). Zero grading change.
Two arm-A E012 runs (TB01-r1, TB03-r1) wrote the escape \\u0000 inside their own tool-call code; the captured code is put
into the grader prompt, and a NUL byte cannot be passed as a command-line argument (ValueError: embedded null byte).
This launcher replaces NUL in subprocess arguments with the six characters \\u0000 (exactly how the raw run record
events.jsonl stores it), then runs the frozen script unchanged. Frozen files (score.py, score_runs.py, score_runs_g84.py)
are not edited, so their PREREG hashes still hold. Applies identically to all arms.
usage: python nullsafe.py <frozen_script.py> [args...]"""
import runpy, subprocess, sys
_Popen = subprocess.Popen


def _clean(x):
    return x.replace("\x00", "\\u0000") if isinstance(x, str) else x


class Popen(_Popen):
    def __init__(self, args, *a, **kw):
        if isinstance(args, (list, tuple)):
            args = [_clean(x) for x in args]
        else:
            args = _clean(args)
        super().__init__(args, *a, **kw)


subprocess.Popen = Popen
script = sys.argv[1]
sys.argv = sys.argv[1:]
runpy.run_path(script, run_name="__main__")
