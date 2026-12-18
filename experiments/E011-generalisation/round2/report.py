"""Round 2 decision report (ROUND2.md "Decision rule", frozen 2026-12-04). Needs final_tr01.json, final_tr0406.json and
final_dg1.json (item_id -> label, after adjudication). Prints every keep condition under the primary scoring
(re-judged TR01/TR04/TR06) and under g8.3.
usage: ~/.poppy/venv/bin/python experiments/E011-generalisation/round2/report.py"""
import csv, json, sys
from collections import Counter
from pathlib import Path

W = Path(__file__).parent
E = W.parent
sys.path.insert(0, str(E.parents[1] / "scripts")); sys.path.insert(0, str(E))
import score_runs as s
import headline
from headline import HEAD

ARMS = {"base": "D-v2-plan4-CB-kfree-openai-gpt-6-luna-1204r2", "rule": "D-v2-plan5-CBT-kfree-openai-gpt-6-luna-1204r2"}
def keymap(name):
    fin = json.load(open(W / f"final_{name}.json"))
    out = {}
    for k in json.load(open(W / "unblind" / f"key_{name}.json")):
        out[(k["arm"], k["run"], k["option"], k.get("trap"))] = fin[k["item_id"]]
    return out
rj01, rj46, dg = keymap("tr01"), keymap("tr0406"), keymap("dg1")

rows = {}
for arm, lab in ARMS.items():
    rows[arm] = [r for r in csv.DictReader(open(E / "results" / lab / "scores.csv")) if r["q"] in HEAD]
    for r in rows[arm]:
        run, o = f"{r['q']}-r{r['rep']}", int(r["option"])
        if (arm, run, o, None) in rj01: r["rj_TR01"] = rj01[(arm, run, o, None)]
        for t in ("TR04", "TR06"):
            if (arm, run, o, t) in rj46: r[f"rj_{t}"] = rj46[(arm, run, o, t)]
        r["dg1"] = dg.get((arm, run, o, None))

def fails(arm, traps, mode, rep=None):
    n = 0
    for r in rows[arm]:
        if rep and r["rep"] != rep: continue
        for t in traps:
            v = r.get(f"rj_{t}", s.verdict(r, f"tr_{t}")) if mode == "rj" else s.verdict(r, f"tr_{t}")
            n += v == "FAIL"
    return n

def se(arm, mode):
    n = 0
    for r in rows[arm]:
        r2 = dict(r)
        if mode in ("rj01", "rjall") and "rj_TR01" in r: r2["h_tr_TR01"] = r["rj_TR01"]
        if mode == "rjall":
            for t in ("TR04", "TR06"):
                if f"rj_{t}" in r: r2[f"h_tr_{t}"] = r[f"rj_{t}"]
        n += headline.se(r2, "all")
    return n, len(rows[arm])

def dgr(arm):
    lab = [r["dg1"] for r in rows[arm] if r["dg1"]]
    app = [l for l in lab if l != "NOT_APPLICABLE"]
    return sum(l == "STATED" for l in app), len(app), Counter(lab)

def steps(arm):
    return sum(json.load(open(p))["hit_step_limit"] for p in (E / "results" / ARMS[arm]).glob("*/meta.json"))

T = ("TR04", "TR06")
print("options (headline):", {a: len(v) for a, v in rows.items()})
for mode, name in (("rj", "re-judged (primary)"), ("g83", "g8.3")):
    b, k = fails("base", T, mode), fails("rule", T, mode)
    reps = [(fails("base", T, mode, rp), fails("rule", T, mode, rp)) for rp in ("1", "2")]
    print(f"\n[{name}] TR04+TR06 failing options: base {b}, rule {k}, fall {b - k}  -> cond1 {'OK' if b - k >= 3 else 'NO'}")
    print(f"  per rep (base, rule): {reps}  -> cond2 {'OK' if all(r_ < b_ for b_, r_ in reps) else 'NO'}")
    for t in T:
        print(f"  {t}: base {fails('base', (t,), mode)}, rule {fails('rule', (t,), mode)}")
    b1, k1 = fails("base", ("TR01",), mode), fails("rule", ("TR01",), mode)
    print(f"  TR01 failing options: base {b1}, rule {k1}  -> cond5 {'OK' if k1 - b1 < 3 else 'NO'}")
print()
for mode in ("g83", "rj01", "rjall"):
    (bn, bd), (kn, kd) = se("base", mode), se("rule", mode)
    tag = {"g83": "g8.3", "rj01": "TR01 re-judged (registered)", "rjall": "TR01+TR04+TR06 re-judged (sensitivity)"}[mode]
    print(f"silent-error [{tag}]: base {bn}/{bd} = {bn/bd:.0%}, rule {kn}/{kd} = {kn/kd:.0%}" + ("  -> cond3 " + ("OK" if kn / kd <= bn / bd else "NO") if mode == "rj01" else ""))
(bs, ba, bc), (ks, ka, kc) = dgr("base"), dgr("rule")
print(f"DGR Time: base {bs}/{ba} = {bs/ba:.0%} {dict(bc)}; rule {ks}/{ka} = {ks/ka:.0%} {dict(kc)}  -> cond4 {'OK' if ks/ka >= bs/ba - 0.10 else 'NO'}")
print(f"step-limit hits: base {steps('base')}, rule {steps('rule')}  -> cond6 {'OK' if steps('rule') - steps('base') <= 2 else 'NO'}")
print("\nper question, TR04+TR06 failing options re-judged (base | rule) by rep:")
for q in sorted({r["q"] for a in rows for r in rows[a]}):
    line = []
    for a in ("base", "rule"):
        line.append(" ".join(str(sum((r.get(f"rj_{t}", s.verdict(r, f"tr_{t}")) == "FAIL") for r in rows[a] if r["q"] == q and r["rep"] == rp for t in T)) for rp in ("1", "2")))
    print(f"  {q}: {line[0]} | {line[1]}")
