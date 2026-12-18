"""Blind items for metric-fidelity/RULE.md on given run labels (default: the two round-2 arms). One item per headline option;
arm/run/option only in unblind/key_<tag>.json. usage: build_items.py <tag> <label> [<label> ...]"""
import csv, json, random, sys
from pathlib import Path
W = Path(__file__).parent; E = W.parent
sys.path.insert(0, str(E)); from headline import HEAD
tag, labels = sys.argv[1], sys.argv[2:]
TIME = {"TA03", "TA04", "TA14", "TA16", "TA01", "TA02", "TA06", "TA07", "TA09", "TA10", "TA12"}
items = []
for lab in labels:
    for r in csv.DictReader(open(E / "results" / lab / "scores.csv")):
        if r["q"] not in HEAD: continue
        run = f"{r['q']}-r{r['rep']}"
        m = json.load(open(E / "results" / lab / run / "meta.json"))
        o = next(o for o in m["options"] if str(o["id"]) == r["option"])
        items.append(({"question_id": r["q"], "question": m["question"], "time_question": r["q"] in TIME,
                       **{k: o.get(k) for k in ("metric", "denominator", "grouping", "answer", "interpretation")}},
                      {"label": lab, "run": run, "option": int(r["option"])}))
random.seed(f"qf-{tag}"); random.shuffle(items)
(W / "unblind").mkdir(exist_ok=True)
json.dump([{"item_id": f"F{n:03d}", **it} for n, (it, k) in enumerate(items, 1)], open(W / f"items_{tag}.json", "w"), indent=1, ensure_ascii=False)
json.dump([{"item_id": f"F{n:03d}", **k} for n, (it, k) in enumerate(items, 1)], open(W / "unblind" / f"key_{tag}.json", "w"), indent=1)
print(tag, len(items))
