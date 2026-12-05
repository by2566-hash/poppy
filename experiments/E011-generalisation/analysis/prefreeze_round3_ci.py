"""Round 3 (ROUND3.md): question-cluster bootstrap CIs, same method as prefreeze_stats.py. usage: ~/.poppy/venv/bin/python .../prefreeze_round3_ci.py"""
import csv, json, random, sys
from collections import defaultdict
from pathlib import Path
E = Path(__file__).parents[1]
sys.path.insert(0, str(E.parents[1] / "scripts")); sys.path.insert(0, str(E))
import score_runs as s, headline
from headline import HEAD
W = E / "round3"; F = E / "metric-fidelity"
ARMS = {"base": "D-v2-plan4-CB-kfree-openai-gpt-6-luna-1204r3", "rule": "D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r3"}
def fin(name):
    f = json.load(open(W / f"final_{name}.json")); return {(k["arm"], k["run"], k["option"], k.get("trap")): f[k["item_id"]] for k in json.load(open(W / "unblind" / f"key_{name}.json"))}
rj01, rj46 = fin("tr01"), fin("tr0406")
qf = json.load(open(F / "final_r3.json")); qk = {(k["label"], k["run"], k["option"]): qf[k["item_id"]] for k in json.load(open(F / "unblind/key_r3.json"))}
recs = []
for arm, lab in ARMS.items():
    for r in csv.DictReader(open(E / "results" / lab / "scores.csv")):
        if r["q"] not in HEAD: continue
        run, o = f"{r['q']}-r{r['rep']}", int(r["option"]); r2 = dict(r)
        if (arm, run, o, None) in rj01: r2["h_tr_TR01"] = rj01[(arm, run, o, None)]
        se_reg = headline.se(r2, "all")
        for t in ("TR04", "TR06"):
            if (arm, run, o, t) in rj46: r2[f"h_tr_{t}"] = rj46[(arm, run, o, t)]
        d = qk[(lab, run, o)]["direction_full_span"]
        recs.append(dict(arm=arm, q=r["q"], rep=r["rep"], se_reg=se_reg, se_all=headline.se(r2, "all"),
                         tgt=sum(s.verdict(r2, f"tr_{t}") == "FAIL" for t in ("TR04", "TR06")),
                         dg_ask=None if d == "NA" else d == "yes"))
def boot(m, B=4000):
    d = defaultdict(lambda: defaultdict(list))
    for x in recs:
        if x[m] is not None: d[x["arm"]][x["q"]].append(float(x[m]))
    q = sorted(set(d["base"]) & set(d["rule"])); rate = lambda a, qq: sum(sum(d[a][k]) for k in qq) / sum(len(d[a][k]) for k in qq)
    random.seed(1); ds = sorted(rate("rule", sm) - rate("base", sm) for sm in (random.choices(q, k=len(q)) for _ in range(B)))
    return f"base {rate('base', q):.2f} | rule {rate('rule', q):.2f} | rule − base {rate('rule', q) - rate('base', q):+.2f} [95% CI {ds[int(.025*B)]:+.2f}, {ds[int(.975*B)-1]:+.2f}] ({len(q)} q)"
print("silent-error, registered (TR01 re-judged): ", boot("se_reg"))
print("silent-error, TR01/TR04/TR06 re-judged:    ", boot("se_all"))
print("TR04+TR06 failing per option, re-judged:   ", boot("tgt"))
print("DGR Time, asked-window:                    ", boot("dg_ask"))
for a in ARMS:
    for m in ("se_reg", "tgt"):
        v = {rp: [x[m] for x in recs if x["arm"] == a and x["rep"] == rp] for rp in "12"}
        print(f"  {a} {m}: rep1 {sum(v['1'])}/{len(v['1'])}, rep2 {sum(v['2'])}/{len(v['2'])}")
