# E012 deviations after the freeze (PREREG c18a2646…)

Frozen files are not edited; deviations are logged here.

- **D1 (2026-12-05 02:15, infrastructure, before any score existed).** g8.3 pass 1 crashed: `ValueError: embedded null byte`. Two D v2 runs (TB01-r1, TB03-r1) wrote the escape `\u0000` in their own tool-call code; the captured code is placed in the grader prompt and a NUL cannot be a command-line argument. `pipeline/nullsafe.py` replaces NUL in subprocess arguments with the six characters `\u0000` (as `events.jsonl` stores it) and runs the frozen script unchanged. Same treatment for every arm. PREREG hashes re-checked after the fix: 29/29 unchanged. Pass 1, pass 2 and g8.4 run through it.
