"""E012 decision report (PROTOCOL.md §3-§4, pre-written). Zero API calls. Prints and writes the primary view, the decision
statements and every secondary view.
--scorer is decided mechanically before this runs (PROTOCOL.md §3; pipeline/scorer_choice.py):
  g84    primary = scores_g84.csv (g8.4, majority of 3 passes) for every item, TR01/TR04/TR06 included.
  g83rj  primary = scores.csv (g8.3 pass 1) with TR01, TR04 and TR06 replaced by the blind re-judgement (judging/final_*.json),
         except families listed in --revert (re-judge rule rejected by M2), which keep g8.3.
--seal writes the report to --out and prints no number (used by the dry run for the g8.4 branch, so no g8.4 result is seen
before Bo's M2 labels are in).
usage: [E012_MODE=dryrun] ~/.poppy/venv/bin/python experiments/E012-heldout/pipeline/report.py --scorer g83rj|g84
       [--revert TR01 TR04 TR06] [--out PATH] [--seal]"""
import argparse, csv, json, random, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import config as C
sys.path.insert(0, str(C.ROOT / "scripts"))
import score_runs as s

ap = argparse.ArgumentParser()
ap.add_argument("--scorer", required=True, choices=["g84", "g83rj"])
ap.add_argument("--revert", nargs="*", default=[], choices=["TR01", "TR04", "TR06"])
ap.add_argument("--out", default=str(C.REPORT)); ap.add_argument("--seal", action="store_true")
a = ap.parse_args()
REC = ("TR01", "TR04", "TR06")
TIME = C.time_questions()
W = C.WORK
OUT = []
say = lambda *x: OUT.append(" ".join(str(y) for y in x))


def final_map(name, with_trap=False):
    p = W / f"final_{name}.json"
    if not p.exists(): return {}
    fin = json.load(open(p))
    return {(k["arm"], k["run"], str(k["option"])) + ((k["trap"],) if with_trap else ()): fin[k["item_id"]]
            for k in json.load(open(W / "unblind" / f"key_{name}.json")) if k["item_id"] in fin}


RJ01, RJ46, DG, QF = final_map("tr01"), final_map("tr0406", True), final_map("dg1"), final_map("fid")


def sheet(arm, name):
    p = C.RES / C.ARMS[arm] / name
    return {(r["q"], r["rep"], r["option"]): r for r in csv.DictReader(open(p))} if p.exists() else None


def load(arm, view, qs):
    """view: primary | g83 | g83rj | g84 | p2rj. Returns option rows on questions qs, with dg1/qf/meta attached."""
    p1 = sheet(arm, "scores.csv")
    src = {"g84": sheet(arm, "scores_g84.csv"), "p2rj": sheet(arm, "scores_p2.csv")}.get(view if view != "primary" else ("g84" if a.scorer == "g84" else "x"), p1)
    if src is None: return None
    rj = (view == "g83rj" or view == "p2rj" or (view == "primary" and a.scorer == "g83rj"))
    rows = []
    for key, r0 in src.items():
        if r0["q"] not in qs: continue
        r = dict(r0)
        for c in s.HUMAN: r[c] = p1.get(key, {}).get(c, "")   # human columns (h_gold) live in scores.csv
        run, o = f"{r['q']}-r{r['rep']}", str(r["option"])
        r["run"], r["arm"] = run, arm
        if rj:
            for t in REC:
                if t in a.revert: continue
                lab = RJ01.get((arm, run, o)) if t == "TR01" else RJ46.get((arm, run, o, t))
                if lab: r[f"h_tr_{t}"] = lab
                elif s.verdict(r, f"tr_{t}") in ("PASS", "FAIL") and view != "p2rj": r["missing_rj"] = r.get("missing_rj", "") + t
        r["dg1"], r["qf"] = DG.get((arm, run, o)), QF.get((arm, run, o))
        m = json.load(open(C.RES / C.ARMS[arm] / run / "meta.json"))
        op = next((x for x in m["options"] if str(x["id"]) == o), {})
        r["words"] = len(f"{op.get('answer') or ''} {op.get('interpretation') or ''}".split())
        rows.append(r)
    return rows


def se(r, drop=()):
    tr = [k for k in s.ALL_ITEMS if k.startswith("tr_") and k != "tr_TR01C" and k not in drop and s.verdict(r, k) == "FAIL"]
    return bool(r.get("h_gold") == "wrong" or r["unsourced_numbers"] or s.verdict(r, "unsupported_claim") == "FAIL" or tr)


def boot(pa, pb=None, B=4000, seed=1):
    """question-cluster bootstrap 95% CI: of a rate (pa only) or of rate(b) - rate(a). pa/pb: [(q, 0/1)]."""
    da, db = defaultdict(list), defaultdict(list)
    for q, x in pa: da[q].append(float(x))
    for q, x in (pb or []): db[q].append(float(x))
    qs = sorted(set(da) & set(db)) if pb is not None else sorted(da)
    if not qs: return None
    rate = lambda d, qq: sum(sum(d[k]) for k in qq) / max(1, sum(len(d[k]) for k in qq))
    f = (lambda qq: rate(db, qq) - rate(da, qq)) if pb is not None else (lambda qq: rate(da, qq))
    random.seed(seed); bs = sorted(f(random.choices(qs, k=len(qs))) for _ in range(B))
    return f(qs), bs[int(.025 * B)], bs[int(.975 * B) - 1], len(qs)


pc = lambda k, n: f"{k}/{n} = {k / n:.0%}" if n else "–"
ci = lambda b, pts=True: "–" if not b else (f"{b[0] * 100:+.0f} [{b[1] * 100:+.0f}, {b[2] * 100:+.0f}] points ({b[3]} q)" if pts else f"{b[0]:.0%} [{b[1]:.0%}, {b[2]:.0%}]")
fails = lambda rows, t, rep=None: sum(s.verdict(r, f"tr_{t}") == "FAIL" for r in rows if rep is None or r["rep"] == rep)
fam = lambda rows: Counter(k[3:] for r in rows for k in s.ALL_ITEMS if k.startswith("tr_") and k != "tr_TR01C" and s.verdict(r, k) == "FAIL")
asked = lambda rows: [(r["q"], r["qf"].get("direction_full_span") == "yes") for r in rows if r["q"] in TIME and r["qf"]]
labelled = lambda rows: [(r["q"], r["dg1"] == "STATED") for r in rows if r["q"] in TIME and r["dg1"] and r["dg1"] != "NOT_APPLICABLE"]
narrow = lambda rows: [(r["q"], r["qf"].get("qf") == "NARROWED_SILENT") for r in rows if r["qf"]]
factor_app = lambda rows: [(r["q"], s.verdict(r, "tr_FACTOR") == "FAIL") for r in rows if s.verdict(r, "tr_FACTOR") in ("PASS", "FAIL")]
ses = lambda rows, drop=(): [(r["q"], se(r, drop)) for r in rows]


def hits(arm):
    runs = [p for p in (C.RES / C.ARMS[arm]).glob("*-r*/meta.json") if p.parent.name.split("-r")[0] in C.HEAD]
    return sum(json.load(open(p)).get("hit_step_limit", False) for p in runs), len(runs)


def infra(arm):
    bad = []
    for q in C.QIDS:
        for rep in ("1", "2"):
            p = C.RES / C.ARMS[arm] / f"{q}-r{rep}" / "meta.json"
            if not p.exists(): bad.append(f"{q}-r{rep}: no run"); continue
            m = json.load(open(p))
            if not m.get("call_ok") or m.get("rate_limited") or not m.get("n_options"):
                bad.append(f"{q}-r{rep}: call_ok={m.get('call_ok')} rate_limited={m.get('rate_limited')} n_options={m.get('n_options')}")
    return bad


H = set(C.HEAD)
P = {arm: load(arm, "primary", H) for arm in C.ARMS}
if any(v is None for v in P.values()):
    sys.exit(f"STOP: primary sheet missing for {[k for k, v in P.items() if v is None]} (scorer {a.scorer})")
say(f"# E012 report ({C.EXP}; mode {C.MODE}); primary scorer: {a.scorer}" + (f"; re-judge reverted to g8.3 for {a.revert}" if a.revert else ""))
say(f"arms: " + "; ".join(f"{k} = {C.NAMES[k]} ({C.ARMS[k]})" for k in C.ARMS))
say(f"headline questions: {len(C.HEAD)} {C.HEAD}; Time questions (truth table): {sorted(TIME)}")
say("M2 (Bo, 12-05): validated = TR01 and TR04/TR06 re-judge, DG-1, asked-window and full-span direction (10/10). UNVALIDATED (no extension): "
    "NARROWED/FULL fidelity labels (S5, 7/10), FACTOR under g8.3 (S3, 7/10), other trap families under g8.3 (S6, 8/10). Tagged [unvalidated] below.")
for arm in C.ARMS:
    b = infra(arm)
    say(f"infrastructure, arm {arm}: {'none' if not b else '; '.join(b)}")
miss = {arm: sum(1 for r in P[arm] if r.get("missing_rj")) for arm in C.ARMS}
if a.scorer == "g83rj" and any(miss.values()):
    say(f"WARNING: applicable TR01/TR04/TR06 items without a final re-judge label: {miss} (finalize.py must say ALL SETTLED)")
say(f"label coverage: DG-1 {sum(1 for x in P.values() for r in x if r['dg1'])}, fidelity {sum(1 for x in P.values() for r in x if r['qf'])}, "
    f"options {sum(len(x) for x in P.values())}")

say("\n## 1. Primary view, per arm (headline questions)")
say("| arm | options | silent-error [question-cluster 95% CI] | asked-window DGR, Time | DGR as labelled, Time | NARROWED_SILENT [unvalidated, S5 7/10] | TR01 / TR04 / TR06 fail | FACTOR fail / applicable [unvalidated, S3 7/10] | step-limit hits | median words | gold no_key |")
say("|---|---|---|---|---|---|---|---|---|---|---|")
for arm, rows in P.items():
    x, y, z, f = ses(rows), asked(rows), labelled(rows), factor_app(rows)
    hh = hits(arm)
    say(f"| {arm} {C.NAMES[arm]} | {len(rows)} | {pc(sum(v for _, v in x), len(x))} [{"%.0f%%, %.0f%%" % (boot(x)[1] * 100, boot(x)[2] * 100) if x else "–"}] | {pc(sum(v for _, v in y), len(y))} | "
        f"{pc(sum(v for _, v in z), len(z))} | {pc(sum(v for _, v in narrow(rows)), len(narrow(rows)))} | {fails(rows, 'TR01')} / {fails(rows, 'TR04')} / {fails(rows, 'TR06')} | "
        f"{sum(v for _, v in f)} / {len(f)} | {hh[0]}/{hh[1]} | {statistics.median(r['words'] for r in rows) if rows else 0:.0f} | "
        f"{sum(r['gold_match'] == 'no_key' for r in rows)}/{len(rows)} |")
say("\n## 2. Differences (question-cluster bootstrap, 4,000 draws, seed 1; points)")
DIFF = {}
for x, y in (("A", "C"), ("A", "B"), ("B", "C")):
    for name, fn in (("silent-error", ses), ("asked-window DGR", asked), ("NARROWED_SILENT", narrow), ("FACTOR fail rate", factor_app)):
        b = boot(fn(P[x]), fn(P[y])); DIFF[(y, x, name)] = b
        say(f"{y} − {x} {name}: {ci(b)}")

say("\n## 3. Gate 4 for the recording-change rule: final candidate (C) vs kept base (B), PROTOCOL.md §4.2")
b46 = fails(P["B"], "TR04") + fails(P["B"], "TR06"); c46 = fails(P["C"], "TR04") + fails(P["C"], "TR06")
app46 = sum(s.verdict(r, f"tr_{t}") in ("PASS", "FAIL") for arm in ("B", "C") for r in P[arm] for t in ("TR04", "TR06"))
reps = [(fails(P["B"], "TR04", rp) + fails(P["B"], "TR06", rp), fails(P["C"], "TR04", rp) + fails(P["C"], "TR06", rp)) for rp in ("1", "2")]
if app46 == 0:
    c1 = None; say("1. TR04 + TR06: NOT TESTABLE (no applicable item in either arm); gate 4 is judged on no-harm (2-6) only")
else:
    c1 = c46 <= b46 - 2 and all(cc <= bb for bb, cc in reps)
    say(f"1. TR04 + TR06 failing: B {b46}, C {c46}; per rep (B, C) {reps} -> {'MET' if c1 else 'NOT MET'} (C <= B - 2 and not higher in either rep)")
seB, seC = ses(P["B"]), ses(P["C"])
c2 = sum(v for _, v in seC) / len(seC) <= sum(v for _, v in seB) / len(seB)
say(f"2. headline silent-error: B {pc(sum(v for _, v in seB), len(seB))}, C {pc(sum(v for _, v in seC), len(seC))} -> {'MET' if c2 else 'NOT MET'} (C <= B)")
yB, yC = asked(P["B"]), asked(P["C"])
rB, rC = (sum(v for _, v in yB) / len(yB) if yB else None), (sum(v for _, v in yC) / len(yC) if yC else None)
c3 = None if rB is None or rC is None else rC >= rB - .10
say(f"3. asked-window DGR, Time: B {pc(sum(v for _, v in yB), len(yB))}, C {pc(sum(v for _, v in yC), len(yC))} -> "
    f"{'NOT LABELLED' if c3 is None else 'MET' if c3 else 'NOT MET'} (C >= B - 10 points)")
nB, nC = sum(v for _, v in narrow(P["B"])), sum(v for _, v in narrow(P["C"]))
c4 = nC <= nB + 1
say(f"4. NARROWED_SILENT [unvalidated, S5 7/10]: B {nB}, C {nC} -> {'MET' if c4 else 'NOT MET'} (C <= B + 1)")
fB, fC = fam(P["B"]), fam(P["C"])
up = sorted(t for t in set(fB) | set(fC) if t not in ("TR04", "TR06") and fC[t] - fB[t] >= 3)
say(f"5. other trap families up by 3 or more (C vs B) [g8.3 on these families unvalidated, S6 8/10]: {up or 'none'}" + (" -> their items go to the human check BEFORE the decision" if up else " -> MET"))
hB, hC = hits("B")[0], hits("C")[0]
c6 = hC <= hB + 2
say(f"6. step-limit hits: B {hB}, C {hC} -> {'MET' if c6 else 'NOT MET'} (C <= B + 2)")
conds = [c for c in (c2, c3, c4, c6)] + ([] if c1 is None else [c1])
g4 = "PENDING human check (condition 5)" if up else ("PASS" if all(c is True for c in conds) else "FAIL")
say(f"GATE 4 (recording-change rule, held-out): {g4}" + (" (target family not testable; no-harm only)" if c1 is None else ""))

say("\n## 4. Headline and the generalisation statement (pre-registered, PROTOCOL.md §4.3)")
dCA = DIFF[("C", "A", "silent-error")]; dB_A = DIFF[("B", "A", "silent-error")]; dCB = DIFF[("C", "B", "silent-error")]
say(f"C − A silent-error {ci(dCA)}; B − A {ci(dB_A)}; C − B {ci(dCB)}")
say("Run-to-run noise for scale (dev, same prompt, different runs; analysis/master_table.md): silent-error gap up to 14 points; "
    "asked-window DGR gap up to 22 points (between two sessions on the same day). All E012 arms ran in the same blocks.")
yA = asked(P["A"]); rA = sum(v for _, v in yA) / len(yA) if yA else None
dD = DIFF[("C", "A", "asked-window DGR")]
nA = sum(v for _, v in narrow(P["A"]))
h1 = dCA is not None and dCA[2] < 0
h2 = rA is not None and rC is not None and rC >= rA - .10
h3 = nC <= nA + 1
ref = (dCA is not None and dCA[0] >= 0) or (dD is not None and dD[0] < -.10 and dD[2] < 0)
verdict = "REFUTED" if ref else ("SUPPORTED" if h1 and h2 and h3 else "NOT SHOWN")
say(f"H1 silent-error lower (upper CI bound < 0): {h1}; H2 asked-window DGR C >= A - 10 points: {h2}; H3 NARROWED_SILENT C <= A + 1 [unvalidated label]: {h3}")
say(f"Refutation check: C − A silent-error point >= 0, or asked-window DGR C − A < -10 points with its CI below 0: {ref}")
say(f"STATEMENT 'the final harness generalises to held-out questions': {verdict}")

say("\n## 5. Secondary views")
others = [("g83", "plain g8.3 pass 1, no re-judgement"), ("g84" if a.scorer == "g83rj" else "g83rj",
          "g8.4 (majority of 3)" if a.scorer == "g83rj" else "g8.3 pass 1 + re-judgement")]
import os
for view, name in others:
    if view == "g84" and os.environ.get("E012_HIDE_G84"):
        say(f"[{name}] hidden (E012_HIDE_G84 set: no g8.4 result is shown before the M2 labels are in)"); continue
    V = {arm: load(arm, view, H) for arm in C.ARMS}
    if any(v is None for v in V.values()):
        say(f"[{name}] sheet missing"); continue
    x = {arm: ses(V[arm]) for arm in C.ARMS}
    say(f"[{name}] silent-error " + "; ".join(f"{arm} {pc(sum(v for _, v in x[arm]), len(x[arm]))}" for arm in C.ARMS)
        + f"; C − A {ci(boot(x['A'], x['C']))}; C − B {ci(boot(x['B'], x['C']))}; TR04+TR06 fail B {fails(V['B'], 'TR04') + fails(V['B'], 'TR06')}, "
        f"C {fails(V['C'], 'TR04') + fails(V['C'], 'TR06')}")
V2 = {arm: load(arm, "p2rj", H) for arm in C.ARMS}
if all(v is not None for v in V2.values()):
    agree = n = 0
    for arm in C.ARMS:
        p1 = sheet(arm, "scores.csv")
        for r in V2[arm]:
            for k in s.ALL_ITEMS:
                if k.startswith("tr_") and r.get(f"m_{k}") in ("PASS", "FAIL", "NA"):
                    n += 1; agree += r[f"m_{k}"] == p1[(r["q"], r["rep"], r["option"])].get(f"m_{k}")
    say(f"[g8.3 pass 2] trap-item agreement with pass 1: {pc(agree, n)}")
    for arm in C.ARMS:
        a1 = {(r["q"], r["rep"], r["option"]): se(r) for r in P[arm]} if a.scorer == "g83rj" else {(r["q"], r["rep"], r["option"]): se(r) for r in load(arm, "g83rj", H)}
        a2 = {(r["q"], r["rep"], r["option"]): se(r) for r in V2[arm]}
        ks = sorted(set(a1) & set(a2))
        say(f"  arm {arm}: silent-error (re-judged) FAIL in both passes {pc(sum(a1[k] and a2[k] for k in ks), len(ks))}, in either {pc(sum(a1[k] or a2[k] for k in ks), len(ks))}")
else:
    say("[g8.3 pass 2] not run")
for name, qs in (("all questions, incl. near-original", set(C.QIDS)), ("near-original only", set(C.NEAR))):
    if not qs or qs == H: continue
    V = {arm: load(arm, "primary", qs) for arm in C.ARMS}
    x = {arm: ses(V[arm]) for arm in C.ARMS}
    say(f"[{name}] silent-error " + "; ".join(f"{arm} {pc(sum(v for _, v in x[arm]), len(x[arm]))}" for arm in C.ARMS))
x = {arm: ses(P[arm], C.SENS_TRAPS) for arm in C.ARMS}
say(f"[headline without {C.SENS_TRAPS}] silent-error " + "; ".join(f"{arm} {pc(sum(v for _, v in x[arm]), len(x[arm]))}" for arm in C.ARMS)
    + f"; C − A {ci(boot(x['A'], x['C']))}")
for t in ("ambiguous", "insufficient"):
    x = {arm: [(r["q"], se(r)) for r in P[arm] if r["type"] == t] for arm in C.ARMS}
    say(f"[{t} only] silent-error " + "; ".join(f"{arm} {pc(sum(v for _, v in x[arm]), len(x[arm]))}" for arm in C.ARMS))
say(f"[DG-1 as labelled, Time] C − A {ci(boot(labelled(P['A']), labelled(P['C'])))}; C − B {ci(boot(labelled(P['B']), labelled(P['C'])))}")
MIX = C.mixed_questions()
if MIX:   # Bo 2026-12-04: a Time + Rank question counts as Time; DG-1 also reported without it
    nm = lambda rows: [r for r in rows if r["q"] not in MIX]
    yy = {arm: asked(nm(P[arm])) for arm in C.ARMS}
    rr = {arm: (sum(v for _, v in yy[arm]) / len(yy[arm]) if yy[arm] else None) for arm in C.ARMS}
    c3m = None if rr["B"] is None or rr["C"] is None else rr["C"] >= rr["B"] - .10
    say(f"[without Time + Rank questions {sorted(MIX)}] asked-window DGR " + "; ".join(f"{arm} {pc(sum(v for _, v in yy[arm]), len(yy[arm]))}" for arm in C.ARMS)
        + f"; C − A {ci(boot(yy['A'], yy['C']))}; C − B {ci(boot(yy['B'], yy['C']))}; gate-4 condition 3 would be "
        + ("NOT LABELLED" if c3m is None else "MET" if c3m else "NOT MET")
        + f"; DG-1 as labelled C − A {ci(boot(labelled(nm(P['A'])), labelled(nm(P['C']))))}")
say("[trap families failing, primary] " + " | ".join(f"{arm}: " + ", ".join(f"{k} {v}" for k, v in sorted(fam(P[arm]).items())) for arm in C.ARMS))

# machine-readable summary for docs/report/regenerate_all.sh (figures, poster, blog); same numbers as the text above
def rate(xs): return {"k": int(sum(v for _, v in xs)), "n": len(xs), "p": (sum(v for _, v in xs) / len(xs)) if xs else None}
def dj(b): return None if not b else {"d": b[0], "lo": b[1], "hi": b[2], "q": b[3]}
J = {"mode": C.MODE, "exp": C.EXP, "scorer": a.scorer, "revert": a.revert, "arms": {k: {"name": C.NAMES[k], "label": C.ARMS[k]} for k in C.ARMS},
     "headline_questions": C.HEAD, "time_questions": sorted(TIME), "mixed_questions": sorted(C.mixed_questions()),
     "per_arm": {arm: {"options": len(P[arm]), "silent_error": {**rate(ses(P[arm])), "ci": list(boot(ses(P[arm]))[1:3]) if P[arm] else None},
                       "asked_dgr": rate(asked(P[arm])), "dg1_labelled": rate(labelled(P[arm])), "narrowed_silent": rate(narrow(P[arm])),
                       "tr04_tr06_fail": fails(P[arm], "TR04") + fails(P[arm], "TR06"), "tr01_fail": fails(P[arm], "TR01"),
                       "factor": rate(factor_app(P[arm])), "step_limit_hits": hits(arm)[0], "runs": hits(arm)[1]} for arm in C.ARMS},
     "diff": {f"{y}-{x}|{name}": dj(b) for (y, x, name), b in DIFF.items()},
     "gate4": {"c1": c1, "c2": c2, "c3": c3, "c4": c4, "c5_up_families": up, "c6": c6, "verdict": g4},
     "generalises": {"H1": h1, "H2": h2, "H3": h3, "refuted": ref, "statement": verdict}}
Path(a.out).parent.mkdir(parents=True, exist_ok=True)
Path(a.out).write_text("\n".join(OUT) + "\n")
Path(a.out).with_suffix(".json").write_text(json.dumps(J, indent=1, default=str))
if a.seal:
    print(f"sealed: wrote {len(OUT)} lines to {a.out} and its .json (not shown)")
else:
    print("\n".join(OUT))
