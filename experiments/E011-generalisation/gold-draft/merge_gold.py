#!/usr/bin/env python3
"""Append the 25 E011 entries to the canonical gold file (Bo 2026-12-03: scorer stays g8.3, only the gold file grows).
The 6 pilot entries are copied from the frozen JSON as they are. gold_readings.py is NOT re-run: its STANDARD text predates
the decision-8/11 wording that is in the frozen JSON, so regenerating would change A1/I1."""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent
CANON = HERE.parents[1] / "E007-pilot-prompts" / "gold_readings.json"
canon = json.loads(CANON.read_text())
pilot = {k: v for k, v in canon.items() if k in ("K1", "K2", "K3", "A1", "A2", "I1")}
assert len(pilot) == 6
e011 = json.loads((HERE / "gold_readings.json").read_text())
assert not set(e011) & set(pilot)
out = dict(pilot); out.update(e011)
CANON.write_text(json.dumps(out, indent=1))
back = json.loads(CANON.read_text())
assert all(back[k] == pilot[k] for k in pilot) and len(back) == 31
print("merged:", len(back), "entries; 6 pilot entries unchanged")
