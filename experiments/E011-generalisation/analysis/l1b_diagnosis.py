"""L1b diagnosis (PREFREEZE addendum; docs/prompts/l1b-research-prompt.md step 1). Zero API calls.
Cases: recording-change misses (TR01/TR04/TR06) localised to L1b (localise/fails_final.json) vs matched options of the same
question and trap whose disclosure was judged PASS (re-judged where a label exists, else g8.3), in the same 10 arms.
For each option, from events.jsonl (the agent's tool trace) and its out/ files:
  seen      the gold item's signal (localise.signals) appears in a tool OUTPUT the agent received (it read the finding)
  in_check  the signal is in check_<id>.csv;  in_plan  the signal is in the final plan_<id>.json (the agent recorded it)
  i_seen    tool-event index of the last time the signal was seen; i_write  index of the final options.json write
  gap_ev / gap_tok  events and context tokens between them; reread = the check file was read again after the analysis started
  n_options, steps, hit_step_limit, tokens at the write
usage: ~/.poppy/venv/bin/python experiments/E011-generalisation/analysis/l1b_diagnosis.py"""
import csv, json, re, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
E = Path(__file__).parents[1]
sys.path.insert(0, str(E.parents[1] / "scripts")); sys.path.insert(0, str(E)); sys.path.insert(0, str(E / "localise"))
import score_runs as s
from localise import signals, found, GOLD

# re-judge labels (same sources as localise/split.py, plus round 3)
rj = {}
k1 = json.load(open(E / "tr01-rejudge/unblind/key.json")); f1 = json.load(open(E / "tr01-rejudge/final_labels.json"))
for k in k1: rj[(k["label"], k["run"], str(k["option"]), "TR01")] = f1[k["item_id"]]
for rnd in ("round2", "round3"):
    for name in ("tr01", "tr0406"):
        ff = json.load(open(E / rnd / f"final_{name}.json"))
        for k in json.load(open(E / rnd / "unblind" / f"key_{name}.json")): rj[(k["label"], k["run"], str(k["option"]), k.get("trap") or "TR01")] = ff[k["item_id"]]
ff = json.load(open(E / "localise/tr0406-earlier/final_labels.json"))
for k in json.load(open(E / "localise/tr0406-earlier/unblind/key.json")): rj[(k["label"], k["run"], str(k["option"]), k["trap"])] = ff[k["item_id"]]

fails = [x for x in json.load(open(E / "localise/fails_final.json")) if x["trap"] in ("TR01", "TR04", "TR06")]
labels = sorted({x["label"] for x in fails})
l1b = [x for x in fails if x["final"] == "L1b"]
qt = {(x["q"], x["trap"]) for x in l1b}
written = []
for lab in labels:
    for r in csv.DictReader(open(E / "results" / lab / "scores.csv")):
        for (q, t) in qt:
            if r["q"] != q: continue
            key = (lab, f"{q}-r{r['rep']}", str(r["option"]), t)
            v = rj.get(key) or s.verdict(r, f"tr_{t}")
            if v == "PASS":
                written.append({"label": lab, "q": q, "rep": r["rep"], "option": r["option"], "trap": t})


def trace(run_dir, opt, item):
    words, nums = signals(item)
    ev = [json.loads(l) for l in open(run_dir / "events.jsonl")]
    tools, tok, cur = [], [], 0
    for e in ev:
        if e["type"] == "step_finish":
            t = e["part"].get("tokens", {}); cur = t.get("total", cur)
        if e["type"] == "tool_use":
            st = e["part"]["state"]; inp = json.dumps(st.get("input", {})); out = str(st.get("output", ""))
            tools.append((e["part"]["tool"], inp, out)); tok.append(cur)
    chk = f"check_{opt}.csv"
    i_write = max((i for i, (tl, inp, out) in enumerate(tools) if "options.json" in inp and (tl in ("apply_patch", "write", "edit") or
                   (tl == "bash" and re.search(r"options\.json['\"]?\s*,\s*['\"]w|write_text|>\s*out/options", inp)))), default=None)
    seen_at = [i for i, (tl, inp, out) in enumerate(tools) if (i_write is None or i < i_write) and found(out, words, nums)]
    first_analysis = next((i for i, (tl, inp, out) in enumerate(tools) if tl == "bash" and re.search(r"analy[sz]", inp)), None)
    reads = [i for i, (tl, inp, out) in enumerate(tools) if tl in ("read", "grep", "bash") and ("check_" in inp) and tl != "apply_patch"]
    reread = any(first_analysis is not None and i > first_analysis and (i_write is None or i < i_write) for i in reads)
    out_dir = run_dir / "out"
    txt = lambda p: p.read_text(errors="replace") if p.exists() else ""
    m = json.load(open(run_dir / "meta.json"))
    i_seen = seen_at[-1] if seen_at else None
    return {"seen": bool(seen_at), "in_check": found(txt(out_dir / chk), words, nums), "in_plan": found(txt(out_dir / f"plan_{opt}.json"), words, nums),
            "i_seen": i_seen, "i_write": i_write, "n_tools": len(tools),
            "gap_ev": (i_write - i_seen) if (i_seen is not None and i_write is not None) else None,
            "gap_tok": (tok[i_write] - tok[i_seen]) if (i_seen is not None and i_write is not None) else None,
            "tok_write": tok[i_write] if i_write is not None else None, "reread": reread,
            "n_options": m.get("n_options"), "steps": m.get("steps"), "hit_limit": m.get("hit_step_limit")}


def table(rows, name):
    n = len(rows)
    med = lambda k: statistics.median([r[k] for r in rows if r[k] is not None]) if any(r[k] is not None for r in rows) else None
    pct = lambda k: f"{sum(bool(r[k]) for r in rows)}/{n}"
    print(f"{name:9s} n={n:3d} | seen {pct('seen')} | in_check {pct('in_check')} | in_plan {pct('in_plan')} | reread {pct('reread')} | "
          f"hit_limit {pct('hit_limit')} | median gap {med('gap_ev')} events, {med('gap_tok')} tokens | tokens@write {med('tok_write')} | "
          f"steps {med('steps')} | options {med('n_options')}")


res = {"L1b": [], "written": []}
for grp, xs in (("L1b", l1b), ("written", written)):
    for x in xs:
        run = E / "results" / x["label"] / f"{x['q']}-r{x['rep']}"
        item = next(t["item"] for t in GOLD[x["q"]]["traps"] if t["id"] == x["trap"])
        res[grp].append({**{k: x[k] for k in ("label", "q", "rep", "option", "trap")}, **trace(run, x["option"], item)})
print("All recording-change L1b cases vs matched written cases (same question and trap, same arms):")
for g in res: table(res[g], g)
print("\nBy trap:")
for t in ("TR01", "TR04", "TR06"):
    for g in res: table([r for r in res[g] if r["trap"] == t], f"{g}:{t}")
print("\nBy question (L1b / written):", {q: (sum(r['q'] == q for r in res['L1b']), sum(r['q'] == q for r in res['written'])) for q in sorted({r['q'] for r in res['L1b']})})
json.dump(res, open(E / "analysis" / "l1b_diagnosis.json", "w"), indent=1)


# ---- instructed vs not: does the arm's prompt contain the rule that asks for this disclosure?
# TR01 <- denominator caution (arms ACB, CB, AB, CBT, CBTW); TR04/TR06 <- recording-change rule (CBT, CBTW)
def instructed(label, trap):
    a = label.split("-kfree")[0]
    return ("CBT" in a) if trap in ("TR04", "TR06") else any(a.endswith(x) or f"-{x}" in a for x in ("ACB", "CB", "AB", "CBT", "CBTW"))


def wilson(k, n, z=1.96):
    import math
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)); return (c - h) / d, (c + h) / d


print("\nL1b share of (L1b + written) options, by whether the prompt has the rule for that disclosure:")
for ins in (False, True):
    a = sum(instructed(r["label"], r["trap"]) == ins for r in res["L1b"]); b = sum(instructed(r["label"], r["trap"]) == ins for r in res["written"])
    lo, hi = wilson(a, a + b)
    print(f"  {'instructed  ' if ins else 'uninstructed'}: L1b {a}, written {b} -> L1b {a / (a + b):.0%} [{lo:.0%}, {hi:.0%}]")
    for g in res:
        table([r for r in res[g] if instructed(r["label"], r["trap"]) == ins], f"  {g}")
