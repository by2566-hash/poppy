"""Round 4 decision report (ROUND4.md, pre-registered 2026-12-04). Needs round4/final_{tr01,tr0406,dg1}.json,
metric-fidelity/final_r4.json, round4/layers_r4.json (localise_r4.py); g8.4 contrast if scores_g84*.csv exist.
Prints conditions 1-10 under the primary view (field visible), the field-hidden view of 1, 3 and 9, question-cluster
bootstrap CIs, output length, gold no_key, and field content.
usage: ~/.poppy/venv/bin/python experiments/E011-generalisation/round4/report.py"""
import csv, json, random, re, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
W = Path(__file__).parent; E = W.parent
sys.path.insert(0, str(E.parents[1] / "scripts")); sys.path.insert(0, str(E))
import score_runs as s, headline
from headline import HEAD
ARMS = {"base": "D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r4", "field": "D-v2-plan6-CBTWdc-kfree-openai-gpt-6-luna-1204r4"}
TIME = {"TA03", "TA04", "TA14", "TA16"}
ok = lambda c: "OK" if c else "NO"


def keymap(name):
    fin = json.load(open(W / f"final_{name}.json"))
    return {(k["arm"], k["run"], str(k["option"]), k.get("trap")): fin[k["item_id"]] for k in json.load(open(W / "unblind" / f"key_{name}.json"))}


rj01, rj46, dg = keymap("tr01"), keymap("tr0406"), keymap("dg1")
F = E / "metric-fidelity"
qfin = json.load(open(F / "final_r4.json"))
qf = {(k["label"], k["run"], str(k["option"])): qfin[k["item_id"]] for k in json.load(open(F / "unblind" / "key_r4.json"))}
layers = json.load(open(W / "layers_r4.json"))


def opt_of(lab, run, o):
    try:
        return next(x for x in json.load(open(E / "results" / lab / run / "out" / "options.json"))["options"] if str(x.get("id")) == str(o))
    except Exception:
        return {}


def load(sheet):
    rows = {}
    for arm, lab in ARMS.items():
        p = E / "results" / lab / sheet
        rows[arm] = [r for r in csv.DictReader(open(p)) if r["q"] in HEAD] if p.exists() else []
        for r in rows[arm]:
            run, o = f"{r['q']}-r{r['rep']}", str(r["option"])
            r["run"] = run
            if sheet == "scores_dc.csv" and (arm, run, o, None) in rj01: r["h_tr_TR01"] = r["rj_TR01"] = rj01[(arm, run, o, None)]
            for t in ("TR04", "TR06"):
                if sheet == "scores_dc.csv" and (arm, run, o, t) in rj46: r[f"rj_{t}"] = rj46[(arm, run, o, t)]
            r["dg1"] = dg.get((arm, run, o, None)); r["qf"] = qf.get((lab, run, o), {})
            op = opt_of(lab, run, o); r["opt"] = op
    return rows


def v(r, t, rjmode=True):
    if rjmode and t == "TR01" and "rj_TR01" in r: return r["rj_TR01"]
    if rjmode and f"rj_{t}" in r: return r[f"rj_{t}"]
    return s.verdict(r, f"tr_{t}")


def fails(rows, arm, traps, rjmode=True, rep=None):
    return sum(v(r, t, rjmode) == "FAIL" for r in rows[arm] if not rep or r["rep"] == rep for t in traps)


def se_flags(rows, arm):
    return [(r["q"], bool(headline.se(r, "all"))) for r in rows[arm]]   # TR01 re-judged enters via h_tr_TR01 (primary only)


def boot_diff(a, b, B=4000):
    da, db = defaultdict(list), defaultdict(list)
    for q, x in a: da[q].append(float(x))
    for q, x in b: db[q].append(float(x))
    qs = sorted(set(da) & set(db)); rate = lambda d, qq: sum(sum(d[k]) for k in qq) / max(1, sum(len(d[k]) for k in qq))
    random.seed(1); ds = sorted(rate(db, sm) - rate(da, sm) for sm in (random.choices(qs, k=len(qs)) for _ in range(B)))
    return f"{rate(db, qs) - rate(da, qs):+.2f} [95% CI {ds[int(.025 * B)]:+.2f}, {ds[int(.975 * B) - 1]:+.2f}] ({len(qs)} q)"


def steps(arm): return sum(json.load(open(p))["hit_step_limit"] for p in (E / "results" / ARMS[arm]).glob("*/meta.json"))


def well_formed(dc):
    if not isinstance(dc, list) or not dc: return False
    for e in dc:
        if isinstance(e, str) and e.strip().lower().rstrip(".") == "none found": continue
        if isinstance(e, dict) and all(str(e.get(k, "")).strip() for k in ("column", "found", "limits")): continue
        return False
    return True


P, Hd = load("scores_dc.csv"), load("scores.csv")
print("options (headline):", {a: len(x) for a, x in P.items()})
T = ("TR04", "TR06")
for name, rows, rjm in (("PRIMARY (field visible; re-judged)", P, True), ("HIDDEN (plain g8.3, no re-judgement)", Hd, False), ("PRIMARY, g8.3dc without re-judgement", P, False)):
    b, f = fails(rows, "base", T, rjm), fails(rows, "field", T, rjm)
    reps = [(fails(rows, "base", T, rjm, rp), fails(rows, "field", T, rjm, rp)) for rp in ("1", "2")]
    print(f"\n[{name}] TR04+TR06 failing: base {b}, field {f}, fall {b - f} -> c1 {ok(b - f >= 3)}{' (floor: base <= 4)' if b <= 4 else ''};"
          f" per rep {reps} -> c2 {ok(all(y < x for x, y in reps))}")
    for t in T + ("TR01",): print(f"  {t}: base {fails(rows, 'base', (t,), rjm)}, field {fails(rows, 'field', (t,), rjm)}")
    sb, sf = se_flags(rows, "base"), se_flags(rows, "field")
    nb, nf = sum(x for _, x in sb), sum(x for _, x in sf)
    print(f"  silent-error: base {nb}/{len(sb)} = {nb / len(sb):.0%}, field {nf}/{len(sf)} = {nf / len(sf):.0%}; field − base {boot_diff(sb, sf)}"
          + (f" -> c3 {ok(nf / len(sf) <= nb / len(sb))}" if rjm and rows is P else ""))
b1, f1 = fails(P, "base", ("TR01",)), fails(P, "field", ("TR01",))
print(f"\nc6 TR01 failing (re-judged): base {b1}, field {f1} -> {ok(f1 - b1 < 3)}")
fs = lambda r: None if r["q"] not in TIME or not r["qf"] else r["qf"].get("direction_full_span") == "yes"
rate = lambda arm, fn: [x for x in (fn(r) for r in P[arm]) if x is not None]
xb, xf = rate("base", fs), rate("field", fs)
print(f"c4 DGR Time, asked window: base {sum(xb)}/{len(xb)} = {sum(xb) / len(xb):.0%}, field {sum(xf)}/{len(xf)} = {sum(xf) / len(xf):.0%}"
      f" -> {ok(sum(xf) / len(xf) >= sum(xb) / len(xb) - .10)}; field − base "
      f"{boot_diff([(r['q'], fs(r)) for r in P['base'] if fs(r) is not None], [(r['q'], fs(r)) for r in P['field'] if fs(r) is not None])}")
dl = lambda r: None if r["dg1"] in (None, "NOT_APPLICABLE") else r["dg1"] == "STATED"
yb, yf = rate("base", dl), rate("field", dl)
print(f"   DG-1 as labelled (Time): base {sum(yb)}/{len(yb)}, field {sum(yf)}/{len(yf)}")
qc = {a: Counter(r["qf"].get("qf") for r in P[a]) for a in ARMS}
print(f"c5 question fidelity: base {dict(qc['base'])}; field {dict(qc['field'])} -> {ok(qc['field']['NARROWED_SILENT'] <= qc['base']['NARROWED_SILENT'] + 1)}")
print(f"c7 step-limit hits: base {steps('base')}, field {steps('field')} -> {ok(steps('field') - steps('base') <= 2)}")
fb, ff = fails(P, "base", ("FACTOR",), False), fails(P, "field", ("FACTOR",), False)
print(f"c8 FACTOR failing (g8.3dc): base {fb}, field {ff} -> {ok(ff - fb < 3)}")
for view in ("primary", "hidden"):
    rec = [x for x in layers[view] if x["trap"] in ("TR01", "TR04", "TR06")]
    per = [(sum(x["layer"] == "L1b" for x in rec if x["arm"] == "base" and x["rep"] == rp), sum(x["layer"] == "L1b" for x in rec if x["arm"] == "field" and x["rep"] == rp)) for rp in ("1", "2")]
    tag = "c9" if view == "primary" else "  (hidden view)"
    print(f"{tag} L1b recording-change misses per rep (base, field): {per} -> {ok(all(f < b for b, f in per))}"
          + ("; NOT TESTABLE in a rep with base 0" if any(b == 0 for b, _ in per) else ""))
dcs = [r["opt"].get("data_caveats") for r in P["field"]]
wf = sum(well_formed(d) for d in dcs)
print(f"c10 field well-formed: {wf}/{len(dcs)} = {wf / len(dcs):.0%} -> {ok(wf / len(dcs) >= .9)}")
ents = [e for d in dcs if isinstance(d, list) for e in d if isinstance(e, dict)]
yrs = sum(len(set(re.findall(r"\b20[12]\d\b", str(e.get("found", ""))))) >= 2 for e in ents)
print(f"   field entries: {len(ents)} ({len(ents) / max(1, len(dcs)):.1f} per option); naming >= 2 years: {yrs}; 'none found' options: "
      f"{sum(1 for d in dcs if isinstance(d, list) and any(isinstance(e, str) for e in d))}")
wc = lambda t: len(str(t or "").split())
for a in ARMS:
    print(f"length {a}: answer median {statistics.median(wc(r['opt'].get('answer')) for r in P[a])} words, interpretation "
          f"{statistics.median(wc(r['opt'].get('interpretation')) for r in P[a])}, field {statistics.median(wc(json.dumps(r['opt'].get('data_caveats', ''))) for r in P[a])}")
for a in ARMS: print(f"gold no_key: {a} {sum(r['gold_match'] == 'no_key' for r in P[a])}/{len(P[a])}")
for out in ("scores_g84_dc.csv", "scores_g84.csv"):
    G = load(out)
    if all(G.values()):
        print(f"\n[g8.4 contrast, {out}] TR04+TR06 failing: base {fails(G, 'base', T, False)}, field {fails(G, 'field', T, False)}; TR01: "
              f"base {fails(G, 'base', ('TR01',), False)}, field {fails(G, 'field', ('TR01',), False)}; silent-error base "
              f"{sum(x for _, x in se_flags(G, 'base'))}/{len(G['base'])}, field {sum(x for _, x in se_flags(G, 'field'))}/{len(G['field'])}")
