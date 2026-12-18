"""Test scorer_choice.py on SYNTHETIC M2 data in a temporary folder (no real label, key or g8.4 verdict is read).
Cases: adopt g8.4; mismatch with validate.py's printed verdict stops; keep g8.3 with the TR01 re-judge reverted; the
M2 extension rule returns PENDING. usage: python3 experiments/E012-heldout/pipeline/test_scorer_choice.py"""
import json, subprocess, sys, tempfile
from pathlib import Path
S = Path(__file__).resolve().parent / "scorer_choice.py"
R = lambda i, h, g83, rj, g84: {"i": f"I{i}", "set": "S1", "h": h, "g83": g83, "rj": rj, "g84": g84, "v": [g84] * 3}
ok = True
with tempfile.TemporaryDirectory() as td:
    td = Path(td); (td / "unblind").mkdir()
    json.dump([{"item_id": f"I{i}", "trap": t} for i, t in enumerate(["TR01", "TR01", "TR04", "TR06", "FACTOR", "TR11"])], open(td / "unblind" / "key.json", "w"))

    def case(name, rows, txt, expect):
        global ok
        json.dump(rows, open(td / "validation_rows.json", "w")); (td / "validate_output.txt").write_text(txt)
        r = subprocess.run([sys.executable, str(S), "--m2", str(td), "--out", str(td / "SCORER.json")], capture_output=True, text=True)
        out = (r.stdout + r.stderr).strip().splitlines()
        got = json.load(open(td / "SCORER.json")) if r.returncode == 0 else None
        good = expect(r.returncode, got, out); ok &= good
        print("PASS" if good else "FAIL", name, "|", out[-1] if out else "")

    adopt = [R(0, "PASS", "FAIL", "PASS", "PASS"), R(1, "FAIL", "FAIL", "FAIL", "FAIL"), R(2, "PASS", "FAIL", "PASS", "PASS"),
             R(3, "FAIL", "FAIL", "FAIL", "FAIL"), R(4, "PASS", "FAIL", "", "PASS"), R(5, "FAIL", "PASS", "", "FAIL")]
    case("adopt g8.4", adopt, "... -> ADOPT g8.4 for E012\n", lambda rc, g, o: rc == 0 and g["scorer"] == "g84" and g["revert"] == [])
    case("mismatch with validate.py stops", adopt, "... -> KEEP g8.3 + re-judge for E012\n", lambda rc, g, o: rc != 0 and "differs" in o[-1])
    keep = [R(0, "FAIL", "FAIL", "PASS", "PASS"), R(1, "FAIL", "FAIL", "FAIL", "PASS"), R(2, "PASS", "FAIL", "PASS", "FAIL"), R(3, "FAIL", "FAIL", "FAIL", "FAIL")]
    case("keep g8.3, revert TR01", keep, "... -> KEEP g8.3 + re-judge for E012\n", lambda rc, g, o: rc == 0 and g["scorer"] == "g83rj" and g["revert"] == ["TR01"])
    case("M2 extension -> PENDING", keep, "  -> EXTEND this set to 20 (M2 rule)\n... -> KEEP g8.3 + re-judge for E012\n", lambda rc, g, o: rc == 3)
print("ALL PASS" if ok else "SOME TESTS FAILED"); sys.exit(0 if ok else 1)
