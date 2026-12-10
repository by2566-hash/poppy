"""E012 blind judging items (PROTOCOL.md), built the same way as E011 round 4 (round4/build_items.py), for all three arms:
  items_tr01.json    every headline option where g8.3 pass 1 judged TR01 applicable (PASS/FAIL)  -> tr01-rejudge/RULE.md
  items_tr0406.json  same for TR04 and TR06                                                         -> tr0406-rejudge/RULE.md
  items_dg1.json     every headline option on a Time question (frozen truth table)                  -> metric-dg1/RULE.md
  items_fid.json     every headline option                                                          -> metric-fidelity/RULE.md
Items carry only the question and the written output; arm, run, option and g8.3 verdicts go to unblind/key_*.json.
usage: [E012_MODE=dryrun] ~/.poppy/venv/bin/python experiments/E012-heldout/pipeline/build_items.py"""
import csv, json, random, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import config as C
sys.path.insert(0, str(C.ROOT / "scripts"))
import score_runs as s

TIME = C.time_questions()
W = C.WORK
(W / "unblind").mkdir(parents=True, exist_ok=True)
tr01, tr0406, dg1, fid = [], [], [], []
for arm, lab in C.ARMS.items():
    sheet = C.RES / lab / "scores.csv"
    if not sheet.exists():
        sys.exit(f"STOP: {sheet} missing; run pipeline/score.py --pass 1 first")
    for r in csv.DictReader(open(sheet)):
        if r["q"] not in C.HEAD:
            continue
        run = f"{r['q']}-r{r['rep']}"
        m = json.load(open(C.RES / lab / run / "meta.json"))
        o = next(o for o in m["options"] if str(o["id"]) == r["option"])
        k = {"arm": arm, "label": lab, "run": run, "option": int(r["option"])}
        base = {"question_id": r["q"], "question": m["question"],
                **{f: o.get(f) for f in ("metric", "denominator", "grouping", "answer", "interpretation")}}
        v = s.verdict(r, "tr_TR01")
        if v in ("PASS", "FAIL"):
            tr01.append((base, {**k, "g83": v}))
        for t in ("TR04", "TR06"):
            v = s.verdict(r, f"tr_{t}")
            if v in ("PASS", "FAIL"):
                tr0406.append(({"trap": t, **base}, {**k, "trap": t, "g83": v}))
        if r["q"] in TIME:
            vf = C.RES / lab / run / "out" / f"values_{o['id']}.csv"
            dg1.append(({**base, "question_type": m["type"], "values_csv": vf.read_text()[:2500] if vf.exists() else ""}, k))
        fid.append(({"question_id": r["q"], "question": m["question"], "time_question": r["q"] in TIME, **base}, k))
for name, items, pre in (("tr01", tr01, "P"), ("tr0406", tr0406, "Q"), ("dg1", dg1, "Y"), ("fid", fid, "F")):
    random.seed(f"{C.EXP}-{name}"); random.shuffle(items)
    blind = [{"item_id": f"{pre}{n:03d}", **it} for n, (it, k) in enumerate(items, 1)]
    key = [{"item_id": f"{pre}{n:03d}", **k} for n, (it, k) in enumerate(items, 1)]
    json.dump(blind, open(W / f"items_{name}.json", "w"), indent=1, ensure_ascii=False)
    json.dump(key, open(W / "unblind" / f"key_{name}.json", "w"), indent=1)
    print(f"{name}: {len(blind)} items; per arm {dict(Counter(k['arm'] for k in key))}")
print(f"Time questions (truth table): {sorted(TIME)}; items in {W}")
