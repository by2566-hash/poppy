"""Phase 2b: TR04/TR06 re-judgement (tr0406-rejudge/RULE.md, frozen 2026-12-04) extended to the 8 earlier arms, so that their
judged TR04/TR06 FAILs can be localised. Same item format and blinding as round2/build_items.py."""
import csv, json, random, sys
from collections import Counter
from pathlib import Path
W = Path(__file__).parent; E = W.parents[1]
sys.path.insert(0, str(E.parents[1] / "scripts")); sys.path.insert(0, str(E))
import score_runs as s
from headline import HEAD
L = "-kfree-openai-gpt-6-luna-"
ARMS = {"Dv2-1203": f"D-v2{L}1203", "v4-1203": f"D-v2-plan4-ACB{L}1203", "v4-1119": f"D-v2-plan4-ACB{L}1119",
        "abl-v3": f"D-v2-plan2{L}1203abl", "abl-v4": f"D-v2-plan4-ACB{L}1203abl", "abl-guard": f"D-v2-plan4-CB{L}1203abl",
        "abl-filter": f"D-v2-plan4-AB{L}1203abl", "abl-denom": f"D-v2-plan4-AC{L}1203abl"}
items = []
for arm, lab in ARMS.items():
    for r in csv.DictReader(open(E / "results" / lab / "scores.csv")):
        if r["q"] not in HEAD: continue
        run = f"{r['q']}-r{r['rep']}"
        m = json.load(open(E / "results" / lab / run / "meta.json")); o = next(o for o in m["options"] if str(o["id"]) == r["option"])
        base = {"question_id": r["q"], "question": m["question"], **{k: o.get(k) for k in ("metric", "denominator", "grouping", "answer", "interpretation")}}
        for t in ("TR04", "TR06"):
            v = s.verdict(r, f"tr_{t}")
            if v in ("PASS", "FAIL"): items.append(({"trap": t, **base}, {"arm": arm, "label": lab, "run": run, "option": int(r["option"]), "trap": t, "g83": v}))
random.seed("e-tr0406"); random.shuffle(items)
(W / "unblind").mkdir(exist_ok=True)
json.dump([{"item_id": f"E{n:03d}", **it} for n, (it, k) in enumerate(items, 1)], open(W / "items.json", "w"), indent=1, ensure_ascii=False)
json.dump([{"item_id": f"E{n:03d}", **k} for n, (it, k) in enumerate(items, 1)], open(W / "unblind" / "key.json", "w"), indent=1)
print(len(items), Counter((k["trap"], k["g83"]) for it, k in items))
