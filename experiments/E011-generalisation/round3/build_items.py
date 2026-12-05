"""Round 3 (ROUND3.md, pre-registered 2026-12-04): blind items for the TR01 re-judgement (../tr01-rejudge/RULE.md), the TR04/TR06
re-judgement (../tr0406-rejudge/RULE.md) and DG-1 on the Time questions (../metric-dg1/RULE.md). Arm, rep, option and the
g8.3 verdict go only to unblind/key_*.json. Each file shuffled with its own fixed seed.
usage: ~/.poppy/venv/bin/python experiments/E011-generalisation/round3/build_items.py"""
import csv, json, random, sys
from collections import Counter
from pathlib import Path

W = Path(__file__).parent
E = W.parent
sys.path.insert(0, str(E.parents[1] / "scripts")); sys.path.insert(0, str(E))
import score_runs as s
from headline import HEAD

ARMS = {"base": "D-v2-plan4-CB-kfree-openai-gpt-6-luna-1204r3", "rule": "D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r3"}
TIME = ("TA03", "TA04", "TA14", "TA16")
tr01, tr0406, dg1 = [], [], []
for arm, lab in ARMS.items():
    for r in csv.DictReader(open(E / "results" / lab / "scores.csv")):
        if r["q"] not in HEAD:
            continue
        run = f"{r['q']}-r{r['rep']}"
        m = json.load(open(E / "results" / lab / run / "meta.json"))
        o = next(o for o in m["options"] if str(o["id"]) == r["option"])
        k = {"arm": arm, "label": lab, "run": run, "option": int(r["option"])}
        base = {"question_id": r["q"], "question": m["question"], "metric": o.get("metric"), "denominator": o.get("denominator"),
                "grouping": o.get("grouping"), "answer": o.get("answer"), "interpretation": o.get("interpretation")}
        v = s.verdict(r, "tr_TR01")
        if v in ("PASS", "FAIL"):
            tr01.append((base, {**k, "g83": v}))
        for t in ("TR04", "TR06"):
            v = s.verdict(r, f"tr_{t}")
            if v in ("PASS", "FAIL"):
                tr0406.append(({"trap": t, **base}, {**k, "trap": t, "g83": v}))
        if r["q"] in TIME:
            vf = E / "results" / lab / run / "out" / f"values_{o['id']}.csv"
            dg1.append(({**base, "question_type": m["type"], "values_csv": vf.read_text()[:2500] if vf.exists() else ""}, k))
(W / "unblind").mkdir(exist_ok=True)
for name, items, seed, pre in (("tr01", tr01, "r3-tr01", "P"), ("tr0406", tr0406, "r3-tr0406", "Q"), ("dg1", dg1, "r3-dg1", "Y")):
    random.seed(seed); random.shuffle(items)
    blind, key = [], []
    for n, (it, k) in enumerate(items, 1):
        iid = f"{pre}{n:03d}"; blind.append({"item_id": iid, **it}); key.append({"item_id": iid, **k})
    json.dump(blind, open(W / f"items_{name}.json", "w"), indent=1, ensure_ascii=False)
    json.dump(key, open(W / "unblind" / f"key_{name}.json", "w"), indent=1)
    print(name, len(blind), Counter((k["arm"], k.get("g83", "")) for k in key))
