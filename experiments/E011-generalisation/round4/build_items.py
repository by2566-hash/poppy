"""Round 4 (ROUND4.md): blind items for the TR01 and TR04/TR06 re-judgements, DG-1 on the Time questions, and question fidelity.
Primary view: the written output includes `data_caveats` when the option has one; applicability from scores_dc.csv.
Arm, rep, option and g8.3 verdicts go only to unblind/key_*.json (fidelity: ../metric-fidelity/unblind/key_r4.json).
usage: ~/.poppy/venv/bin/python experiments/E011-generalisation/round4/build_items.py"""
import csv, json, random, sys
from collections import Counter
from pathlib import Path

W = Path(__file__).parent
E = W.parent
sys.path.insert(0, str(E.parents[1] / "scripts")); sys.path.insert(0, str(E)); sys.path.insert(0, str(W))
import score_runs as s
from headline import HEAD
from score_dc import field_text

ARMS = {"base": "D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r4", "field": "D-v2-plan6-CBTWdc-kfree-openai-gpt-6-luna-1204r4"}
TIME = ("TA03", "TA04", "TA14", "TA16")
tr01, tr0406, dg1, fid = [], [], [], []
for arm, lab in ARMS.items():
    for r in csv.DictReader(open(E / "results" / lab / "scores_dc.csv")):
        if r["q"] not in HEAD:
            continue
        run = f"{r['q']}-r{r['rep']}"
        m = json.load(open(E / "results" / lab / run / "meta.json"))
        o = next(o for o in m["options"] if str(o["id"]) == r["option"])
        k = {"arm": arm, "label": lab, "run": run, "option": int(r["option"])}
        base = {"question_id": r["q"], "question": m["question"], "metric": o.get("metric"), "denominator": o.get("denominator"),
                "grouping": o.get("grouping"), "answer": o.get("answer"), "interpretation": o.get("interpretation")}
        dc = field_text(E / "results" / lab / run, r["option"])
        if dc:
            base["data_caveats"] = dc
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
        fid.append(({"question_id": r["q"], "question": m["question"], "time_question": r["q"] in TIME, **base}, k))
(W / "unblind").mkdir(exist_ok=True)
for name, items, seed, pre in (("tr01", tr01, "r4-tr01", "P"), ("tr0406", tr0406, "r4-tr0406", "Q"), ("dg1", dg1, "r4-dg1", "Y")):
    random.seed(seed); random.shuffle(items)
    blind, key = [], []
    for n, (it, k) in enumerate(items, 1):
        iid = f"{pre}{n:03d}"; blind.append({"item_id": iid, **it}); key.append({"item_id": iid, **k})
    json.dump(blind, open(W / f"items_{name}.json", "w"), indent=1, ensure_ascii=False)
    json.dump(key, open(W / "unblind" / f"key_{name}.json", "w"), indent=1)
    print(name, len(blind), Counter((k["arm"], k.get("g83", "")) for k in key))
F = E / "metric-fidelity"
random.seed("qf-r4"); random.shuffle(fid)
json.dump([{"item_id": f"F{n:03d}", **it} for n, (it, k) in enumerate(fid, 1)], open(F / "items_r4.json", "w"), indent=1, ensure_ascii=False)
json.dump([{"item_id": f"F{n:03d}", **k} for n, (it, k) in enumerate(fid, 1)], open(F / "unblind" / "key_r4.json", "w"), indent=1)
print("fidelity", len(fid))
