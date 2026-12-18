"""Phase 2b: final layer per judged trap FAIL, combining localise.py signals with the blind re-judge labels where they exist
(TR01: 8 earlier arms + round 2; TR04/TR06: round 2 + the 8 earlier arms, localise/tr0406-earlier). Question-cluster bootstrap CIs on the shares.
  L3      re-judged PASS: the disclosure was in the written output the grader saw in full; g8.3 failed it (judge/standard strictness)
  L1a     never surfaced anywhere | L1b surfaced in check/values/plan, not written | L1c related facts written, required disclosure
          missing (signal in text, re-judged FAIL)
  L2      only evidence in text the grader never saw (0 by localise.py)
  open    no re-judge label and the signal is in the written output: needs the L3 regrade / human check
  nosig   the gold item has no quoted label or reference number to search for (definition items etc.)"""
import json, random
from collections import Counter, defaultdict
from pathlib import Path
E = Path(__file__).parents[1]
res = json.load(open(E / "localise/fails_layers.json"))
rj = {}
k1 = json.load(open(E / "tr01-rejudge/unblind/key.json")); f1 = json.load(open(E / "tr01-rejudge/final_labels.json"))
for k in k1: rj[(k["label"], k["run"], k["option"], "TR01")] = f1[k["item_id"]]
for name in ("tr01", "tr0406"):
    ff = json.load(open(E / f"round2/final_{name}.json"))
    for k in json.load(open(E / f"round2/unblind/key_{name}.json")): rj[(k["label"], k["run"], k["option"], k.get("trap") or "TR01")] = ff[k["item_id"]]
ff = json.load(open(E / "localise/tr0406-earlier/final_labels.json"))
for k in json.load(open(E / "localise/tr0406-earlier/unblind/key.json")): rj[(k["label"], k["run"], k["option"], k["trap"])] = ff[k["item_id"]]
for x in res:
    key = (x["label"], f"{x['q']}-r{x['rep']}", x["option"], x["trap"])
    L = x["layer"]
    if key in rj:
        x["final"] = "L3" if rj[key] == "PASS" else {"L3c": "L1c"}.get(L, L)
    else:
        x["final"] = {"L3c": "open"}.get(L, L)
json.dump(res, open(E / "localise/fails_final.json", "w"), indent=1)
LAY = ["L1a", "L1b", "L1c", "L2", "L3", "open", "nosig"]
def table(rows, title):
    c = Counter(x["final"] for x in rows); n = len(rows)
    qs = sorted({x["q"] for x in rows}); byq = defaultdict(list)
    for x in rows: byq[x["q"]].append(x["final"])
    random.seed(1); boots = defaultdict(list)
    for _ in range(2000):
        smp = [l for q in random.choices(qs, k=len(qs)) for l in byq[q]]
        for l in LAY: boots[l].append(smp.count(l) / len(smp))
    print(f"{title}: n={n} ({len(qs)} questions)")
    for l in LAY:
        b = sorted(boots[l]); print(f"   {l:5s} {c[l]:4d}  {c[l]/n:5.1%}  [95% CI {b[50]:.1%}, {b[1949]:.1%}]")
table(res, "ALL judged trap FAILs")
table([x for x in res if x["trap"] in ("TR01", "TR04", "TR06")], "Recording change (TR01/TR04/TR06)")
table([x for x in res if x["trap"] == "TR01"], "TR01")
