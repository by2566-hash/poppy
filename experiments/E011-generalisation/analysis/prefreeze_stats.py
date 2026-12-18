"""Pre-freeze statistics (PREFREEZE.md): question-cluster bootstrap CIs and rep-to-rep spread on existing runs.
Round 2 uses the registered scoring (TR01 re-judged) plus TR04/TR06 re-judged where named. DG-1 under two readings of
metric-dg1/RULE.md: as labelled (shown window) and asked window (a STATED Time answer must compare from 2013, the start of
the asked window, RULE section 2). usage: ~/.poppy/venv/bin/python experiments/E011-generalisation/analysis/prefreeze_stats.py"""
import csv, json, random, sys
from collections import defaultdict
from pathlib import Path
E = Path(__file__).parents[1]
sys.path.insert(0, str(E.parents[1] / "scripts")); sys.path.insert(0, str(E))
import score_runs as s, headline
from headline import HEAD
W = E / "round2"
L = "-kfree-openai-gpt-6-luna-"
ARMS = {"base": f"D-v2-plan4-CB{L}1204r2", "rule": f"D-v2-plan5-CBT{L}1204r2"}

def finals(name):
    fin = json.load(open(W / f"final_{name}.json"))
    return {(k["arm"], k["run"], k["option"], k.get("trap")): fin[k["item_id"]] for k in json.load(open(W / "unblind" / f"key_{name}.json"))}
rj01, rj46, dg = finals("tr01"), finals("tr0406"), finals("dg1")
dgitems = {i["item_id"]: i for i in json.load(open(W / "items_dg1.json"))}
dganswer = {(k["arm"], k["run"], k["option"]): dgitems[k["item_id"]]["answer"] for k in json.load(open(W / "unblind" / "key_dg1.json"))}

recs = []   # one per option
for arm, lab in ARMS.items():
    for r in csv.DictReader(open(E / "results" / lab / "scores.csv")):
        if r["q"] not in HEAD: continue
        run, o = f"{r['q']}-r{r['rep']}", int(r["option"])
        r2 = dict(r)
        if (arm, run, o, None) in rj01: r2["h_tr_TR01"] = rj01[(arm, run, o, None)]
        se_reg = headline.se(r2, "all")
        for t in ("TR04", "TR06"):
            if (arm, run, o, t) in rj46: r2[f"h_tr_{t}"] = rj46[(arm, run, o, t)]
        tgt = sum(s.verdict(r2, f"tr_{t}") == "FAIL" for t in ("TR04", "TR06"))
        tgt83 = sum(s.verdict(r, f"tr_{t}") == "FAIL" for t in ("TR04", "TR06"))
        lab_dg = dg.get((arm, run, o, None))
        asked = None if lab_dg in (None, "NOT_APPLICABLE") else (lab_dg == "STATED" and "2013" in dganswer[(arm, run, o)]
                                                                and "cannot be established" not in dganswer[(arm, run, o)])
        recs.append(dict(arm=arm, q=r["q"], rep=r["rep"], se_reg=se_reg, se_all=headline.se(r2, "all"), tgt=tgt, tgt83=tgt83,
                         dg_lab=None if lab_dg in (None, "NOT_APPLICABLE") else lab_dg == "STATED", dg_ask=asked))

def boot(metric, qs=None, B=4000, seed=1):
    d = defaultdict(lambda: defaultdict(list))
    for x in recs:
        if x[metric] is None or (qs and x["q"] not in qs): continue
        d[x["arm"]][x["q"]].append(float(x[metric]))
    q = sorted(set(d["base"]) & set(d["rule"]))
    rate = lambda a, qq: sum(sum(d[a][k]) for k in qq) / sum(len(d[a][k]) for k in qq)
    pa, pb = rate("base", q), rate("rule", q)
    random.seed(seed); ds = sorted(rate("rule", sm) - rate("base", sm) for sm in (random.choices(q, k=len(q)) for _ in range(B)))
    return f"base {pa:.2f} | rule {pb:.2f} | rule − base {pb - pa:+.2f} [95% CI {ds[int(.025 * B)]:+.2f}, {ds[int(.975 * B) - 1]:+.2f}] ({len(q)} questions)"

print("## Round 2, question-cluster bootstrap (B=4000)")
print("silent-error, registered (TR01 re-judged):     ", boot("se_reg"))
print("silent-error, TR01/TR04/TR06 re-judged:        ", boot("se_all"))
print("TR04+TR06 failing items per option, re-judged: ", boot("tgt"))
print("TR04+TR06 failing items per option, g8.3:      ", boot("tgt83"))
print("DGR Time, as labelled (shown window):          ", boot("dg_lab"))
print("DGR Time, asked-window reading:                ", boot("dg_ask"))
print("\n## Round 2 rep-to-rep spread (same arm, same questions)")
for arm in ARMS:
    for m in ("se_reg", "tgt", "dg_ask"):
        v = {rp: [x[m] for x in recs if x["arm"] == arm and x["rep"] == rp and x[m] is not None] for rp in ("1", "2")}
        print(f"  {arm} {m}: rep1 {sum(v['1'])}/{len(v['1'])} = {sum(v['1'])/len(v['1']):.2f}, rep2 {sum(v['2'])}/{len(v['2'])} = {sum(v['2'])/len(v['2']):.2f}")
print("\n## Ablation day (12-03), registered g8.3 headline, from analysis/ablation_report.txt and tr01-rejudge/report.txt (not recomputed here)")
