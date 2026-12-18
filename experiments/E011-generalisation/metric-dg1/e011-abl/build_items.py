"""DG-1 items for the E011 ablation arms (ABLATION.md), built the same way as metric-dg1/e011/items_blind.json.
One item per option: question, metric, denominator, grouping, answer, interpretation, values_<n>.csv (first 2,500 chars).
Shuffled with a fixed seed; arm, run and option are written only to unblind/key.json (labellers never open it).
usage: python3 experiments/E011-generalisation/metric-dg1/e011-abl/build_items.py"""
import json, random
from pathlib import Path

W = Path(__file__).parent
E = W.parents[1]
ARMS = {"v3": "D-v2-plan2", "v4": "D-v2-plan4-ACB", "v4-guard": "D-v2-plan4-CB",
        "v4-filtercheck": "D-v2-plan4-AB", "v4-denominator": "D-v2-plan4-AC"}
items = []
for arm, pre in ARMS.items():
    root = E / "results" / f"{pre}-kfree-openai-gpt-6-luna-1203abl"
    for run in sorted(p for p in root.iterdir() if p.is_dir()):
        m = json.load(open(run / "meta.json"))
        for o in m["options"]:
            vf = run / "out" / f"values_{o['id']}.csv"
            items.append(({"question_id": m["q"], "question_type": m["type"], "question": m["question"],
                           "metric": o.get("metric"), "denominator": o.get("denominator"), "grouping": o.get("grouping"),
                           "answer": o.get("answer"), "interpretation": o.get("interpretation"),
                           "values_csv": vf.read_text()[:2500] if vf.exists() else ""},
                          {"arm": arm, "run": run.name, "option": o["id"]}))
random.seed("e011-abl-dg1")
random.shuffle(items)
blind, key = [], []
for n, (it, k) in enumerate(items, 1):
    iid = f"Z{n:03d}"
    blind.append({"item_id": iid, **it}); key.append({"item_id": iid, **k})
(W / "unblind").mkdir(exist_ok=True)
json.dump(blind, open(W / "items_blind.json", "w"), indent=1, ensure_ascii=False)
json.dump(key, open(W / "unblind" / "key.json", "w"), indent=1)
from collections import Counter
print(len(blind), Counter(k["arm"] for k in key))
