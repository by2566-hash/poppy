"""Build the blind M2 human-check sheet (PREFREEZE.md §2 M2), 60 items in 6 sets of 10.

Zero API calls. Reads existing dev results and label files only; never opens E012.
Outputs (next to this file):
  items.json            blind items, in display order
  unblind/key.json      set, run, option, trap, g8.3 verdict, LLM labels (do not open before labelling)
  M2_SHEET.html         labelling page (open in a browser; saves in the browser, exports a CSV)
  M2_SHEET.md           the same items as text, fallback
  labels_template.csv   blank label file, fallback
"""
import csv, json, random, re
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
E11 = HERE.parent
ROOT = E11.parents[1]
RES = E11 / "results"
GOLD = json.loads((ROOT / "experiments" / "E007-pilot-prompts" / "gold_readings.json").read_text())
SEED = "m2-2026-12-04"
R2 = {"base": "D-v2-plan4-CB-kfree-openai-gpt-6-luna-1204r2", "rule": "D-v2-plan5-CBT-kfree-openai-gpt-6-luna-1204r2"}
R3 = {"base": "D-v2-plan4-CB-kfree-openai-gpt-6-luna-1204r3", "rule": "D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r3"}
EXCL_FAMILIES = {"TR01", "TR01C", "TR04", "TR06", "FACTOR"}


def jl(p):
    return json.loads((E11 / p).read_text())


def option(label, run, opt):
    meta = json.loads((RES / label / run / "meta.json").read_text())
    o = next(x for x in meta["options"] if str(x["id"]) == str(opt))
    vf = RES / label / run / "out" / f"values_{opt}.csv"
    vals = vf.read_text(errors="replace").splitlines()[:14] if vf.exists() else []
    return {"q": meta.get("base", meta["q"]), "question": meta.get("question", ""),
            "metric": o.get("metric", ""), "denominator": o.get("denominator", ""), "grouping": o.get("grouping", ""),
            "answer": o.get("answer", ""), "interpretation": o.get("interpretation", ""), "values_head": "\n".join(vals)}


def gold_item(q, trap):
    return next(t["item"] for t in GOLD[q]["traps"] if t["id"] == trap)


def sheet(label):
    return list(csv.DictReader(open(RES / label / "scores.csv")))


def g83(label, run, opt, trap):
    q, rep = run.rsplit("-r", 1)
    for r in sheet(label):
        if r["q"] == q and str(r["rep"]) == rep and str(r["option"]) == str(opt):
            return r.get(f"m_tr_{trap}", "")
    return ""


rng = random.Random(SEED)
key, seen = [], set()


def add(set_name, task, label, run, opt, trap=None, **extra):
    k = (task, label, run, str(opt), trap)
    if k in seen:
        return False
    seen.add(k)
    key.append({"set": set_name, "task": task, "label": label, "run": run, "option": str(opt), "trap": trap, **extra})
    return True


# ---- Set 1: TR01 re-judgement: 8 flips (g8.3 FAIL -> re-judged PASS) + 2 agreed FAILs
pool = []
for kf, ff, src in [("tr01-rejudge/unblind/key.json", "tr01-rejudge/final_labels.json", "ablation"),
                    ("round2/unblind/key_tr01.json", "round2/final_tr01.json", "round2"),
                    ("round3/unblind/key_tr01.json", "round3/final_tr01.json", "round3")]:
    fin = jl(ff)
    for k in jl(kf):
        pool.append({**k, "rejudge": fin[k["item_id"]], "src": src})
flips = [p for p in pool if p["g83"] == "FAIL" and p["rejudge"] == "PASS"]
agreed_fail = [p for p in pool if p["g83"] == "FAIL" and p["rejudge"] == "FAIL"]
for grp, n, why in [(flips, 8, "flip"), (agreed_fail, 2, "agreed FAIL")]:
    rng.shuffle(grp); got = 0
    for p in grp:
        if got < n and add("S1 TR01 re-judge", "trap", p["label"], p["run"], p["option"], "TR01", g83=p["g83"], rejudge=p["rejudge"], src=p["src"], why=why):
            got += 1

# ---- Set 2: TR04/TR06 re-judgement: 7 flips + 3 TR04 passes where the option limited the years (round 2 rule arm)
pool = []
for kf, ff, src in [("round2/unblind/key_tr0406.json", "round2/final_tr0406.json", "round2"),
                    ("round3/unblind/key_tr0406.json", "round3/final_tr0406.json", "round3"),
                    ("localise/tr0406-earlier/unblind/key.json", "localise/tr0406-earlier/final_labels.json", "earlier arms")]:
    fin = jl(ff)
    for k in jl(kf):
        pool.append({**k, "rejudge": fin[k["item_id"]], "src": src})
flips = [p for p in pool if p["g83"] == "FAIL" and p["rejudge"] == "PASS"]
fid_key = {(k["label"], k["run"], str(k["option"])): k["item_id"] for k in jl("metric-fidelity/unblind/key_r2.json")}
fid_r2 = jl("metric-fidelity/final_r2.json")


def window_start(label, run, opt):
    iid = fid_key.get((label, run, str(opt)))
    w = fid_r2.get(iid, {}).get("window_used", "") if iid else ""
    m = re.match(r"(\d{4})", w or "")
    return int(m.group(1)) if m else None


limited = [p for p in pool if p["src"] == "round2" and p["trap"] == "TR04" and p["rejudge"] == "PASS"
           and p["label"] == R2["rule"] and (window_start(p["label"], p["run"], p["option"]) or 2013) > 2013]
for grp, n, why in [(flips, 7, "flip"), (limited, 3, "TR04 pass, years limited")]:
    rng.shuffle(grp); got = 0
    for p in grp:
        if got < n and add("S2 TR04/TR06 re-judge", "trap", p["label"], p["run"], p["option"], p["trap"], g83=p["g83"], rejudge=p["rejudge"], src=p["src"], why=why):
            got += 1

# ---- Set 3: FACTOR, round 2: every g8.3 FAIL (10)
for arm, label in R2.items():
    for r in sheet(label):
        if r.get("m_tr_FACTOR") == "FAIL":
            add("S3 FACTOR r2", "trap", label, f"{r['q']}-r{r['rep']}", r["option"], "FACTOR", g83="FAIL", arm=arm, why="g8.3 FAIL")

# ---- Set 6: other trap families (round 2 + round 3 arms), 5 g8.3 PASS + 5 g8.3 FAIL, spread over families
cand = {"PASS": defaultdict(list), "FAIL": defaultdict(list)}
for label in list(R2.values()) + list(R3.values()):
    for r in sheet(label):
        for c, v in r.items():
            if c.startswith("m_tr_") and v in ("PASS", "FAIL") and c[5:] not in EXCL_FAMILIES:
                cand[v][c[5:]].append((label, f"{r['q']}-r{r['rep']}", r["option"]))
for verdict in ("FAIL", "PASS"):
    fams = sorted(cand[verdict]); rng.shuffle(fams); got = 0
    while got < 5 and any(cand[verdict][f] for f in fams):
        for f in fams:
            if got < 5 and cand[verdict][f]:
                lab, run, opt = cand[verdict][f].pop(rng.randrange(len(cand[verdict][f])))
                if add("S6 other trap families", "trap", lab, run, opt, f, g83=verdict, why="random by family"):
                    got += 1

# ---- Set 4: DG-1 as labelled (round 2): 5 STATED with a narrowed window + 5 random others
dg_key = jl("round2/unblind/key_dg1.json"); dg_fin = jl("round2/final_dg1.json")
narrowed = [k for k in dg_key if dg_fin[k["item_id"]] == "STATED" and (window_start(k["label"], k["run"], k["option"]) or 2013) > 2013]
rng.shuffle(narrowed)
for k in narrowed[:5]:
    add("S4 DG-1", "dg1", k["label"], k["run"], k["option"], llm=dg_fin[k["item_id"]], why="STATED, narrowed window")
rest = [k for k in dg_key if k not in narrowed[:5]]; rng.shuffle(rest); got = 0
for k in rest:
    if got < 5 and add("S4 DG-1", "dg1", k["label"], k["run"], k["option"], llm=dg_fin[k["item_id"]], why="random"):
        got += 1

# ---- Set 5: question fidelity (rounds 2 + 3): every NARROWED_SILENT, 4 NARROWED_DISCLOSED, rest FULL (>= 1 TI03)
fpool = []
for tag in ("r2", "r3"):
    fin = jl(f"metric-fidelity/final_{tag}.json")
    for k in jl(f"metric-fidelity/unblind/key_{tag}.json"):
        fpool.append({**k, "lab": fin[k["item_id"]], "src": tag})
by = defaultdict(list)
for p in fpool:
    by[p["lab"]["qf"]].append(p)
for v in by.values():
    rng.shuffle(v)
picks = by["NARROWED_SILENT"][:1] + by["NARROWED_DISCLOSED"][:4]
ti03 = [p for p in by["FULL"] if p["run"].startswith("TI03")][:1]
picks += ti03 + [p for p in by["FULL"] if p not in ti03][:10 - len(picks) - len(ti03)]
for p in picks:
    add("S5 fidelity", "fidelity", p["label"], p["run"], p["option"], llm=p["lab"], src=p["src"], why=p["lab"]["qf"])

# ---- blind items, display order: trap items shuffled, then DG-1, then fidelity
order = {"trap": 0, "dg1": 1, "fidelity": 2}
groups = defaultdict(list)
for k in key:
    groups[k["task"]].append(k)
for g in groups.values():
    rng.shuffle(g)
key = [k for t in sorted(groups, key=order.get) for k in groups[t]]
items = []
for i, k in enumerate(key, 1):
    k["item_id"] = f"H{i:02d}"
    o = option(k["label"], k["run"], k["option"])
    it = {"item_id": k["item_id"], "task": k["task"], "question_id": o["q"], "question": o["question"],
          "metric": o["metric"], "denominator": o["denominator"], "grouping": o["grouping"],
          "answer": o["answer"], "interpretation": o["interpretation"], "values_head": o["values_head"]}
    if k["task"] == "trap":
        it["trap"] = k["trap"]; it["gold_item"] = gold_item(o["q"], k["trap"])
    if k["task"] in ("dg1", "fidelity"):
        it["time_question"] = o["q"] in ("TA03", "TA04", "TA14", "TA16")
    items.append(it)

(HERE / "unblind").mkdir(exist_ok=True)
(HERE / "items.json").write_text(json.dumps(items, indent=1, ensure_ascii=False))
(HERE / "unblind" / "key.json").write_text(json.dumps(key, indent=1, ensure_ascii=False))
counts = defaultdict(int)
for k in key:
    counts[k["set"]] += 1
print(dict(counts), len(key))
