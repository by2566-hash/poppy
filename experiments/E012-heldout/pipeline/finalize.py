"""E012: merge the two blind readers per set into final_*.json (as E011 round4/finalize.py). Items where the two agree are
final; every disagreement is printed for a third reader / the manager to settle against the rule, and settled labels go in
judging/settled.json as {"<set>:<item_id>": <label, or the fidelity dict>}. Re-run until "open 0" for every set.
Reader files: judging/{tr01,tr0406}_reader{1,2}.csv, dg1_labeller{1,2}.csv, fid_labeller{1,2}.csv.
usage: [E012_MODE=dryrun] python3 experiments/E012-heldout/pipeline/finalize.py"""
import csv, json, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import config as C

W = C.WORK
settled = json.load(open(W / "settled.json")) if (W / "settled.json").exists() else {}
rd = lambda p: {r["item_id"]: r for r in csv.DictReader(open(p))} if p.exists() else {}
n_open = 0
for name, col, files in (("tr01", "label", "tr01_reader"), ("tr0406", "label", "tr0406_reader"), ("dg1", "label_answer", "dg1_labeller")):
    a, b = rd(W / f"{files}1.csv"), rd(W / f"{files}2.csv")
    items = [x["item_id"] for x in json.load(open(W / f"items_{name}.json"))]
    fin, dis = {}, []
    for i in items:
        x, y = a.get(i, {}).get(col, "").strip().upper(), b.get(i, {}).get(col, "").strip().upper()
        if x and x == y: fin[i] = x
        elif f"{name}:{i}" in settled: fin[i] = settled[f"{name}:{i}"]
        else: dis.append((i, x, y))
    json.dump(fin, open(W / f"final_{name}.json", "w"), indent=1)
    agree = sum(1 for i in items if a.get(i, {}).get(col, "").strip().upper() == b.get(i, {}).get(col, "").strip().upper() != "")
    print(f"{name}: {len(items)} items, readers agree {agree}, open {len(dis)} {dis}")
    n_open += len(dis)
FK = ("window_used", "qf", "answer_flags_window", "direction_full_span")
a, b = rd(W / "fid_labeller1.csv"), rd(W / "fid_labeller2.csv")
fin, dis = {}, []
for i in [x["item_id"] for x in json.load(open(W / "items_fid.json"))]:
    x, y = a.get(i, {}), b.get(i, {})
    if x and all(x.get(k, "").strip() == y.get(k, "").strip() for k in ("qf", "direction_full_span")):
        fin[i] = {k: x.get(k, "").strip() for k in FK}
    elif f"fid:{i}" in settled: fin[i] = settled[f"fid:{i}"]
    else: dis.append((i, x.get("qf"), y.get("qf"), x.get("direction_full_span"), y.get("direction_full_span")))
json.dump(fin, open(W / "final_fid.json", "w"), indent=1)
print(f"fid: open {len(dis)} {dis}")
n_open += len(dis)
print("ALL SETTLED" if n_open == 0 else f"OPEN ITEMS: {n_open} (settle them, then re-run)")
