"""Pre-freeze: question-cluster bootstrap CIs for the ablation-day arms (12-03) with TR01 re-judged (tr01-rejudge).
usage: ~/.poppy/venv/bin/python experiments/E011-generalisation/analysis/prefreeze_ablation_ci.py"""
import csv, json, random, sys
from collections import defaultdict
from pathlib import Path
E = Path(__file__).parents[1]
sys.path.insert(0, str(E.parents[1] / "scripts")); sys.path.insert(0, str(E))
import score_runs as s, headline
from headline import HEAD
L = "-kfree-openai-gpt-6-luna-"
ARMS = {"Dv2-1203": f"D-v2{L}1203", "v4-1203": f"D-v2-plan4-ACB{L}1203", "v3": f"D-v2-plan2{L}1203abl", "v4": f"D-v2-plan4-ACB{L}1203abl",
        "v4-guard": f"D-v2-plan4-CB{L}1203abl", "v4-filtercheck": f"D-v2-plan4-AB{L}1203abl", "v4-denominator": f"D-v2-plan4-AC{L}1203abl"}
key = {(k["label"], k["run"], k["option"]): k["item_id"] for k in json.load(open(E / "tr01-rejudge/unblind/key.json"))}
fin = json.load(open(E / "tr01-rejudge/final_labels.json"))
d = {}
for a, lab in ARMS.items():
    d[a] = defaultdict(list)
    for r in csv.DictReader(open(E / "results" / lab / "scores.csv")):
        if r["q"] not in HEAD: continue
        k = (lab, f"{r['q']}-r{r['rep']}", int(r["option"]))
        if k in key: r["h_tr_TR01"] = fin[key[k]]
        d[a][r["q"]].append(headline.se(r, "all"))
def cmp(a, b, B=4000):
    q = sorted(set(d[a]) & set(d[b])); rate = lambda x, qq: sum(sum(d[x][k]) for k in qq) / sum(len(d[x][k]) for k in qq)
    random.seed(1); ds = sorted(rate(b, sm) - rate(a, sm) for sm in (random.choices(q, k=len(q)) for _ in range(B)))
    return f"{a} {rate(a, q):.0%} -> {b} {rate(b, q):.0%}: {rate(b, q) - rate(a, q):+.0%} [95% CI {ds[int(.025*B)]:+.0%}, {ds[int(.975*B)-1]:+.0%}] ({len(q)} q)"
print("## Silent-error, TR01 re-judged, question-cluster bootstrap")
for a, b in [("Dv2-1203", "v4-1203"), ("v4-1203", "v4"), ("Dv2-1203", "v3"), ("v3", "v4"), ("v4", "v4-guard"), ("v4", "v4-filtercheck"), ("v4", "v4-denominator")]:
    print(" ", cmp(a, b))
