"""E012 g8.3 scoring wrapper (PROTOCOL.md). scripts/score_runs.py (g8.3, 97503507…) is imported and unchanged.
What this adds, and why:
  1. Gold guard: refuses to score if any question in the arm has no entry in the canonical gold (gold not merged yet).
     Without the merge, g8.3 would grade with no trap items and report a falsely clean sheet.
  2. Resume: score_runs.py reuses only records of EARLIER grader versions. Re-running it after an interruption would call
     the grader again for every option and silently replace pass-1 verdicts. Here a call is answered from the option's own
     record for this pass when that record's prompt is byte-identical and its response parses (no model call).
  3. Pass 2: --pass 2 writes records to grader/g8.3-p2/ and the sheet to scores_p2.csv (pass 1: scores.csv).
  4. A cap on fresh grader calls (--max-calls), used by the dry run (<= 10 calls).
usage: set -a; source .env; set +a; POPPY_MODEL=openai/gpt-6-luna ~/.poppy/venv/bin/python \
       experiments/E012-heldout/pipeline/score.py [--pass 1|2] [--arms A B C] [--only TB01-r1 ...] [--max-calls N] [--workers 3]"""
import argparse, json, os, sys, threading
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import config as C
sys.path.insert(0, str(C.ROOT / "scripts")); sys.path.insert(0, str(C.ROOT / "experiments" / "E006-mimo-screen"))

ap = argparse.ArgumentParser()
ap.add_argument("--pass", dest="pas", default="1", choices=["1", "2"])
ap.add_argument("--arms", nargs="*", default=list(C.ARMS))
ap.add_argument("--only", nargs="*", default=[])
ap.add_argument("--max-calls", type=int, default=-1)
ap.add_argument("--workers", type=int, default=3)
a = ap.parse_args()
os.environ["GRADER_PASS"] = a.pas
import score_runs as s   # noqa: E402  (reads GRADER_PASS at call time)
import run_screen        # noqa: E402

missing = [q for q in C.QIDS if not s.GOLD.get(q, {}).get("traps")]
if missing:
    sys.exit(f"STOP: no gold traps for {missing} in the canonical gold. Run experiments/E012-heldout/merge_gold.py first (PROTOCOL.md F3).")

real = run_screen.call_model
lock, fresh = threading.Lock(), {"n": 0, "cached": 0}


def call_model(sb, prompt, **kw):
    """sb = <SANDBOX>/<label>/<q>-r<rep>-o<opt>: answer from this pass's own record when it matches, else call the grader."""
    label, unit = Path(sb).parent.name, Path(sb).name
    run, opt = unit.rsplit("-o", 1)
    keep = C.RES / label / run / "grader" / f"{s.GRADER_VERSION}-p{a.pas}" / f"o{opt}"
    if (keep / "prompt.md").exists() and (keep / "prompt.md").read_text() == prompt and s.parse_json((keep / "response.md").read_text()):
        m = json.loads((keep / "meta.json").read_text()) if (keep / "meta.json").exists() else {}
        with lock: fresh["cached"] += 1
        return {"text": (keep / "response.md").read_text(), "tool_calls": m.get("tool_calls"), "errors": m.get("errors")}
    with lock:
        if 0 <= a.max_calls <= fresh["n"]:
            raise SystemExit(f"STOP: fresh grader-call cap {a.max_calls} reached")
        fresh["n"] += 1
    return real(sb, prompt, **kw)


run_screen.call_model = call_model
if a.pas == "2":
    _write = s.write_sheet
    s.write_sheet = lambda p, rows: _write(p.with_name("scores_p2.csv"), rows)


def rebuild_p2(lab):
    """score_runs.score() reads its previous sheet from scores.csv (pass 1), so with --only the pass-2 sheet would carry
    pass-1 verdicts for every run not re-graded (dry-run bug 1). Keep only options with a pass-2 record, and take their
    grader columns from that record."""
    import csv
    p = C.RES / lab / "scores_p2.csv"
    rows, keep = list(csv.DictReader(open(p))), []
    for r in rows:
        rec = C.RES / lab / f"{r['q']}-r{r['rep']}" / "grader" / f"{s.GRADER_VERSION}-p2" / f"o{r['option']}" / "response.md"
        got = s.parse_json(rec.read_text()) if rec.exists() else None
        if not got: continue
        for k in s.grader_items(r["q"]):
            v = got.get(k)
            r[f"m_{k}"] = str(v.get("verdict", "unparsed")).upper()[:6] if isinstance(v, dict) else "unparsed"
            r[f"ev_{k}"] = str(v.get("evidence", ""))[:300] if isinstance(v, dict) else ""
        keep.append(r)
    _write(p, keep)
    print(f"pass-2 sheet rebuilt from pass-2 records: {len(keep)} of {len(rows)} rows kept")


for arm in a.arms:
    lab = C.ARMS[arm]
    print(f"== {C.EXP} arm {arm} ({C.NAMES[arm]}) {lab}: g8.3 pass {a.pas}", flush=True)
    s.score(C.EXP, lab, set(a.only), True, a.workers)
    if a.pas == "2":
        rebuild_p2(lab)
print(f"(the \"wrote .../scores.csv\" line above is score_runs.py's own print; pass 2 writes scores_p2.csv)" if a.pas == "2" else "", end="\n" if a.pas == "2" else "")
print(f"grader calls: fresh {fresh['n']}, answered from this pass's own records {fresh['cached']}")
