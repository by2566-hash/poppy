"""TR01 re-judgement report (RULE.md, §Procedure step 5). Per arm: TR01 FAIL under g8.3 and re-judged; silent-error
recomputed with the re-judged TR01 beside the registered value (headline questions, TR01C excluded as registered).
usage: ~/.poppy/venv/bin/python experiments/E011-generalisation/tr01-rejudge/report.py"""
import csv, json, sys
from collections import Counter
from pathlib import Path
W = Path(__file__).parent; E = W.parent
sys.path.insert(0, str(E.parents[1] / "scripts")); sys.path.insert(0, str(E))
import score_runs as s
import headline as h
lab = json.load(open(W / "final_labels.json")); key = json.load(open(W / "unblind" / "key.json"))
a = {k["item_id"]: k for k in key}
r1 = {r["item_id"]: r for r in csv.DictReader(open(W / "reader1.csv"))}; r2 = {r["item_id"]: r for r in csv.DictReader(open(W / "reader2.csv"))}
print(f"items {len(lab)}; readers agree {sum(r1[i]['label'] == r2[i]['label'] for i in lab)}/{len(lab)}; "
      f"labels differing from g8.3: {Counter(a[i]['g83'] + '->' + lab[i] for i in lab if lab[i] != a[i]['g83'])}\n")
RJ = {(k["label"], k["run"], k["option"]): lab[k["item_id"]] for k in key}
ARMS = {}
for k in key: ARMS.setdefault(k["arm"], k["label"])
ORDER = ["Dv2-1203", "v4-1203", "v4-1119", "abl-v3", "abl-v4", "abl-v4-guard", "abl-v4-filtercheck", "abl-v4-denominator"]
def rows(label, rejudged):
    out = []
    for r in csv.DictReader(open(E / "results" / label / "scores.csv")):
        if r["q"] not in h.HEAD: continue
        if rejudged and s.verdict(r, "tr_TR01") in ("PASS", "FAIL"):
            r = dict(r); r["h_tr_TR01"] = RJ[(label, f"{r['q']}-r{r['rep']}", int(r["option"]))]
        out.append(r)
    return out
print("| arm | options | TR01 applicable | TR01 FAIL g8.3 | TR01 FAIL re-judged | silent-error g8.3 | silent-error re-judged |")
print("|---|---|---|---|---|---|---|")
S = {}
for arm in ORDER:
    lb = ARMS[arm]; g, rj = rows(lb, False), rows(lb, True); S[arm] = (g, rj)
    ap = sum(s.verdict(r, "tr_TR01") in ("PASS", "FAIL") for r in g)
    f = lambda rr: sum(s.verdict(r, "tr_TR01") == "FAIL" for r in rr)
    se = lambda rr: f"{sum(h.se(r, 'all') for r in rr)}/{len(rr)} = {sum(h.se(r, 'all') for r in rr) / len(rr):.0%}"
    print(f"| {arm} | {len(g)} | {ap} | {f(g)} | {f(rj)} | {se(g)} | {se(rj)} |")
print("\nRegistered headline (D v2 1203 vs v4 1203), g8.3:   ", h.paired(S["Dv2-1203"][0], S["v4-1203"][0], h.HEAD, "all"))
print("Same comparison with TR01 re-judged (sensitivity):", h.paired(S["Dv2-1203"][1], S["v4-1203"][1], h.HEAD, "all"))
