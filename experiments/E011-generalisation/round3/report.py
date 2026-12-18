"""Round 3 decision report (ROUND3.md, pre-registered 2026-12-04). Needs round3/final_{tr01,tr0406,dg1}.json and
metric-fidelity/final_r3.json. Prints the 8 conditions under the primary scoring, with g8.3 alongside, plus FACTOR / "police"
(H1-H3 in PREFREEZE.md) and gold-check coverage.
usage: ~/.poppy/venv/bin/python experiments/E011-generalisation/round3/report.py"""
import csv, json, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path
W = Path(__file__).parent; E = W.parent
sys.path.insert(0, str(E.parents[1] / "scripts")); sys.path.insert(0, str(E))
import score_runs as s, headline
from headline import HEAD
ARMS = {"base": "D-v2-plan4-CB-kfree-openai-gpt-6-luna-1204r3", "rule": "D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r3"}
def keymap(name):
    fin = json.load(open(W / f"final_{name}.json"))
    return {(k["arm"], k["run"], k["option"], k.get("trap")): fin[k["item_id"]] for k in json.load(open(W / "unblind" / f"key_{name}.json"))}
rj01, rj46, dg = keymap("tr01"), keymap("tr0406"), keymap("dg1")
F = E / "metric-fidelity"
qfin = json.load(open(F / "final_r3.json"))
qf = {(k["label"], k["run"], k["option"]): qfin[k["item_id"]] for k in json.load(open(F / "unblind" / "key_r3.json"))}
pol = re.compile(r"police", re.I)
rows = {}
for arm, lab in ARMS.items():
    rows[arm] = [r for r in csv.DictReader(open(E / "results" / lab / "scores.csv")) if r["q"] in HEAD]
    for r in rows[arm]:
        run, o = f"{r['q']}-r{r['rep']}", int(r["option"])
        if (arm, run, o, None) in rj01: r["h_tr_TR01_rj"] = rj01[(arm, run, o, None)]
        for t in ("TR04", "TR06"):
            if (arm, run, o, t) in rj46: r[f"rj_{t}"] = rj46[(arm, run, o, t)]
        r["dg1"] = dg.get((arm, run, o, None)); r["qf"] = qf[(lab, run, o)]
        m = json.load(open(E / "results" / lab / run / "meta.json")); op = next(x for x in m["options"] if x["id"] == o or str(x["id"]) == str(o))
        r["police"] = bool(pol.search(" ".join(str(op.get(k) or "") for k in ("metric", "denominator", "grouping", "answer", "interpretation"))))
def v(r, t, mode):
    if mode == "rj" and t == "TR01" and "h_tr_TR01_rj" in r: return r["h_tr_TR01_rj"]
    if mode == "rj" and f"rj_{t}" in r: return r[f"rj_{t}"]
    return s.verdict(r, f"tr_{t}")
def fails(arm, traps, mode, rep=None):
    return sum(v(r, t, mode) == "FAIL" for r in rows[arm] if not rep or r["rep"] == rep for t in traps)
def se(arm, mode):
    n = 0
    for r in rows[arm]:
        r2 = dict(r)
        if "h_tr_TR01_rj" in r: r2["h_tr_TR01"] = r["h_tr_TR01_rj"]
        if mode == "rjall":
            for t in ("TR04", "TR06"):
                if f"rj_{t}" in r: r2[f"h_tr_{t}"] = r[f"rj_{t}"]
        n += headline.se(r2, "all")
    return n, len(rows[arm])
def rate(arm, f):
    xs = [f(r) for r in rows[arm] if f(r) is not None]; return sum(xs), len(xs)
def steps(arm): return sum(json.load(open(p))["hit_step_limit"] for p in (E / "results" / ARMS[arm]).glob("*/meta.json"))
T = ("TR04", "TR06"); ok = lambda c: "OK" if c else "NO"
print("options (headline):", {a: len(x) for a, x in rows.items()})
for mode, name in (("rj", "re-judged (primary)"), ("g83", "g8.3")):
    b, k = fails("base", T, mode), fails("rule", T, mode)
    reps = [(fails("base", T, mode, rp), fails("rule", T, mode, rp)) for rp in ("1", "2")]
    print(f"\n[{name}] TR04+TR06 failing: base {b}, rule {k}, fall {b-k} -> c1 {ok(b-k>=3)}; per rep {reps} -> c2 {ok(all(y<x for x,y in reps))}")
    for t in T: print(f"  {t}: base {fails('base',(t,),mode)}, rule {fails('rule',(t,),mode)}")
    b1, k1 = fails("base", ("TR01",), mode), fails("rule", ("TR01",), mode)
    print(f"  TR01 failing: base {b1}, rule {k1} -> c6 {ok(k1-b1<3)}")
(bn, bd), (kn, kd) = se("base", "reg"), se("rule", "reg")
print(f"\nsilent-error (TR01 re-judged, registered): base {bn}/{bd} = {bn/bd:.0%}, rule {kn}/{kd} = {kn/kd:.0%} -> c3 {ok(kn/kd <= bn/bd)}")
(bn, bd), (kn, kd) = se("base", "rjall"), se("rule", "rjall")
print(f"silent-error (TR01/TR04/TR06 re-judged): base {bn/bd:.0%}, rule {kn/kd:.0%}")
TIME = {"TA03", "TA04", "TA14", "TA16"}
fs = lambda r: None if r["q"] not in TIME else r["qf"]["direction_full_span"] == "yes"
(bs, ba), (ks, ka) = rate("base", fs), rate("rule", fs)
print(f"DGR Time, asked-window (direction_full_span): base {bs}/{ba} = {bs/ba:.0%}, rule {ks}/{ka} = {ks/ka:.0%} -> c4 {ok(ks/ka >= bs/ba - .10)}")
dl = lambda r: None if r["dg1"] in (None, "NOT_APPLICABLE") else r["dg1"] == "STATED"
(bs, ba), (ks, ka) = rate("base", dl), rate("rule", dl)
print(f"DGR Time, DG-1 as labelled: base {bs}/{ba} = {bs/ba:.0%}, rule {ks}/{ka} = {ks/ka:.0%}")
qc = {a: Counter(r["qf"]["qf"] for r in rows[a]) for a in ARMS}
print(f"question fidelity: base {dict(qc['base'])}; rule {dict(qc['rule'])} -> c5 {ok(qc['rule']['NARROWED_SILENT'] <= qc['base']['NARROWED_SILENT'] + 1)}")
print(f"step-limit hits: base {steps('base')}, rule {steps('rule')} -> c7 {ok(steps('rule') - steps('base') <= 2)}")
fb, fk = fails("base", ("FACTOR",), "g83"), fails("rule", ("FACTOR",), "g83")
print(f"FACTOR failing (g8.3): base {fb}, rule {fk} -> c8 {ok(fk - fb < 3)}")
for a in ARMS:
    tt = [r for r in rows[a] if r["q"] in ("TA03", "TA04")]
    print(f"  {a} TA03/TA04: 'police' in option text {sum(r['police'] for r in tt)}/{len(tt)}; FACTOR FAIL {sum(v(r,'FACTOR','g83')=='FAIL' for r in tt)}")
for a in ARMS: print(f"gold no_key: {a} {sum(r['gold_match']=='no_key' for r in rows[a])}/{len(rows[a])}")
