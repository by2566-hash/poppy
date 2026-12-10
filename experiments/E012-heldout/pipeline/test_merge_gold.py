"""Test merge_gold.py on copies, with dev gold only (PROTOCOL.md F3). Never reads E012 gold content (only hashes the
real canonical file, read-only). Writes only under a temporary folder.
Test 1 (positive): rebuild the 2026-12-03 E011 merge. Start from the 6 pilot entries of the current canonical file, merge
  E011-generalisation/gold-draft/gold_readings.json, and expect the result to be byte-identical to today's canonical file
  (sha256 10cc66ce…).
Test 2: merging again into the merged copy must stop (wrong canonical hash).
Test 3: a wrong --expect-new must stop. Test 4: overlapping ids must stop (hash checks passed on purpose).
Test 5: the real canonical file is unchanged by all of this. The real E012 file is not opened (run --check-only on E012 day).
usage: python3 experiments/E012-heldout/pipeline/test_merge_gold.py"""
import hashlib, json, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
CANON = ROOT / "experiments" / "E007-pilot-prompts" / "gold_readings.json"
E011 = ROOT / "experiments" / "E011-generalisation" / "gold-draft" / "gold_readings.json"
MERGE = HERE.parent / "merge_gold.py"
sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
real_before = sha(CANON)
ok = True


def run(*args):
    r = subprocess.run([sys.executable, str(MERGE), *args], capture_output=True, text=True)
    return r.returncode, (r.stdout + r.stderr).strip()


def check(name, cond, out=""):
    global ok
    ok &= bool(cond)
    print(f"{'PASS' if cond else 'FAIL'}  {name}" + (f"\n      {out.splitlines()[-1] if out else ''}" if out else ""))


with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    canon = json.loads(CANON.read_text())
    pilot = {k: v for k, v in canon.items() if k in ("K1", "K2", "K3", "A1", "A2", "I1")}
    E011_ERA = "10cc66cee46f918f0a950228d7e53b8c6a7be3b02334ae91c91ee78128ef7845"   # canonical after the E011 merge (12-03)
    (td / "canon.json").write_text(json.dumps(pilot, indent=1))
    rc, out = run("--canon", str(td / "canon.json"), "--new", str(E011), "--expect-canon", sha(td / "canon.json"), "--expect-new", sha(E011))
    check("1 rebuild of the E011 merge is byte-identical to the 12-03 canonical file (10cc66ce)", rc == 0 and sha(td / "canon.json") == E011_ERA, out)
    check("1b merge log written", (td / "merge_gold.log").exists() and "->" in (td / "merge_gold.log").read_text())
    rc, out = run("--canon", str(td / "canon.json"), "--new", str(E011), "--expect-canon", "0" * 64, "--expect-new", sha(E011))
    check("2 second merge stops on the canonical hash", rc != 0 and "STOP" in out, out)
    (td / "canon2.json").write_text(json.dumps(pilot, indent=1))
    rc, out = run("--canon", str(td / "canon2.json"), "--new", str(E011), "--expect-canon", sha(td / "canon2.json"), "--expect-new", "f" * 64)
    check("3 wrong new-gold hash stops", rc != 0 and "STOP" in out, out)
    (td / "canon3.json").write_text(json.dumps(canon, indent=1))
    rc, out = run("--canon", str(td / "canon3.json"), "--new", str(E011), "--expect-canon", sha(td / "canon3.json"), "--expect-new", sha(E011))
    check("4 overlapping ids stop", rc != 0 and "in both files" in out, out)
check("5 real canonical file unchanged by the test", sha(CANON) == real_before)
print("ALL PASS" if ok else "SOME TESTS FAILED")
sys.exit(0 if ok else 1)
