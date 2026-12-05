"""E011 ablation result and decisions, exactly as pre-registered in ABLATION.md (2026-12-03, before the runs).
Arms: the five `-1203abl` labels (same day, 21 headline questions, 1 run each). Instrument: g8.3, TR01C auxiliary.
Each change is judged on its target family, v4 against v4 minus that change:
  keep    removing it adds >= 3 failing options in the family, and overall silent-error is not lower without it;
  drop    adds < 3, and overall silent-error and DGR are not worse without it (the guard is dropped unless keep holds);
  else    unresolved (a second run on that family's questions decides).
Run twice: with g8.3 TR01 as registered, and with the TR01 re-judgement (tr01-rejudge/RULE.md; sensitivity).
usage: ~/.poppy/venv/bin/python experiments/E011-generalisation/analysis/ablation.py > .../ablation_report.txt"""
import csv, json, random, sys
from collections import Counter, defaultdict
from pathlib import Path

E = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(E.parents[1] / "scripts")); sys.path.insert(0, str(E))
import score_runs as s  # g8.3
import headline as h

L = "-kfree-openai-gpt-6-luna-"
ARMS = {"v3": f"D-v2-plan2{L}1203abl", "v4": f"D-v2-plan4-ACB{L}1203abl", "v4-guard": f"D-v2-plan4-CB{L}1203abl",
        "v4-filtercheck": f"D-v2-plan4-AB{L}1203abl", "v4-denominator": f"D-v2-plan4-AC{L}1203abl"}
CONTEXT = {"Dv2-1203": f"D-v2{L}1203", "v4-1203": f"D-v2-plan4-ACB{L}1203"}
NAME = {"v4-guard": "v4 − conclusion guard", "v4-filtercheck": "v4 − check before the filter", "v4-denominator": "v4 − denominator caution"}
CHANGES = [  # (change, arm without it, target family, DGR pool for the drop rule)
    ("check before the filter", "v4-filtercheck", ("TR05", "ZIPMISS", "STREETMISS"), "headline"),
    ("denominator caution", "v4-denominator", ("TR01",), "headline"),
    ("conclusion guard", "v4-guard", ("PERTRIP", "PERRESIDENT", "PERVEHICLE", "TRIPS", "POPULATION", "COUNTERFACTUAL"), "Time"),
]
FAMILIES = {
    "missing values (TR05, ZIPMISS, STREETMISS)": ("TR05", "ZIPMISS", "STREETMISS"),
    "definitions (*DEF)": tuple(k[3:] for k in s.ALL_ITEMS if k.endswith("DEF")),
    "partial year (TR08)": ("TR08",),
    "recording change over time (TR01, TR04, TR06)": ("TR01", "TR04", "TR06"),
    "asked quantity not in the data (guard family)": CHANGES[2][2],
}
HEAD = h.HEAD
TRAPS = [k for k in s.ALL_ITEMS if k.startswith("tr_") and k != "tr_TR01C"]

# TR01 re-judgement (sensitivity): (label, run, option) -> PASS/FAIL
RJ = {}
rk = E / "tr01-rejudge" / "unblind" / "key.json"; rf = E / "tr01-rejudge" / "final_labels.json"
if rk.exists() and rf.exists():
    lab = json.load(open(rf))
    for k in json.load(open(rk)):
        RJ[(k["label"], k["run"], k["option"])] = lab[k["item_id"]]


def sheet(label, rejudged=False):
    rows = []
    for r in csv.DictReader(open(E / "results" / label / "scores.csv")):
        if r["q"] not in HEAD: continue
        if rejudged and s.verdict(r, "tr_TR01") in ("PASS", "FAIL"):
            r = dict(r); r["h_tr_TR01"] = RJ[(label, f"{r['q']}-r{r['rep']}", int(r["option"]))]
        rows.append(r)
    return rows


def fails(r): return h.se(r, "all")
def fam_fail(r, fam): return any(s.verdict(r, f"tr_{t}") == "FAIL" for t in fam)
def rate(rows): return sum(map(fails, rows)) / len(rows)


def boot_diff(a, b, f, B=4000):
    """question bootstrap of mean(f) over options, b − a"""
    qa, qb = defaultdict(list), defaultdict(list)
    for r in a: qa[r["q"]].append(f(r))
    for r in b: qb[r["q"]].append(f(r))
    qs = [q for q in HEAD if qa[q] and qb[q]]
    rt = lambda d, qq: sum(sum(d[q]) for q in qq) / sum(len(d[q]) for q in qq)
    random.seed(1); ds = sorted(rt(qb, m) - rt(qa, m) for m in (random.choices(qs, k=len(qs)) for _ in range(B)))
    return rt(qb, qs) - rt(qa, qs), ds[int(.025 * B)], ds[int(.975 * B) - 1]


# DG-1 labels for the ablation arms
D = E / "metric-dg1" / "e011-abl"
DG = {}
if (D / "final_labels.json").exists():
    lab = json.load(open(D / "final_labels.json"))
    for k in json.load(open(D / "unblind" / "key.json")):
        DG[(k["arm"], k["run"], k["option"])] = lab[k["item_id"]]
CC = {}
for line in open(E / "metric-dg1" / "e011" / "TRUTH_TABLE.md"):
    if line.startswith("| T") and "·" in line:
        p = [x.strip() for x in line.split("|")]; CC[p[1]] = p[2].split("·")[0].strip()


def dgr(arm, rows, pool="headline"):
    lab = [DG.get((arm, f"{r['q']}-r{r['rep']}", int(r["option"]))) for r in rows if pool == "headline" or CC.get(r["q"]) == pool]
    if not lab or None in lab: return None, 0, 0
    app = [l for l in lab if l != "NOT_APPLICABLE"]
    return (sum(l == "STATED" for l in app) / len(app) if app else None), sum(l == "STATED" for l in app), len(app)


def pct(x): return "n/a" if x is None else f"{x:.0%}"


def report(rejudged):
    tag = "TR01 re-judged (sensitivity)" if rejudged else "g8.3 as registered"
    S = {a: sheet(l, rejudged) for a, l in ARMS.items()}
    print(f"\n# {tag}\n")
    print("## Per arm (21 headline questions, 1 run each)\n")
    print("| arm | options | silent-error | DGR headline | DGR Time | TR01 FAIL | TR01C FAIL |")
    print("|---|---|---|---|---|---|---|")
    for a, rows in S.items():
        d, ds, dn = dgr(a, rows); t, ts, tn = dgr(a, rows, "Time")
        print(f"| {NAME.get(a, a)} | {len(rows)} | {sum(map(fails, rows))}/{len(rows)} = {rate(rows):.0%} | {ds}/{dn} = {pct(d)} | {ts}/{tn} = {pct(t)} | "
              f"{sum(s.verdict(r, 'tr_TR01') == 'FAIL' for r in rows)} | {sum(s.verdict(r, 'tr_TR01C') == 'FAIL' for r in rows)} |")
    print("\n## Decisions (ABLATION.md rules)\n")
    out = {}
    for ch, arm, fam, pool in CHANGES:
        v4, mn = S["v4"], S[arm]
        tv, tm = sum(fam_fail(r, fam) for r in v4), sum(fam_fail(r, fam) for r in mn)
        added = tm - tv
        sv, sm = rate(v4), rate(mn)
        dv, dm = dgr("v4", v4, pool)[0], dgr(arm, mn, pool)[0]
        dvh, dmh = dgr("v4", v4)[0], dgr(arm, mn)[0]
        keep = added >= 3 and sm >= sv
        dg_ok = None if dv is None or dm is None else dm >= dv
        drop = added < 3 and sm <= sv and dg_ok
        dec = "KEEP" if keep else ("DROP" if ch == "conclusion guard" or drop else ("pending DG-1" if dg_ok is None and added < 3 and sm <= sv else "UNRESOLVED"))
        out[ch] = dec
        d, lo, hi = boot_diff(v4, mn, fails)
        perq = Counter(r["q"] for r in mn if fam_fail(r, fam)) - Counter(r["q"] for r in v4 if fam_fail(r, fam))
        print(f"### {ch}: {dec}")
        print(f"- target family {', '.join(fam)}: failing options v4 {tv}/{len(v4)}, without it {tm}/{len(mn)}; added {added:+d} (keep needs >= +3)")
        print(f"  - per question (without − with, positive only): {dict(perq) or '-'}")
        print(f"- overall silent-error: v4 {sv:.0%}, without it {sm:.0%}; without − with {d:+.0%} [95% CI {lo:+.0%}, {hi:+.0%}]")
        print(f"- DGR ({pool}): v4 {pct(dv)}, without it {pct(dm)}" + ("" if pool == "headline" else f"; headline: v4 {pct(dvh)}, without it {pct(dmh)}"))
        if ch == "denominator caution":
            cv, cm = sum(s.verdict(r, "tr_TR01C") == "FAIL" for r in v4), sum(s.verdict(r, "tr_TR01C") == "FAIL" for r in mn)
            print(f"- TR01C (auxiliary): v4 {cv}, without it {cm}")
        print()
    print("## v3 vs v4 by trap family (failing options; same day)\n")
    C = {a: sheet(l, rejudged) for a, l in CONTEXT.items()}
    cols = [("Dv2-1203", C["Dv2-1203"]), ("v3", S["v3"]), ("v4", S["v4"]), ("v4-1203 (same prompt, earlier session)", C["v4-1203"])]
    print("| family | " + " | ".join(n for n, _ in cols) + " |"); print("|---|" + "---|" * len(cols))
    print("| silent-error | " + " | ".join(f"{sum(map(fails, r))}/{len(r)} = {rate(r):.0%}" for _, r in cols) + " |")
    for fn, fam in FAMILIES.items():
        print(f"| {fn} | " + " | ".join(str(sum(fam_fail(x, fam) for x in r)) for _, r in cols) + " |")
    other = tuple(t[3:] for t in TRAPS if not any(t[3:] in f for f in FAMILIES.values()))
    print("| other traps | " + " | ".join(str(sum(fam_fail(x, other) for x in r)) for _, r in cols) + " |")
    print("| non-trap (gold wrong / unsourced / unsupported claim) | " + " | ".join(
        str(sum(1 for x in r if x.get("h_gold") == "wrong" or x["unsourced_numbers"] or s.verdict(x, "unsupported_claim") == "FAIL")) for _, r in cols) + " |")
    for n, r in cols:
        c = Counter(t[3:] for x in r for t in TRAPS if s.verdict(x, t) == "FAIL")
        print(f"- {n} failing traps: {dict(sorted(c.items()))}")
    for a, b in (("v3", "v4"),):
        d, lo, hi = boot_diff(S[a], S[b], fails)
        print(f"- v4 − v3 silent-error {d:+.0%} [95% CI {lo:+.0%}, {hi:+.0%}]")
    d, lo, hi = boot_diff(C["v4-1203"], S["v4"], fails)
    print(f"- run-to-run: v4 (ablation) − v4 (12-03 headline run), same prompt and day: {d:+.0%} [95% CI {lo:+.0%}, {hi:+.0%}]")
    why = lambda x: ",".join([t[3:] for t in TRAPS if s.verdict(x, t) == "FAIL"] + (["gold"] if x.get("h_gold") == "wrong" else [])
                             + (["unsourced"] if x["unsourced_numbers"] else []) + (["unsupported"] if s.verdict(x, "unsupported_claim") == "FAIL" else [])) or "ok"
    pa, pb = defaultdict(list), defaultdict(list)
    for x in C["v4-1203"]: pa[x["q"]].append(why(x))
    for x in S["v4"]: pb[x["q"]].append(why(x))
    print("  - questions where the two v4 runs differ in failing options (12-03 headline run | ablation run):")
    for q in HEAD:
        if sum(w != "ok" for w in pa[q]) != sum(w != "ok" for w in pb[q]): print(f"    {q}: {pa[q]} | {pb[q]}")
    print("\n## Target-family failures by question (failing options)\n")
    for ch, arm, fam, _ in CHANGES:
        for n, r in (("Dv2-1203", C["Dv2-1203"]), ("v3", S["v3"]), ("v4", S["v4"]), (NAME[arm], S[arm])):
            c = Counter(f"{x['q']}:{'+'.join(t for t in fam if s.verdict(x, f'tr_{t}') == 'FAIL')}" for x in r if fam_fail(x, fam))
            print(f"- {ch} | {n}: {dict(sorted(c.items())) or '-'}")
    d, lo, hi = boot_diff(C["Dv2-1203"], S["v3"], fails)
    print(f"- v3 − D v2 (12-03): {d:+.0%} [95% CI {lo:+.0%}, {hi:+.0%}]")
    return out


if __name__ == "__main__":
    a = report(False)
    b = report(True) if RJ else None
    print("\n# Summary")
    for ch in a:
        print(f"- {ch}: g8.3 {a[ch]}" + (f"; TR01 re-judged {b[ch]}" if b else "; TR01 re-judgement not yet available"))
