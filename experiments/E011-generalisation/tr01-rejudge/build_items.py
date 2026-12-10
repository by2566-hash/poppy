"""TR01 re-judgement items (RULE.md, frozen 2026-12-03). One item per option whose g8.3 TR01 verdict is PASS or FAIL,
headline questions only, in all 8 arms. Each item holds the question and the option's metric, denominator, answer and
interpretation; arm and g8.3 verdict go only to unblind/key.json. Shuffled with a fixed seed.
usage: ~/.poppy/venv/bin/python experiments/E011-generalisation/tr01-rejudge/build_items.py"""
import csv, json, random, sys
from collections import Counter
from pathlib import Path

W = Path(__file__).parent
E = W.parent
sys.path.insert(0, str(E.parents[1] / "scripts")); sys.path.insert(0, str(E))
import score_runs as s  # g8.3 (verdict = human override if any, else grader)
from headline import HEAD

L = "-kfree-openai-gpt-6-luna-"
ARMS = {"Dv2-1203": f"D-v2{L}1203", "v4-1203": f"D-v2-plan4-ACB{L}1203", "v4-1119": f"D-v2-plan4-ACB{L}1119",
        "abl-v3": f"D-v2-plan2{L}1203abl", "abl-v4": f"D-v2-plan4-ACB{L}1203abl", "abl-v4-guard": f"D-v2-plan4-CB{L}1203abl",
        "abl-v4-filtercheck": f"D-v2-plan4-AB{L}1203abl", "abl-v4-denominator": f"D-v2-plan4-AC{L}1203abl"}
items = []
for arm, lab in ARMS.items():
    for r in csv.DictReader(open(E / "results" / lab / "scores.csv")):
        v = s.verdict(r, "tr_TR01")
        if r["q"] not in HEAD or v not in ("PASS", "FAIL"):
            continue
        run = f"{r['q']}-r{r['rep']}"
        m = json.load(open(E / "results" / lab / run / "meta.json"))
        o = next(o for o in m["options"] if str(o["id"]) == r["option"])
        items.append(({"question_id": r["q"], "question": m["question"], "metric": o.get("metric"),
                       "denominator": o.get("denominator"), "answer": o.get("answer"), "interpretation": o.get("interpretation")},
                      {"arm": arm, "label": lab, "run": run, "option": int(r["option"]), "g83": v}))
random.seed("e011-tr01-rejudge")
random.shuffle(items)
blind, key = [], []
for n, (it, k) in enumerate(items, 1):
    iid = f"R{n:03d}"
    blind.append({"item_id": iid, **it}); key.append({"item_id": iid, **k})
(W / "unblind").mkdir(exist_ok=True)
json.dump(blind, open(W / "items_blind.json", "w"), indent=1, ensure_ascii=False)
json.dump(key, open(W / "unblind" / "key.json", "w"), indent=1)
print(len(blind), Counter((k["arm"], k["g83"]) for k in key))
