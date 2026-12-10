"""Round 4: merge the two blind readers/labellers per set into final_*.json; print every disagreement for the manager to
settle against the rule (settled labels go in round4/settled.json as {"<set>:<item_id>": <label or fidelity dict>}).
usage: python3 experiments/E011-generalisation/round4/finalize.py"""
import csv, json
from pathlib import Path
W = Path(__file__).parent; E = W.parent; F = E / "metric-fidelity"
settled = json.load(open(W / "settled.json")) if (W / "settled.json").exists() else {}
rd = lambda p: {r["item_id"]: r for r in csv.DictReader(open(p))}
for name, col, out in (("tr01", "label", W / "final_tr01.json"), ("tr0406", "label", W / "final_tr0406.json"), ("dg1", "label_answer", W / "final_dg1.json")):
    a, b = rd(W / f"{name}_reader1.csv" if name != "dg1" else W / "dg1_labeller1.csv"), rd(W / f"{name}_reader2.csv" if name != "dg1" else W / "dg1_labeller2.csv")
    items = [x["item_id"] for x in json.load(open(W / f"items_{name}.json"))]
    fin, dis = {}, []
    for i in items:
        x, y = a.get(i, {}).get(col, "").strip().upper(), b.get(i, {}).get(col, "").strip().upper()
        if x and x == y: fin[i] = x
        elif f"{name}:{i}" in settled: fin[i] = settled[f"{name}:{i}"]
        else: dis.append((i, x, y))
    json.dump(fin, open(out, "w"), indent=1)
    print(f"{name}: {len(items)} items, agree {sum(1 for i in items if a.get(i, {}).get(col, '').upper() == b.get(i, {}).get(col, '').upper())}, open {len(dis)} {dis}")
a, b = rd(F / "r4_labeller1.csv"), rd(F / "r4_labeller2.csv")
fin, dis = {}, []
for i in [x["item_id"] for x in json.load(open(F / "items_r4.json"))]:
    x, y = a.get(i, {}), b.get(i, {})
    same = all(x.get(k, "").strip() == y.get(k, "").strip() for k in ("qf", "direction_full_span"))
    if same and x: fin[i] = {k: x.get(k, "").strip() for k in ("window_used", "qf", "answer_flags_window", "direction_full_span")}
    elif f"fid:{i}" in settled: fin[i] = settled[f"fid:{i}"]
    else: dis.append((i, x.get("qf"), y.get("qf"), x.get("direction_full_span"), y.get("direction_full_span")))
json.dump(fin, open(F / "final_r4.json", "w"), indent=1)
print(f"fidelity r4: open {len(dis)} {dis}")
