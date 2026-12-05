"""Decide the E012 primary scorer mechanically from the M2 validation (PROTOCOL.md §3). Zero API calls.
Run only AFTER Bo's labels are in and validate.py has run with its output saved:
    python3 experiments/E011-generalisation/m2-human-check/validate.py | tee experiments/E011-generalisation/m2-human-check/validate_output.txt
Rules (fixed before E012; the first two copy validate.py exactly):
  1. If validate.py says any set must be extended to 20 (M2 rule) -> PENDING: extend, relabel, re-run validate.py, then this.
  2. Adopt g8.4 iff it has verdicts on the trap items, its FAIL-vs-not agreement with Bo >= g8.3's, and it gives no more PASS
     on Bo-FAIL items than g8.3 (no loosening). This must equal validate.py's printed verdict, else STOP.
  3. Re-judge revert (used only on the g8.3 branch): for TR01, and for TR04+TR06 together, on the M2 trap items of that
     family that carry a re-judge label: if Bo agrees with the re-judge label less often than with g8.3, that family's
     re-judge rule is rejected and the family keeps g8.3 on E012.
Writes experiments/E012-heldout/SCORER.json and prints the report.py command.
usage: python3 experiments/E012-heldout/pipeline/scorer_choice.py [--m2 DIR] [--out PATH]   (--m2/--out exist for the test)"""
import argparse, json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
ap = argparse.ArgumentParser()
ap.add_argument("--m2", default=str(ROOT / "experiments" / "E011-generalisation" / "m2-human-check"))
ap.add_argument("--out", default=str(HERE.parent / "SCORER.json"))
ap.add_argument("--no-extension", default="", help="record of the owner's decision not to extend (sets then reported UNVALIDATED)")
a = ap.parse_args()
M2 = Path(a.m2)
txt_p = M2 / "validate_output.txt"
if not txt_p.exists():
    sys.exit(f"STOP: {txt_p} missing; run validate.py | tee validate_output.txt first")
txt = txt_p.read_text()
if "EXTEND this set to 20" in txt and not a.no_extension:
    print("PENDING: validate.py asks to extend at least one M2 set to 20 items. Extend, label, re-run validate.py, then re-run this.")
    sys.exit(3)
m = re.search(r"-> (ADOPT g8\.4 for E012|KEEP g8\.3 \+ re-judge for E012)", txt)
if not m:
    sys.exit("STOP: no adoption line in validate_output.txt")
rows = json.load(open(M2 / "validation_rows.json"))
key = {k["item_id"]: k for k in json.load(open(M2 / "unblind" / "key.json"))}
b = lambda v: {"FAIL": "FAIL", "PASS": "notFAIL", "NA": "notFAIL"}.get(v, "")
have = [r for r in rows if r["g84"]]
acc83 = sum(b(r["g83"]) == b(r["h"]) for r in have); acc84 = sum(b(r["g84"]) == b(r["h"]) for r in have)
hf = [r for r in have if r["h"] == "FAIL"]
l83 = sum(r["g83"] == "PASS" for r in hf); l84 = sum(r["g84"] == "PASS" for r in hf)
adopt = bool(have) and acc84 >= acc83 and l84 <= l83
if adopt != m.group(1).startswith("ADOPT"):
    sys.exit(f"STOP: recomputed adoption ({adopt}) differs from validate.py ({m.group(1)})")
revert = []
for fam, traps in (("TR01", ("TR01",)), ("TR04+TR06", ("TR04", "TR06"))):
    rs = [r for r in rows if r.get("rj") and key.get(r["i"], {}).get("trap") in traps and r["h"]]
    arj, a83 = sum(b(r["rj"]) == b(r["h"]) for r in rs), sum(b(r["g83"]) == b(r["h"]) for r in rs)
    print(f"re-judge check {fam}: {len(rs)} items; Bo agrees with re-judge {arj}, with g8.3 {a83}")
    if rs and arj < a83:
        revert += list(traps)
unval = [s for s, blk in re.findall(r"^(S[1-6])[^\n]*\n((?:  .*\n)+)", txt, flags=re.M) if "EXTEND this set to 20" in blk]
out = {"scorer": "g84" if adopt else "g83rj", "revert": revert, "unvalidated_sets": unval, "no_extension": a.no_extension or None,
       "evidence": {"g83_agree": acc83, "g84_agree": acc84, "n": len(have), "g83_pass_on_bo_fail": l83, "g84_pass_on_bo_fail": l84}}
Path(a.out).write_text(json.dumps(out, indent=1))
print(json.dumps(out))
print(f"next: ~/.poppy/venv/bin/python experiments/E012-heldout/pipeline/report.py --scorer {out['scorer']}"
      + (f" --revert {' '.join(revert)}" if revert and out["scorer"] == "g83rj" else ""))
