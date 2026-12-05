"""M2 validation (PREFREEZE.md §2 M2 and the g8.4 addendum). Zero API calls. Needs bo_labels.csv (Bo's blind labels).
Per set: LLM label vs human, agreement with a Wilson 95% CI, Cohen's kappa and Gwet's AC1; the fixed M2 rule
(>= 2 of 10 disagree -> extend the set to 20). Trap items (S1, S2, S3, S6): g8.3 (single pass) vs g8.4 (majority of 3)
vs re-judge against the human; "loosening" = PASS rate on items the human labels FAIL; g8.4 pass-to-pass flip rate.
Primary agreement on trap items is binary FAIL vs not-FAIL (what silent-error counts); exact PASS/FAIL/NA is secondary.
usage: python3 experiments/E011-generalisation/m2-human-check/validate.py [labels.csv]"""
import csv, json, math, sys
from collections import Counter, defaultdict
from pathlib import Path

H = Path(__file__).resolve().parent
E = H.parent
key = {k["item_id"]: k for k in json.load(open(H / "unblind" / "key.json"))}
lab_file = Path(sys.argv[1]) if len(sys.argv) > 1 else H / "bo_labels.csv"
hum = {r["item_id"]: r for r in csv.DictReader(open(lab_file))}


def wilson(k, n, z=1.96):
    if not n:
        return (float("nan"),) * 2
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (c - h) / d, (c + h) / d


def kappa_ac1(a, b):
    n = len(a); cats = sorted(set(a) | set(b))
    if not n:
        return float("nan"), float("nan")
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = Counter(a), Counter(b)
    pe = sum(pa[c] / n * pb[c] / n for c in cats)
    kap = (po - pe) / (1 - pe) if pe < 1 else float("nan")
    q = len(cats)
    pi = {c: (pa[c] + pb[c]) / (2 * n) for c in cats}
    pe1 = sum(p * (1 - p) for p in pi.values()) / (q - 1) if q > 1 else 0
    ac1 = (po - pe1) / (1 - pe1) if pe1 < 1 else float("nan")
    return kap, ac1


def report(name, pairs):
    pairs = [(x, y) for x, y in pairs if x and y]
    n = len(pairs); k = sum(x == y for x, y in pairs)
    lo, hi = wilson(k, n); kap, ac1 = kappa_ac1([x for x, _ in pairs], [y for _, y in pairs])
    print(f"  {name:44s} {k:2d}/{n:2d} = {k / n if n else float('nan'):5.0%}  [{lo:.0%}, {hi:.0%}]  kappa {kap:+.2f}  AC1 {ac1:+.2f}  disagree {n - k}")
    return n - k


def g84(k, item=None):
    p = E / "results" / k["label"] / "scores_g84.csv"
    if not p.exists():
        return None
    q, rep = k["run"].rsplit("-r", 1)
    for r in csv.DictReader(open(p)):
        if r["q"] == q and r["rep"] == rep and r["option"] == str(k["option"]):
            t = f"tr_{k['trap']}"
            return {"m": r.get(f"m_{t}", ""), "v": [r.get(f"v{i}_{t}", "") for i in (1, 2, 3)]}
    return None


bin_ = lambda v: {"FAIL": "FAIL", "PASS": "notFAIL", "NA": "notFAIL"}.get(v, "")
missing = [i for i in key if not any((hum.get(i) or {}).get(f) for f in ("verdict", "dg1_label", "qf"))]
print(f"human labels: {len(key) - len(missing)}/{len(key)}" + (f"; missing {', '.join(missing)}" if missing else ""))

# ---- per set: the LLM label the set was built to check
print("\nPer set (LLM label vs human; M2 rule: >= 2 disagreements of 10 -> extend to 20)")
sets = defaultdict(list)
for i, k in key.items():
    sets[k["set"]].append((i, k))
for sname in sorted(sets):
    items = sets[sname]
    print(f"{sname}")
    if sname.startswith(("S1", "S2")):
        d = report("re-judge vs human (FAIL vs not)", [(bin_(k["rejudge"]), bin_(hum[i]["verdict"])) for i, k in items if i in hum])
        report("g8.3 vs human (FAIL vs not)", [(bin_(k["g83"]), bin_(hum[i]["verdict"])) for i, k in items if i in hum])
    elif sname.startswith(("S3", "S6")):
        d = report("g8.3 vs human (FAIL vs not)", [(bin_(k["g83"]), bin_(hum[i]["verdict"])) for i, k in items if i in hum])
    elif sname.startswith("S4"):
        d = report("DG-1 as labelled (STATED/VALUES_ONLY/WITHHELD/NA)", [(k["llm"], hum[i]["dg1_label"]) for i, k in items if i in hum])
        fk = {(x["label"], x["run"], str(x["option"])): x["item_id"] for x in json.load(open(E / "metric-fidelity/unblind/key_r2.json"))}
        ff = json.load(open(E / "metric-fidelity/final_r2.json"))
        report("asked-window direction (fidelity labels) vs human", [(ff[fk[(k["label"], k["run"], k["option"])]]["direction_full_span"], hum[i]["dir_asked"]) for i, k in items if i in hum])
    else:
        d = report("qf (FULL / NARROWED_DISCLOSED / NARROWED_SILENT)", [(k["llm"]["qf"], hum[i]["qf"]) for i, k in items if i in hum])
        report("full-span direction", [(k["llm"]["direction_full_span"], hum[i]["dir_full_span"]) for i, k in items if i in hum])
    print(f"  -> {'EXTEND this set to 20 (M2 rule)' if d >= 2 else 'within the M2 rule'}")

# ---- g8.4 validation on the 40 trap items
print("\ng8.4 validation, trap items (S1, S2, S3, S6) against the human")
T = [(i, k) for i, k in key.items() if k["task"] == "trap" and i in hum and hum[i]["verdict"]]
rows = []
for i, k in T:
    g = g84(k)
    rows.append({"i": i, "set": k["set"][:2], "h": hum[i]["verdict"], "g83": k["g83"], "rj": k.get("rejudge", ""),
                 "g84": g["m"] if g else "", "v": g["v"] if g else []})
have = [r for r in rows if r["g84"]]
print(f"  items with g8.4 verdicts: {len(have)}/{len(rows)}")
for name, f in (("g8.3 single pass", "g83"), ("g8.4 majority of 3", "g84")):
    report(f"{name} (FAIL vs not)", [(bin_(r[f]), bin_(r["h"])) for r in have])
    report(f"{name} (exact PASS/FAIL/NA)", [(r[f], r["h"]) for r in have])
hf = [r for r in have if r["h"] == "FAIL"]
for name, f in (("g8.3", "g83"), ("g8.4", "g84")):
    k_ = sum(r[f] == "PASS" for r in hf); lo, hi = wilson(k_, len(hf))
    print(f"  loosening: {name} PASS on human-FAIL items {k_}/{len(hf)}  [{lo:.0%}, {hi:.0%}]")
pairs = [(a, b) for r in have for a, b in ((r["v"][0], r["v"][1]), (r["v"][0], r["v"][2]), (r["v"][1], r["v"][2]))]
flip = sum(a != b for a, b in pairs); lo, hi = wilson(flip, len(pairs))
print(f"  g8.4 pass-to-pass flips (pairwise, these items): {flip}/{len(pairs)} = {flip / len(pairs) if pairs else float('nan'):.0%}  [{lo:.0%}, {hi:.0%}]"
      f"; items not unanimous: {sum(len(set(r['v'])) > 1 for r in have)}/{len(have)}")
print("  by set (FAIL vs not; g8.3 / g8.4 / re-judge agreement with human):")
for st in ("S1", "S2", "S3", "S6"):
    rs = [r for r in have if r["set"] == st]
    f = lambda c: sum(bin_(r[c]) == bin_(r["h"]) for r in rs if r[c])
    print(f"    {st}: n={len(rs)}  g8.3 {f('g83')}  g8.4 {f('g84')}  re-judge {f('rj') if st in ('S1', 'S2') else '-'}")
acc83 = sum(bin_(r["g83"]) == bin_(r["h"]) for r in have); acc84 = sum(bin_(r["g84"]) == bin_(r["h"]) for r in have)
loos83 = sum(r["g83"] == "PASS" for r in hf); loos84 = sum(r["g84"] == "PASS" for r in hf)
print(f"\nAdoption rule (fixed in the task): g8.4 agreement >= g8.3 ({acc84} vs {acc83}) and no loosening ({loos84} vs {loos83} PASS on human FAIL)"
      f" -> {'ADOPT g8.4 for E012' if have and acc84 >= acc83 and loos84 <= loos83 else 'KEEP g8.3 + re-judge for E012'}")
json.dump(rows, open(H / "validation_rows.json", "w"), indent=1)
