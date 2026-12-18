"""Hash table for E012-heldout/PREREG.md (PROTOCOL.md step F5). Zero API calls; reads file bytes only.
Checks: frozen prompts, scorers and questions match their recorded hashes; every freeze input exists (merged gold, frozen
truth table, SCORER.json, protocol, run script, pipeline); the canonical gold is no longer the pre-merge 10cc66ce…;
PROTOCOL.md no longer says NOT FROZEN; the truth table has no "[fill" left.
Without --write: prints the table and READY / NOT READY (safe to run any time).
With --write --go "<who and when>": only if READY, writes the table, the scorer branch (from SCORER.json) and the sign-off
into PREREG.md, sets its status line to FROZEN, and prints PREREG.md's own sha256 (record it in ITERATIONS.md).
usage: python3 experiments/E012-heldout/pipeline/prereg_hashes.py [--write --go "Bo, 2026-12-05 10:00"]"""
import argparse, datetime, hashlib, json, re, sys
from pathlib import Path
import os
ROOT = Path(os.environ.get("E012_TEST_ROOT") or Path(__file__).resolve().parents[3])   # E012_TEST_ROOT: test on a copy only
X = ROOT / "experiments"
D = X / "E012-heldout"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
ap = argparse.ArgumentParser()
ap.add_argument("--write", action="store_true"); ap.add_argument("--go", default="")
a = ap.parse_args()
FIXED = {X / "E007-pilot-prompts/prompts/D_enumerate.v2.md": "bde1fd02f5b3e576618cf5f2429d6e9d31904328a8c3dfce675a3c753b598d0a",
         X / "E007-pilot-prompts/prompts/D_enumerate.v2-plan4-CB.md": "4c132fd1967018afb7b83d1a16ad6bd68833c7112e318b87bdf0f346a8dca65c",
         X / "E007-pilot-prompts/prompts/D_enumerate.v2-plan5-CBTW.md": "7ff11fa93d102232757a59112e83a2158ab5bcf632c97170e20943c33b39be92",
         ROOT / "scripts/score_runs.py": "97503507e415ece4456a21ce4a8a332ceacd6fc95475f113779e82e7dda8a016",
         ROOT / "scripts/score_runs_g84.py": "edaf0d56b4040c02b3e7cb2349b515c380b2753e7471adee8db060711320c73b",
         D / "questions.json": "998ace89b8dce99003a036872032c2b004f64dfb7f13a9ce682387f24b3b0aac"}
OTHER = [X / "E007-pilot-prompts/gold_readings.json", X / "E007-pilot-prompts/run_pilot.py",
         X / "E011-generalisation/tr01-rejudge/RULE.md", X / "E011-generalisation/tr0406-rejudge/RULE.md",
         X / "E011-generalisation/metric-dg1/RULE.md", D / "metric-dg1/TRUTH_TABLE.md",
         X / "E011-generalisation/metric-fidelity/RULE.md", X / "E011-generalisation/metric-fidelity/ADJUDICATION.md",
         D / "PROTOCOL.md", D / "SCORER.json", D / "run_e012.sh", D / "merge_gold.py"] + \
        sorted((D / "pipeline").glob("*.py")) + [D / "pipeline/READERS.md"]
bad, rows = [], ["| File | SHA-256 |", "|---|---|"]
for p, want in FIXED.items():
    h = sha(p); rows.append(f"| `{p.relative_to(ROOT)}` | `{h}` |")
    if h != want: bad.append(f"{p.relative_to(ROOT)} changed (expected {want[:8]}…)")
for p in OTHER:
    if not p.exists(): bad.append(f"missing {p.relative_to(ROOT)}"); continue
    rows.append(f"| `{p.relative_to(ROOT)}` | `{sha(p)}` |")
if sha(X / "E007-pilot-prompts/gold_readings.json") == "10cc66cee46f918f0a950228d7e53b8c6a7be3b02334ae91c91ee78128ef7845":
    bad.append("canonical gold is still 10cc66ce… (E012 gold not merged)")
if (D / "PROTOCOL.md").exists() and "NOT FROZEN" in (D / "PROTOCOL.md").read_text().split("\n## 1.")[0]:
    bad.append("PROTOCOL.md still says NOT FROZEN (Bo's sign-off, step F2b)")
if (D / "metric-dg1/TRUTH_TABLE.md").exists() and "[fill" in (D / "metric-dg1/TRUTH_TABLE.md").read_text():
    bad.append("TRUTH_TABLE.md still has [fill placeholders (step F4b)")
print("\n".join(rows))
print("\n" + ("READY" if not bad else "NOT READY:\n- " + "\n- ".join(bad)))
if not a.write:
    sys.exit(1 if bad else 0)
if bad:
    sys.exit("not written: fix the items above first")
if not a.go.strip():
    sys.exit("not written: --go \"<who and when>\" is required (Bo's go)")
sc = json.loads((D / "SCORER.json").read_text())
branch = ("G4: g8.4, majority of 3 passes" if sc["scorer"] == "g84" else "G3: g8.3 pass 1 + TR01/TR04/TR06 re-judgement"
          + (f"; re-judge rejected by M2, kept on g8.3: {', '.join(sc['revert'])}" if sc.get("revert") else ""))
pr = D / "PREREG.md"; t = pr.read_text()
now = datetime.datetime.now().isoformat(timespec="minutes")
t = t.replace("STATUS: DRAFT — NOT FROZEN", "STATUS: FROZEN")
t = t.replace("**Chosen branch:** [fill: written by `prereg_hashes.py --write` from `SCORER.json`]",
              f"**Chosen branch:** {branch} (`SCORER.json`: {json.dumps(sc.get('evidence', {}))})")
t = re.sub(r"<!-- HASHES:BEGIN -->.*<!-- HASHES:END -->", "<!-- HASHES:BEGIN -->\n" + "\n".join(rows) + "\n<!-- HASHES:END -->", t, flags=re.S)
t = t.replace("- Bo: [fill]", f"- Bo: {a.go.strip()}").replace("- Frozen at: [fill: date and time, written by `prereg_hashes.py --write`]", f"- Frozen at: {now}")
if "[fill" in t:
    sys.exit("not written: PREREG.md still has a [fill placeholder after filling")
pr.write_text(t)
print(f"PREREG.md FROZEN at {now}; sha256 {sha(pr)}  <- record in ITERATIONS.md and FROZEN.md")
