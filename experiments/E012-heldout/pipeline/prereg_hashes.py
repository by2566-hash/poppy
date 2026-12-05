"""Print the sha256 table for E012-heldout/PREREG.md (PROTOCOL.md step F5). Zero API calls; reads file bytes only.
Stops if a frozen prompt or scorer differs from its recorded hash, or if a freeze input is missing.
usage: python3 experiments/E012-heldout/pipeline/prereg_hashes.py"""
import hashlib, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
X = ROOT / "experiments"
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
FIXED = {X / "E007-pilot-prompts/prompts/D_enumerate.v2.md": "bde1fd02f5b3e576618cf5f2429d6e9d31904328a8c3dfce675a3c753b598d0a",
         X / "E007-pilot-prompts/prompts/D_enumerate.v2-plan4-CB.md": "4c132fd1967018afb7b83d1a16ad6bd68833c7112e318b87bdf0f346a8dca65c",
         X / "E007-pilot-prompts/prompts/D_enumerate.v2-plan5-CBTW.md": "7ff11fa93d102232757a59112e83a2158ab5bcf632c97170e20943c33b39be92",
         ROOT / "scripts/score_runs.py": "97503507e415ece4456a21ce4a8a332ceacd6fc95475f113779e82e7dda8a016",
         ROOT / "scripts/score_runs_g84.py": "edaf0d56b4040c02b3e7cb2349b515c380b2753e7471adee8db060711320c73b",
         X / "E012-heldout/questions.json": "998ace89b8dce99003a036872032c2b004f64dfb7f13a9ce682387f24b3b0aac"}
OTHER = [X / "E007-pilot-prompts/gold_readings.json", X / "E007-pilot-prompts/run_pilot.py",
         X / "E011-generalisation/tr01-rejudge/RULE.md", X / "E011-generalisation/tr0406-rejudge/RULE.md",
         X / "E011-generalisation/metric-dg1/RULE.md", X / "E012-heldout/metric-dg1/TRUTH_TABLE.md",
         X / "E011-generalisation/metric-fidelity/RULE.md", X / "E011-generalisation/metric-fidelity/ADJUDICATION.md",
         X / "E012-heldout/PROTOCOL.md", X / "E012-heldout/SCORER.json", X / "E012-heldout/run_e012.sh"] + \
        sorted((X / "E012-heldout/pipeline").glob("*.py")) + [X / "E012-heldout/pipeline/READERS.md"]
bad = []
print("| File | SHA-256 |\n|---|---|")
for p, want in FIXED.items():
    h = sha(p); print(f"| `{p.relative_to(ROOT)}` | `{h}` |")
    if h != want: bad.append(f"{p.relative_to(ROOT)} changed (expected {want[:8]}…)")
for p in OTHER:
    if not p.exists(): bad.append(f"missing {p.relative_to(ROOT)}"); continue
    print(f"| `{p.relative_to(ROOT)}` | `{sha(p)}` |")
if sha(X / "E007-pilot-prompts/gold_readings.json") == "10cc66cee46f918f0a950228d7e53b8c6a7be3b02334ae91c91ee78128ef7845":
    bad.append("canonical gold is still 10cc66ce… (E012 gold not merged)")
print("\n" + ("READY" if not bad else "NOT READY:\n- " + "\n- ".join(bad)))
sys.exit(1 if bad else 0)
