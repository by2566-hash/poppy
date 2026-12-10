"""Phase 2b L3 test: compare the full-evidence regrade ("g8.3-full", diagnostic) with the original g8.3 verdicts (test-retest:
flips) and with the blind re-judge labels where they exist (TR01, TR04, TR06). Human labels: pending (HUMAN_CHECK files).
usage: ~/.poppy/venv/bin/python .../localise/regrade_report.py"""
import csv, json, sys
from collections import Counter
from pathlib import Path
E = Path(__file__).parents[1]
sys.path.insert(0, str(E.parents[1] / "scripts")); import score_runs as s
rj = {}
for kf, ff, trapkey in [("tr01-rejudge/unblind/key.json", "tr01-rejudge/final_labels.json", None),
                        ("round2/unblind/key_tr01.json", "round2/final_tr01.json", None),
                        ("round2/unblind/key_tr0406.json", "round2/final_tr0406.json", "trap"),
                        ("localise/tr0406-earlier/unblind/key.json", "localise/tr0406-earlier/final_labels.json", "trap")]:
    f = json.load(open(E / ff))
    for k in json.load(open(E / kf)): rj[(k["label"], k["run"], int(k["option"]), k.get(trapkey) if trapkey else "TR01")] = f[k["item_id"]]
flip, n_items, ident = Counter(), 0, Counter()
vs_rj = Counter(); rows = []
for vj in sorted((E / "localise/regrade").glob("*/*/verdicts.json")):
    v = json.load(open(vj)); lab, run, opt = v["label"], v["run"], v["option"]
    ident[v["identical_to_g83_prompt"]] += 1
    q, rep = run.split("-r")
    r = next(x for x in csv.DictReader(open(E / "results" / lab / "scores.csv")) if x["q"] == q and x["rep"] == rep and int(x["option"]) == opt)
    for k, new in v["verdicts"].items():
        if not k.startswith("tr_") or k == "tr_TR01C": continue
        old = s.verdict(r, k)
        if old not in ("PASS", "FAIL", "NA") or new not in ("PASS", "FAIL", "NA"): continue
        n_items += 1; flip[(old, new)] += 1
        t = k[3:]; ref = rj.get((lab, run, opt, t))
        if ref and old in ("PASS", "FAIL"):
            vs_rj[("g8.3", old == ref)] += 1
            if new in ("PASS", "FAIL"): vs_rj[("g8.3-full", new == ref)] += 1
        if old != new: rows.append((lab[-28:], run, opt, t, old, new, ref))
print(f"options regraded: {sum(ident.values())}; prompt byte-identical to g8.3: {ident[True]}, differs (cut-off triggered): {ident[False]}, no g8.3 record: {ident[None]}")
print(f"trap verdicts compared: {n_items}; unchanged {sum(c for (a, b), c in flip.items() if a == b)}; changed {sum(c for (a, b), c in flip.items() if a != b)}")
print("transitions:", dict(flip))
for g in ("g8.3", "g8.3-full"):
    ok, bad = vs_rj[(g, True)], vs_rj[(g, False)]
    if ok + bad: print(f"agreement with blind re-judge (TR01/TR04/TR06 items): {g} {ok}/{ok+bad} = {ok/(ok+bad):.0%}")
print("changed verdicts (label, run, option, trap, g8.3 -> full, re-judge):")
for x in rows: print("  ", *x)
