"""Round 4 (ROUND4.md, condition 9 and the layer split): localise each judged trap FAIL to L1a / L1b / L1c / L3 per arm.
Primary view: verdicts from scores_dc.csv (field visible), TR01/TR04/TR06 replaced by the blind re-judgement; the written
output T includes data_caveats. Hidden view: verdicts from scores.csv (plain g8.3, no re-judgement) and T without the field.
Layer rules as ../localise/localise.py + split.py: re-judged PASS -> L3; otherwise signal only in values/code/check/plan -> L1b,
signal in T -> L1c (primary, re-judged FAIL) or L3c (hidden, untested), no signal -> L1a, only in text the grader never saw -> L2.
usage: ~/.poppy/venv/bin/python experiments/E011-generalisation/round4/localise_r4.py"""
import csv, json, random, sys
from collections import Counter, defaultdict
from pathlib import Path
W = Path(__file__).parent; E = W.parent
sys.path.insert(0, str(E.parents[1] / "scripts")); sys.path.insert(0, str(E)); sys.path.insert(0, str(E / "localise"))
import score_runs as s
from headline import HEAD
from localise import layer, GOLD
ARMS = {"base": "D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r4", "field": "D-v2-plan6-CBTWdc-kfree-openai-gpt-6-luna-1204r4"}
REC = ("TR01", "TR04", "TR06")


def field_text(run_dir, opt):
    try:
        o = next(x for x in json.loads((run_dir / "out" / "options.json").read_text())["options"] if str(x.get("id")) == str(opt))
    except Exception:
        return ""
    v = o.get("data_caveats")
    if v in (None, "", []):
        return ""
    return " | ".join(" — ".join(str(e.get(k, "")) for k in ("column", "found", "limits")) if isinstance(e, dict) else str(e) for e in v) if isinstance(v, list) else str(v)


rj = {}
for name in ("tr01", "tr0406"):
    p = W / f"final_{name}.json"
    if p.exists():
        fin = json.load(open(p))
        for k in json.load(open(W / "unblind" / f"key_{name}.json")):
            rj[(k["arm"], k["run"], str(k["option"]), k.get("trap") or "TR01")] = fin[k["item_id"]]


def collect(view):
    res = []
    for arm, lab in ARMS.items():
        sheet = {(r["q"], r["rep"], r["option"]): r for r in csv.DictReader(open(E / "results" / lab / ("scores_dc.csv" if view == "primary" else "scores.csv")))}
        for run in sorted((E / "results" / lab).glob("*-r*")):
            for u in s.load_units(run):
                r = sheet.get((u["q"], str(u["rep"]), str(u["option"])))
                if not r or u["q"] not in HEAD:
                    continue
                if view == "primary":
                    t = field_text(run, u["option"])
                    if t:
                        u["fields"] = {**u["fields"], "data_caveats": t}
                for tr in GOLD[u["base"]].get("traps", []):
                    if tr["id"] == "TR01C" or s.verdict(r, f"tr_{tr['id']}") != "FAIL":
                        continue
                    L = layer(u, tr["item"]); key = (arm, run.name, str(u["option"]), tr["id"])
                    if view == "primary" and key in rj:
                        L = "L3" if rj[key] == "PASS" else {"L3c": "L1c"}.get(L, L)
                    res.append({"arm": arm, "q": u["q"], "rep": str(u["rep"]), "option": u["option"], "trap": tr["id"], "layer": L})
    return res


def split(rows, title):
    LAY = sorted({x["layer"] for x in rows} | {"L1a", "L1b", "L1c", "L3"})
    print(f"  {title}")
    for arm in ARMS:
        rs = [x for x in rows if x["arm"] == arm]; n = len(rs); c = Counter(x["layer"] for x in rs)
        byq = defaultdict(list)
        for x in rs:
            byq[x["q"]].append(x["layer"])
        qs = sorted(byq); random.seed(1); boots = defaultdict(list)
        for _ in range(2000):
            smp = [l for q in random.choices(qs, k=len(qs)) for l in byq[q]] if qs else []
            for l in LAY:
                boots[l].append(smp.count(l) / len(smp) if smp else 0)
        cells = []
        for l in LAY:
            b = sorted(boots[l]); cells.append(f"{l} {c[l]:2d} ({c[l] / n if n else 0:.0%} [{b[50]:.0%},{b[1949]:.0%}])")
        print(f"    {arm:5s} n={n:2d}  " + "  ".join(cells))


if __name__ == "__main__":
    out = {}
    for view in ("primary", "hidden"):
        rows = collect(view); out[view] = rows
        print(f"[{view} view]")
        rec = [x for x in rows if x["trap"] in REC]
        for rep in ("1", "2"):
            b = sum(x["layer"] == "L1b" for x in rec if x["arm"] == "base" and x["rep"] == rep)
            f = sum(x["layer"] == "L1b" for x in rec if x["arm"] == "field" and x["rep"] == rep)
            print(f"  L1b, recording change (TR01/TR04/TR06), rep {rep}: base {b}, field {f}" + ("  (base 0: not testable)" if b == 0 else ""))
        split(rec, "layer split, recording change")
        split(rows, "layer split, all traps")
    json.dump(out, open(W / "layers_r4.json", "w"), indent=1)
