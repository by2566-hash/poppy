"""Master numbers table (docs/prompts/e012-prep-and-writing-prompt.md, part 2). Zero API calls. Dev data only.
One consistent view for every E011 arm, from D v2 to round 4:
  PRIMARY silent-error = headline questions, g8.3 single pass (scores.csv), with TR01, TR04 and TR06 replaced by the blind
  re-judgement label wherever one exists (tr01-rejudge, localise/tr0406-earlier, round2-4); TR01C never counts (headline.se).
  Round-4 field arm: scores_dc.csv (field visible, its pre-registered primary view); every other arm: scores.csv.
  g8.4 column stays empty until m2-human-check/validate.py has run (no g8.4 sheet is opened here).
Two tables: each arm on its own headline questions, and every arm on the 7 questions of rounds 2-4 (the common set).
Noise rows: the same prompt in different runs (other day, or another session the same day).
usage: ~/.poppy/venv/bin/python experiments/E011-generalisation/analysis/master_table.py  (writes analysis/master_table.md)"""
import csv, json, math, random, re, statistics, sys
from collections import defaultdict
from pathlib import Path
E = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(E.parents[1] / "scripts")); sys.path.insert(0, str(E))
import score_runs as s, headline
from headline import HEAD

L = lambda x: f"D-v2-{x}kfree-openai-gpt-6-luna-"
# (outward name, label, date, kind); outward names only (no internal arm letters)
ARMS = [
    ("D v2", L("") + "1203", "12-03", "dev (E011 run as held-out for v4 on 12-03)"),
    ("v4", L("plan4-ACB-") + "1119", "11-19", "dev (E011 first v4 run)"),
    ("v4", L("plan4-ACB-") + "1203", "12-03", "dev (E011 run as held-out for v4 on 12-03)"),
    ("v3", L("plan2-") + "1203abl", "12-03", "dev (ablation)"),
    ("v4", L("plan4-ACB-") + "1203abl", "12-03", "dev (ablation)"),
    ("v4 − check before the filter", L("plan4-AB-") + "1203abl", "12-03", "dev (ablation)"),
    ("v4 − denominator caution", L("plan4-AC-") + "1203abl", "12-03", "dev (ablation)"),
    ("v4 − conclusion guard (kept base)", L("plan4-CB-") + "1203abl", "12-03", "dev (ablation)"),
    ("kept base", L("plan4-CB-") + "1204r2", "12-04", "dev (round 2)"),
    ("kept base + recording-change rule, round-2 wording", L("plan5-CBT-") + "1204r2", "12-04", "dev (round 2)"),
    ("kept base", L("plan4-CB-") + "1204r3", "12-04", "dev (round 3)"),
    ("round-3 candidate (asked-window wording)", L("plan5-CBTW-") + "1204r3", "12-04", "dev (round 3)"),
    ("round-3 candidate", L("plan5-CBTW-") + "1204r4", "12-04", "dev (round 4)"),
    ("round-3 candidate + required caveat field", L("plan6-CBTWdc-") + "1204r4", "12-04", "dev (round 4)"),
]
NOISE = [("v4", [L("plan4-ACB-") + x for x in ("1119", "1203", "1203abl")]),
         ("kept base", [L("plan4-CB-") + x for x in ("1203abl", "1204r2", "1204r3")]),
         ("round-3 candidate", [L("plan5-CBTW-") + x for x in ("1204r3", "1204r4")])]
COMMON = ["TA03", "TA04", "TA05", "TA14", "TA16", "TI01", "TI03"]
TIME = {ln.split("|")[1].strip() for ln in open(E / "metric-dg1/e011/TRUTH_TABLE.md") if re.match(r"\| T[AI]\d\d \| Time", ln)}
REC = ("TR01", "TR04", "TR06")

# ---- blind re-judgement labels (TR01, TR04, TR06), keyed (label, run, option, trap)
rj = {}
def add(keyf, finf, default_trap=None):
    fin = json.load(open(E / finf))
    for k in json.load(open(E / keyf)):
        if k["item_id"] in fin: rj[(k["label"], k["run"], str(k["option"]), k.get("trap") or default_trap)] = fin[k["item_id"]]
add("tr01-rejudge/unblind/key.json", "tr01-rejudge/final_labels.json", "TR01")
add("localise/tr0406-earlier/unblind/key.json", "localise/tr0406-earlier/final_labels.json")
for rnd in ("round2", "round3", "round4"):
    add(f"{rnd}/unblind/key_tr01.json", f"{rnd}/final_tr01.json", "TR01")
    add(f"{rnd}/unblind/key_tr0406.json", f"{rnd}/final_tr0406.json")

# ---- DG-1 as labelled (answer label) and question fidelity (asked window, narrowing)
dg = {}
E011ARM = {"Dv2": L("") + "1203", "v4": L("plan4-ACB-") + "1203", "v4a": L("plan4-ACB-") + "1119"}
ABLARM = {"v3": "plan2-", "v4": "plan4-ACB-", "v4-guard": "plan4-CB-", "v4-filtercheck": "plan4-AB-", "v4-denominator": "plan4-AC-"}
fin = json.load(open(E / "metric-dg1/e011/final_labels.json"))
for k in json.load(open(E / "metric-dg1/e011/unblind/key.json")):
    if k["item_id"] in fin: dg[(E011ARM[k["arm"]], k["run"], str(k["option"]))] = fin[k["item_id"]]
fin = json.load(open(E / "metric-dg1/e011-abl/final_labels.json"))
for k in json.load(open(E / "metric-dg1/e011-abl/unblind/key.json")):
    if k["item_id"] in fin: dg[(L(ABLARM[k["arm"]]) + "1203abl", k["run"], str(k["option"]))] = fin[k["item_id"]]
for rnd in ("round2", "round3", "round4"):
    fin = json.load(open(E / rnd / "final_dg1.json"))
    for k in json.load(open(E / rnd / "unblind/key_dg1.json")):
        if k["item_id"] in fin: dg[(k["label"], k["run"], str(k["option"]))] = fin[k["item_id"]]
qf = {}
for r in ("r2", "r3", "r4"):
    fin = json.load(open(E / f"metric-fidelity/final_{r}.json"))
    for k in json.load(open(E / f"metric-fidelity/unblind/key_{r}.json")):
        if k["item_id"] in fin: qf[(k["label"], k["run"], str(k["option"]))] = fin[k["item_id"]]


def rows_of(label, qs):
    sheet = "scores_dc.csv" if "CBTWdc" in label else "scores.csv"
    out = []
    for r in csv.DictReader(open(E / "results" / label / sheet)):
        if r["q"] not in qs: continue
        run, o = f"{r['q']}-r{r['rep']}", str(r["option"])
        r["run"], r["n_rj"], r["n_app"] = run, 0, 0
        for t in REC:
            if s.verdict(r, f"tr_{t}") in ("PASS", "FAIL"):
                r["n_app"] += 1
                if (label, run, o, t) in rj: r["n_rj"] += 1
            if (label, run, o, t) in rj: r[f"h_tr_{t}"] = rj[(label, run, o, t)]
        r["dg1"], r["qf"] = dg.get((label, run, o)), qf.get((label, run, o))
        m = json.load(open(E / "results" / label / run / "meta.json"))
        op = next((x for x in m["options"] if str(x["id"]) == o), {})
        r["words"] = len(f"{op.get('answer') or ''} {op.get('interpretation') or ''}".split())
        out.append(r)
    return out


def boot(pairs, B=4000, seed=1):
    """pairs: [(q, 0/1)] -> (k, n, rate, lo, hi) with a question-cluster bootstrap 95% CI."""
    d = defaultdict(list)
    for q, x in pairs: d[q].append(float(x))
    qs = sorted(d); k, n = int(sum(sum(v) for v in d.values())), sum(len(v) for v in d.values())
    if not n: return None
    random.seed(seed); bs = []
    for _ in range(B):
        sm = random.choices(qs, k=len(qs)); nn = sum(len(d[q]) for q in sm)
        bs.append(sum(sum(d[q]) for q in sm) / nn)
    bs.sort()
    return k, n, k / n, bs[int(.025 * B)], bs[int(.975 * B) - 1]


def bdiff(a, b, B=4000, seed=1):
    da, db = defaultdict(list), defaultdict(list)
    for q, x in a: da[q].append(float(x))
    for q, x in b: db[q].append(float(x))
    qs = sorted(set(da) & set(db)); rate = lambda d, qq: sum(sum(d[k]) for k in qq) / max(1, sum(len(d[k]) for k in qq))
    random.seed(seed); ds = sorted(rate(db, sm) - rate(da, sm) for sm in (random.choices(qs, k=len(qs)) for _ in range(B)))
    return rate(db, qs) - rate(da, qs), ds[int(.025 * B)], ds[int(.975 * B) - 1]


fmt = lambda b: "–" if not b else f"{b[0]}/{b[1]} = {b[2]:.0%} [{b[3]:.0%}, {b[4]:.0%}]"
pct = lambda k, n: "–" if not n else f"{k}/{n} = {k / n:.0%}"
fails = lambda rows, t: sum(s.verdict(r, f"tr_{t}") == "FAIL" for r in rows)


def measures(label, qs):
    rows = rows_of(label, qs)
    se = boot([(r["q"], headline.se(r, "all")) for r in rows])
    se83 = sum(headline.se({k: v for k, v in r.items() if not k.startswith("h_tr_")}, "all") for r in rows)
    tq = [r for r in rows if r["q"] in TIME]
    asked = [r for r in tq if r["qf"]]
    lab = [r for r in tq if r["dg1"] and r["dg1"] != "NOT_APPLICABLE"]
    fq = [r for r in rows if r["qf"]]
    runs = {(r["q"], r["rep"]) for r in rows}
    hits = sum(json.load(open(E / "results" / label / f"{q}-r{rep}" / "meta.json")).get("hit_step_limit", False) for q, rep in runs)
    return {"rows": rows, "n": len(rows), "runs": len(runs), "reps": len({r["rep"] for r in rows}), "nq": len({r["q"] for r in rows}),
            "se": se, "se83": pct(se83, len(rows)),
            "asked": pct(sum(r["qf"].get("direction_full_span") == "yes" for r in asked), len(asked)) if asked else "not labelled",
            "dglab": pct(sum(r["dg1"] == "STATED" for r in lab), len(lab)) if lab else "not labelled",
            "narrow": pct(sum(r["qf"].get("qf") == "NARROWED_SILENT" for r in fq), len(fq)) if fq else "not labelled",
            "tr": {t: fails(rows, t) for t in REC + ("FACTOR",)}, "hits": f"{hits}/{len(runs)}",
            "words": statistics.median(r["words"] for r in rows) if rows else 0,
            "cov": f"{sum(r['n_rj'] for r in rows)}/{sum(r['n_app'] for r in rows)}"}


def table(title, qs_of):
    out = [f"## {title}", "",
           "| arm | set · date · reps | n options (runs, questions) | **silent-error, primary** [question-cluster 95% CI] | g8.4 silent-error | silent-error, plain g8.3 | asked-window DGR, Time | DGR as labelled, Time | NARROWED_SILENT | TR01 / TR04 / TR06 fail (re-judged) | FACTOR fail (g8.3) | step-limit hits / runs | median words (answer + interpretation) | re-judged / applicable rec.-change items |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, label, date, kind in ARMS:
        m = measures(label, qs_of(label))
        out.append(f"| {name} | {kind} · {date} · {m['reps']} | {m['n']} ({m['runs']}, {m['nq']}) | {fmt(m['se'])} | pending M2 | {m['se83']} | {m['asked']} | {m['dglab']} | "
                   f"{m['narrow']} | {m['tr']['TR01']} / {m['tr']['TR04']} / {m['tr']['TR06']} | {m['tr']['FACTOR']} | {m['hits']} | {m['words']:.0f} | {m['cov']} |")
    return out


def noise():
    out = ["## Run-to-run noise: the same prompt in different runs", "",
           "Three of the five pairs ran on the same day in different sessions (1203 → 1203abl, 1204r2 → 1204r3, 1204r3 → 1204r4); two span days (1119 → 1203, 1203abl → 1204r2). So this is session-to-session noise, not only day-to-day.", "",
           "Each pair is compared on the questions both runs share: 21 headline questions when both are E011 full or ablation runs, else the 7 common questions.", "",
           "| prompt | runs compared | questions | silent-error, primary: later − earlier [95% CI] | asked-window DGR, Time | DGR as labelled, Time | TR04 + TR06 fail (re-judged) / options |",
           "|---|---|---|---|---|---|---|"]
    gaps = []
    for name, labs in NOISE:
        for a, b in zip(labs, labs[1:]):
            qs = set(HEAD) if not any("1204" in x for x in (a, b)) else set(COMMON)
            ra, rb = rows_of(a, qs), rows_of(b, qs)
            d, lo, hi = bdiff([(r["q"], headline.se(r, "all")) for r in ra], [(r["q"], headline.se(r, "all")) for r in rb])
            gaps.append(("silent-error", abs(d)))
            cells = []
            for key, fn in (("asked", lambda r: r["qf"] and r["qf"].get("direction_full_span") == "yes"),
                            ("lab", lambda r: r["dg1"] == "STATED")):
                ok = lambda r: (r["qf"] if key == "asked" else (r["dg1"] and r["dg1"] != "NOT_APPLICABLE"))
                xa, xb = [r for r in ra if r["q"] in TIME and ok(r)], [r for r in rb if r["q"] in TIME and ok(r)]
                if xa and xb:
                    pa, pb = sum(map(fn, xa)) / len(xa), sum(map(fn, xb)) / len(xb); gaps.append((key, abs(pb - pa)))
                    cells.append(f"{pct(sum(map(fn, xa)), len(xa))} → {pct(sum(map(fn, xb)), len(xb))} ({pb - pa:+.0%})")
                else:
                    cells.append("not labelled in both")
            tag = lambda x: x.split("luna-")[1]
            out.append(f"| {name} | {tag(a)} → {tag(b)} | {len(qs)} | {d:+.0%} [{lo:+.0%}, {hi:+.0%}] | {cells[0]} | {cells[1]} | "
                       f"{fails(ra, 'TR04') + fails(ra, 'TR06')}/{len(ra)} → {fails(rb, 'TR04') + fails(rb, 'TR06')}/{len(rb)} |")
    for k, nm in (("silent-error", "silent-error"), ("asked", "asked-window DGR"), ("lab", "DGR as labelled")):
        g = [x for kk, x in gaps if kk == k]
        if g: out.append(f"\n- **{nm}**: largest same-prompt gap {max(g):.0%}, median {statistics.median(g):.0%} over {len(g)} pairs. [obs]")
    return out


def heldout():
    """C. Held-out rows, from experiments/E012-heldout/report.json (pipeline/report.py, E012's pre-registered primary view)."""
    import os
    p = Path(os.environ.get("E012_JSON") or E.parent / "E012-heldout" / "report.json")
    if not p.exists():
        return ["## C. Held-out: E012", "", "Not run yet. Filled by `docs/report/regenerate_all.sh` from `experiments/E012-heldout/report.json`."]
    J = json.loads(p.read_text())
    if J.get("mode") != "e012" and not os.environ.get("E012_ALLOW_DRYRUN"):
        return ["## C. Held-out: E012", "", f"`{p}` is a {J.get('mode')} report; not shown."]
    f = lambda r: "–" if not r or not r["n"] else f"{r['k']}/{r['n']} = {r['k'] / r['n']:.0%}"
    out = [f"## C. Held-out: E012 ({J['mode']}; primary scorer {J['scorer']}; {len(J['headline_questions'])} headline questions × 2 reps, same blocks)", "",
           "| arm | set | options | **silent-error, E012 primary** [95% CI] | asked-window DGR, Time | DGR as labelled, Time | NARROWED_SILENT | TR01 fail | TR04 + TR06 fail | FACTOR fail / applicable | step-limit hits / runs |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for k, r in J["per_arm"].items():
        se = r["silent_error"]; c = se.get("ci") or [None, None]
        out.append(f"| {k}: {J['arms'][k]['name']} | held-out | {r['options']} | {f(se)} [{c[0]:.0%}, {c[1]:.0%}] | {f(r['asked_dgr'])} | {f(r['dg1_labelled'])} | "
                   f"{f(r['narrowed_silent'])} | {r['tr01_fail']} | {r['tr04_tr06_fail']} | {f(r['factor'])} | {r['step_limit_hits']}/{r['runs']} |")
    d = J["diff"]; pt = lambda b: "–" if not b else f"{b['d'] * 100:+.0f} [{b['lo'] * 100:+.0f}, {b['hi'] * 100:+.0f}]"
    out += ["", f"- C − A silent-error {pt(d.get('C-A|silent-error'))} points; C − B {pt(d.get('C-B|silent-error'))}; B − A {pt(d.get('B-A|silent-error'))}. "
            f"Asked-window DGR C − A {pt(d.get('C-A|asked-window DGR'))}; C − B {pt(d.get('C-B|asked-window DGR'))}. [obs]",
            f"- Gate 4 (recording-change rule): **{J['gate4']['verdict']}**. Statement 'the final harness generalises': **{J['generalises']['statement']}** "
            f"(pre-registered rules, `E012-heldout/PREREG.md`). [obs]"]
    return out


if __name__ == "__main__":
    md = ["# Master numbers table (dev only; generated by `analysis/master_table.py`, zero API calls)", "",
          "**Primary view** (the E012 primary view on its g8.3 branch): headline questions (E011: 21; rounds 2–4: 7). Silent-error = "
          "g8.3 single pass, with TR01, TR04 and TR06 replaced by the blind re-judgement label wherever one exists; TR01C never counts. "
          "Round-4 field arm: field visible (`scores_dc.csv`), its pre-registered primary view. **g8.4** stays empty until "
          "`m2-human-check/validate.py` has run.",
          "",
          "- **asked-window DGR** = question-fidelity `direction_full_span` = yes, over Time options (labelled for rounds 2–4 only). "
          "**DGR as labelled** = DG-1 `STATED` / (STATED + VALUES_ONLY + WITHHELD) on Time questions. Time questions = CC kind Time in "
          f"`metric-dg1/e011/TRUTH_TABLE.md`: {', '.join(sorted(TIME & set(HEAD)))}.",
          "- **NARROWED_SILENT** from question fidelity (rounds 2–4 only). Step-limit hits count runs. Length = median words of answer + interpretation "
          "(the round-4 field adds a median of 327 words on top, not counted here).",
          "- Every row is **dev** data. E011 was the held-out set for v4 on 12-03, before it became development data. Held-out rows come from E012 only. [obs]",
          "- CIs: question-cluster bootstrap, 4,000 draws, seed 1. Rows run in the same blocks are comparable; rows from different runs (another day or another session) differ by run-to-run noise (noise table).",
          ""]
    md += table("A. Each arm on its own headline questions", lambda lab: set(HEAD))
    md += ["", "Rows with 21 questions and rows with 7 questions are not comparable in this table; use table B.", ""]
    md += table("B. Every arm on the 7 common questions (" + ", ".join(COMMON) + ")", lambda lab: set(COMMON))
    md += [""] + noise() + [""] + heldout() + ["", "E010 arms (pilot questions, earlier scorer versions) are not in this table: different questions and scorer. Their numbers stay in `experiments/E010-loop/SUMMARY.md`."]
    (E / "analysis" / "master_table.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
