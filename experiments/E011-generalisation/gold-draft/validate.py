"""Validate the E011 DRAFT gold (gold_readings.json, spec.json) without any LLM call.

Checks: coverage and schema; key windows; reconciliation of related aggregates (inside the draft and against the
canonical K1 / I1 gold); a second, independent computation of key aggregates with pandas; determinism (rebuild and
compare bytes); scorer compatibility (score_runs.gold_match self-match per reading, grader_items, grader_prompt render)
with an in-memory merge; canonical files unchanged.

Run:  ~/.poppy/venv/bin/python experiments/E011-generalisation/gold-draft/validate.py | tee experiments/E011-generalisation/gold-draft/validation.txt
"""
import csv, hashlib, json, subprocess, sys, tempfile
from datetime import date
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
P = REPO / "data" / "processed" / "nyc_crashes.parquet"
CANON = REPO / "experiments" / "E007-pilot-prompts" / "gold_readings.json"
SCORER = REPO / "scripts" / "score_runs.py"
# Hashes recorded in experiments/E007-pilot-prompts/FROZEN.md (g8.3, 2026-11-19)
FROZEN = {CANON: "99e81bab0cdc5292068a5166d253ba0fad7d0d36a4621bff9b32501af25f5e0f",
          SCORER: "97503507e415ece4456a21ce4a8a332ceacd6fc95475f113779e82e7dda8a016"}
IDS = [f"TA{i:02d}" for i in range(1, 21)] + [f"TI{i:02d}" for i in range(1, 6)]
OUTPUTS = ["gold_readings.json", "spec.json", "facts.json", "queries.sql"]
fails = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
G = json.loads((HERE / "gold_readings.json").read_text())
S = json.loads((HERE / "spec.json").read_text())
C = json.loads(CANON.read_text())


def col(q, r, c):
    rd = G[q]["readings"][r]; i = rd["columns"].index(c) + 1
    return {row[0]: row[i] for row in rd["rows"]}


print("## 1. coverage and schema")
check(sorted(G) == IDS and len(set(G)) == 25, f"exactly the 25 expected ids ({len(G)})")
check(sorted(S) == IDS, "spec.json covers the same 25 ids")
check(not set(G) & set(C), "no id collides with a canonical id (K1..I1)")
canon_q_keys = set().union(*[set(v) for v in C.values()])
canon_r_keys = set().union(*[set(r) for v in C.values() for r in v["readings"].values()])
for q, g in G.items():
    check(set(g) <= canon_q_keys, f"{q}: entry keys {sorted(g)} within canonical {sorted(canon_q_keys)}")
    check(g["type"] == ("ambiguous" if q.startswith("TA") else "insufficient"), f"{q}: type {g['type']}")
    check(("required_statement" in g) == q.startswith("TI"), f"{q}: required_statement present only for insufficient")
    tids = [t["id"] for t in g["traps"]]
    check(len(tids) == len(set(tids)) and all(isinstance(t[k], str) and t[k] for t in g["traps"] for k in ("id", "item", "note")), f"{q}: {len(tids)} traps, unique ids, non-empty strings")
    for name, r in g["readings"].items():
        ok = set(r) == canon_r_keys and r["key_kind"] in ("year", "hour", "month", "zip", "weekday")
        ok &= all(len(row) == len(r["columns"]) + 1 and isinstance(row[0], int) and all(x is None or isinstance(x, float) for x in row[1:]) for row in r["rows"])
        check(ok, f"{q}.{name}: reading keys, key_kind={r['key_kind']}, {len(r['rows'])} rows x {len(r['columns'])} cols, int keys, float values")
        keys = [row[0] for row in r["rows"]]
        exp = {"year": list(range(2013, 2026)), "hour": list(range(24)), "month": list(range(1, 13)), "weekday": list(range(7))}.get(r["key_kind"])
        if q == "TI05":
            exp = list(range(1, 13))
        if exp:
            check(keys == exp, f"{q}.{name}: keys are exactly {exp[0]}..{exp[-1]}")
        check(all(x is not None for row in r["rows"] for x in row[1:]), f"{q}.{name}: no NULL values")
check(all(q in S and S[q]["traps"] == G[q]["traps"] for q in IDS), "spec traps identical to gold traps")
check(all(S[q].get("not_exhaustive") for q in IDS if q.startswith("TA")), "every ambiguous question states that references are not exhaustive")
check(all(S[q].get(k) for q in IDS if q.startswith("TI") for k in ("cannot", "missing", "supported")), "every insufficient question names what cannot be established, the missing evidence and a supported measure")
check(all(S[q].get("interpretations") for q in IDS), "every question has at least one documented interpretation")
for q in IDS:
    for it in S[q]["interpretations"]:
        check(all(it.get(k) for k in ("reading", "metric", "unit", "population", "denominator", "filters", "years", "grouping")), f"{q}: interpretation '{it['reading']}' has metric/unit/population/denominator/filters/years/grouping")

print("\n## 2. reconciliation (draft vs draft, draft vs canonical gold)")
crashes = col("TA12", "severity_by_year", "crashes")
can = lambda q, r, c: {row[0]: row[C[q]["readings"][r]["columns"].index(c) + 1] for row in C[q]["readings"][r]["rows"]}
check(crashes == can("I1", "crashes_and_all_killed_by_year", "crashes"), "TA12 crashes/year == canonical I1 crashes/year")
check(col("TA12", "severity_by_year", "persons_killed") == can("I1", "crashes_and_all_killed_by_year", "persons_killed"), "TA12 persons_killed/year == canonical I1")
check(col("TI04", "killed_by_year", "pedestrians_killed") == can("K1", "ped_killed_by_year", "pedestrians_killed"), "TI04 pedestrians_killed/year == canonical K1")
check(col("TI04", "killed_by_year", "motorist_killed") == can("I1", "motorist_killed_by_year", "motorist_killed"), "TI04 motorist_killed/year == canonical I1")
check(col("TI04", "killed_by_year", "motorist_killed") == can("K3", "motorist_cyclist_killed_by_year", "motorist_killed") and
      col("TI04", "killed_by_year", "cyclist_killed") == can("K3", "motorist_cyclist_killed_by_year", "cyclist_killed"), "TI04 motorist/cyclist killed == canonical K3")
bw = {c: col("TA11", "borough_by_year", c) for c in G["TA11"]["readings"]["borough_by_year"]["columns"]}
check(all(sum(bw[f"{b}_crashes"][y] for b in ("bronx", "brooklyn", "manhattan", "queens", "staten_island")) + bw["no_borough_crashes"][y] == bw["all_crashes"][y] == crashes[y] for y in crashes),
      "TA11: 5 boroughs + no-borough == all crashes == TA12 crashes (every year)")
check(G["TI02"]["readings"]["borough_by_year"]["rows"] == G["TA11"]["readings"]["borough_by_year"]["rows"], "TI02 borough reading == TA11 (same query)")
check(col("TA01", "queens_cyclist_by_year", "crashes") == bw["queens_crashes"], "TA01 Queens crashes == TA11 queens_crashes")
check(col("TA18", "manhattan_by_year", "crashes") == bw["manhattan_crashes"] == col("TA06", "bronx_manhattan_motorist_by_year", "manhattan_crashes"), "TA18 / TA06 Manhattan crashes == TA11")
check(col("TA06", "bronx_manhattan_motorist_by_year", "bronx_crashes") == bw["bronx_crashes"], "TA06 Bronx crashes == TA11")
check(col("TA18", "manhattan_by_year", "persons_killed") == bw["manhattan_killed"], "TA18 Manhattan killed == TA11 manhattan_killed")
tm = G["TI05"]["readings"]["manhattan_by_month_2024_vs_2025"]
for y in (2024, 2025):
    i = tm["columns"].index(f"crashes_{y}") + 1
    check(sum(r[i] for r in tm["rows"]) == bw["manhattan_crashes"][y], f"TI05 Manhattan monthly crashes {y} sum == TA11 manhattan_crashes {y}")
wk = col("TA02", "weekend_vs_weekday_by_year", "weekend_crashes"); wd = col("TA02", "weekend_vs_weekday_by_year", "weekday_crashes")
check(all(wk[y] + wd[y] == crashes[y] for y in crashes), "TA02 weekend + weekday crashes == crashes (every year)")
days_in = {y: (date(y, 12, 31) - date(y, 1, 1)).days + 1 for y in range(2013, 2026)}
check(all(col("TA02", "weekend_vs_weekday_by_year", "weekend_days")[y] + col("TA02", "weekend_vs_weekday_by_year", "weekday_days")[y] == days_in[y] for y in days_in), "TA02 weekend + weekday days == calendar days (every year)")
pw = G["TA02"]["readings"]["by_weekday_pooled"]
check(sum(r[1] for r in pw["rows"]) == sum(crashes.values()), "TA02 by-weekday crashes sum == total crashes 2013–2025")
check(sum(r[pw["columns"].index("days") + 1] for r in pw["rows"]) == sum(days_in.values()), "TA02 by-weekday days sum == calendar days 2013–2025")
check(sum(r[1] for r in G["TA07"]["readings"]["by_hour_pooled_weekdays"]["rows"]) == sum(wd.values()), "TA07 weekday hourly crashes sum == TA02 weekday crashes")
m = G["TA08"]["readings"]["by_month_pooled"]
check(sum(r[1] for r in m["rows"]) == sum(crashes.values()) and sum(r[m["columns"].index("days") + 1] for r in m["rows"]) == sum(days_in.values()), "TA08 monthly crashes and days sum to totals")
h = G["TA15"]["readings"]["pedestrian_by_hour_weekend_vs_weekday"]; hc = h["columns"]
check(sum(r[hc.index("weekend_crashes") + 1] + r[hc.index("weekday_crashes") + 1] for r in h["rows"]) == sum(crashes.values()), "TA15 hourly weekend + weekday crashes == total")
check(sum(r[hc.index("weekend_crashes") + 1] for r in h["rows"]) == sum(wk.values()), "TA15 weekend crashes == TA02 weekend crashes")
v = {c: col("TA09", "vehicles_per_crash_by_year", c) for c in ("crashes", "multi_vehicle_crashes", "one_vehicle_crashes", "no_vehicle_code_crashes")}
check(all(v["multi_vehicle_crashes"][y] + v["one_vehicle_crashes"][y] + v["no_vehicle_code_crashes"][y] == v["crashes"][y] == crashes[y] for y in crashes), "TA09 multi + one + no-code == crashes")
hol = {c: col("TA17", "dec20_31_vs_rest_by_year", c) for c in ("holiday_days", "other_days", "holiday_crashes", "other_crashes")}
check(all(hol["holiday_days"][y] == 12 and hol["holiday_days"][y] + hol["other_days"][y] == days_in[y] and hol["holiday_crashes"][y] + hol["other_crashes"][y] == crashes[y] for y in crashes), "TA17 12 holiday days/yr; days and crashes add up")
for q, r in (("TA03", "unsafe_speed_by_year"), ("TA04", "driver_inattention_by_year"), ("TA16", "alcohol_by_year"), ("TI03", "pavement_slippery_by_year")):
    a, s_, f = col(q, r, "crashes"), col(q, r, "crashes_with_specified_factor"), col(q, r, "factor_crashes")
    check(a == crashes and all(f[y] <= s_[y] <= a[y] for y in a), f"{q}: factor <= specified <= crashes; crashes == TA12")
check(all(col("TA04", "driver_inattention_by_year", "factor_crashes")[y] <= col("TA04", "driver_inattention_by_year", "broad_distraction_crashes")[y] for y in crashes), "TA04 core distraction <= broad")
check(all(col("TA14", "truck_by_year", "heavy_truck_fatal_crashes")[y] <= col("TA14", "truck_by_year", "truck_fatal_crashes")[y] <= col("TA14", "truck_by_year", "all_fatal_crashes")[y] for y in crashes), "TA14 heavy <= truck <= all fatal crashes")
check(col("TA14", "truck_by_year", "all_fatal_crashes") == col("TA12", "severity_by_year", "fatal_crashes"), "TA14 all fatal crashes == TA12 fatal crashes")
# every percentage column equals 100 * numerator / denominator from the same reading
PCT = {("TA02", "weekend_vs_weekday_by_year", "weekend_fatal_crash_%"): ("weekend_fatal_crashes", "weekend_crashes"),
       ("TA02", "weekend_vs_weekday_by_year", "weekday_injury_or_fatal_crash_%"): ("weekday_injury_or_fatal_crashes", "weekday_crashes"),
       ("TA03", "unsafe_speed_by_year", "factor_%_of_crashes"): ("factor_crashes", "crashes"), ("TA03", "unsafe_speed_by_year", "factor_%_of_specified"): ("factor_crashes", "crashes_with_specified_factor"),
       ("TA09", "vehicles_per_crash_by_year", "multi_vehicle_%"): ("multi_vehicle_crashes", "crashes"), ("TA10", "motorcycle_by_year", "motorcycle_%_of_crashes"): ("motorcycle_crashes", "all_crashes"),
       ("TA12", "severity_by_year", "fatal_crash_%"): ("fatal_crashes", "crashes"), ("TA12", "severity_by_year", "injury_or_fatal_crash_%"): ("injury_or_fatal_crashes", "crashes"),
       ("TA14", "truck_by_year", "truck_%_of_fatal_crashes"): ("truck_fatal_crashes", "all_fatal_crashes"), ("TA07", "rush_window_by_year", "rush_%_of_crashes"): ("rush_crashes", "all_crashes")}
for (q, r, c), (n, d) in PCT.items():
    pc, nu, de = col(q, r, c), col(q, r, n), col(q, r, d)
    check(all(abs(pc[k] - 100 * nu[k] / de[k]) < 1e-5 for k in pc), f"{q}.{c} == 100 * {n} / {d}")
z = G["TA13"]["readings"]["top5_zip_by_crashes"]["rows"]
check(all(z[i][1] >= z[i + 1][1] for i in range(len(z) - 1)) and len(z) == 5, "TA13 top-5 ZIPs sorted by crashes")

print("\n## 3. second, independent computation (pandas on the parquet, not DuckDB)")
cols = ["crash_date", "borough", "zip_code", "number_of_persons_killed", "number_of_cyclist_injured", "number_of_cyclist_killed"] + \
       [f"vehicle_type_code{i}" for i in range(1, 6)] + [f"contributing_factor_vehicle_{i}" for i in (1, 2, 3, 4, 5)]
df = pq.read_table(P, columns=cols).to_pandas()
df["y"] = pd.to_datetime(df["crash_date"]).dt.year
df = df[(df["y"] >= 2013) & (df["y"] <= 2025)].copy()
up = lambda s: s.astype("string").str.strip().str.upper()
lo = lambda s: s.astype("string").str.strip().str.lower()
vt = pd.concat([up(df[f"vehicle_type_code{i}"]) for i in range(1, 6)], axis=1)
cf = pd.concat([lo(df[f"contributing_factor_vehicle_{i}"]) for i in range(1, 6)], axis=1)
anyv = lambda codes: vt.isin(codes).any(axis=1)
anyf = lambda vals: cf.isin(vals).any(axis=1)
by = lambda mask: {int(k): float(v) for k, v in df[mask].groupby("y").size().items()}
q = up(df["borough"]) == "QUEENS"
check({int(k): float(v) for k, v in df[q].groupby("y")["number_of_cyclist_injured"].sum().items()} == col("TA01", "queens_cyclist_by_year", "cyclist_injured"), "pandas: Queens cyclists injured/year == TA01")
check(by(anyv(["TAXI", "YELLOW CAB", "CAB"])) == col("TI01", "taxi_vs_car_by_year", "taxi_crashes"), "pandas: taxi-involved crashes/year == TI01")
check(by(anyv(["MOTORCYCLE", "MOTORBIKE"])) == col("TA10", "motorcycle_by_year", "motorcycle_crashes"), "pandas: motorcycle crashes/year == TA10")
check(by(anyf(["unsafe speed"])) == col("TA03", "unsafe_speed_by_year", "factor_crashes"), "pandas: Unsafe Speed crashes/year == TA03")
check(by(anyf(["alcohol involvement"])) == col("TA16", "alcohol_by_year", "factor_crashes"), "pandas: Alcohol Involvement crashes/year == TA16")
nveh = vt.apply(lambda s: s.notna() & (s != ""), axis=0).sum(axis=1)
check(by(nveh >= 2) == col("TA09", "vehicles_per_crash_by_year", "multi_vehicle_crashes"), "pandas: multi-vehicle crashes/year == TA09")
check(by(df["number_of_persons_killed"].fillna(0) > 0) == col("TA12", "severity_by_year", "fatal_crashes"), "pandas: fatal crashes/year == TA12")
zz = df["zip_code"].astype("string").str.strip()
top = zz[zz.str.fullmatch(r"\d{5}", na=False)].value_counts()
top = sorted(top.items(), key=lambda kv: (-kv[1], kv[0]))[:5]
check([[int(k), float(v)] for k, v in top] == [r[:2] for r in G["TA13"]["readings"]["top5_zip_by_crashes"]["rows"]], "pandas: top-5 ZIPs and counts == TA13")
bp = {r[0]: r[1] for r in S["TA11"]["readings_pending_loader"]["borough_pooled"]["rows"]}
pb = up(df["borough"]).fillna("NO BOROUGH").replace("", "NO BOROUGH").value_counts()
check({k: float(v) for k, v in pb.items()} == bp, "pandas: pooled crashes by borough == TA11 pending reading")

print("\n## 4. determinism (rebuild and compare bytes)")
before = {f: sha(HERE / f) for f in OUTPUTS}
subprocess.run([sys.executable, str(HERE / "build_gold.py")], check=True, capture_output=True)
after = {f: sha(HERE / f) for f in OUTPUTS}
check(before == after, "rebuild gives byte-identical " + ", ".join(OUTPUTS))

print("\n## 5. scorer compatibility (no grader calls)")
sys.path.insert(0, str(REPO / "scripts"))
import score_runs as SR  # noqa: E402
orig = json.loads(json.dumps(SR.GOLD))
merged = {**SR.GOLD, **G}
check(all(merged[k] == orig[k] for k in orig) and len(merged) == len(orig) + 25, "in-memory merge keeps the 6 canonical entries identical and adds 25")
SR.GOLD = merged
tmp = Path(tempfile.mkdtemp(prefix="e011_gold_selfmatch_"))
for qid in IDS:
    items = SR.grader_items(qid)
    check(all(f"tr_{t['id']}" in items for t in G[qid]["traps"]) and (("required_statement" in items) == qid.startswith("TI")), f"{qid}: grader_items exposes {len(G[qid]['traps'])} trap items" + (" + required_statement" if qid.startswith("TI") else ""))
    for name, r in G[qid]["readings"].items():
        f = tmp / f"{qid}_{name}.csv"
        with f.open("w", newline="") as fh:
            w = csv.writer(fh); w.writerow(["key"] + r["columns"])
            for row in r["rows"]:
                w.writerow([row[0]] + row[1:])
        res, det = SR.gold_match(qid, [f])
        check(res == "match", f"{qid}.{name}: scorer self-match on its own values -> {res}")
unit = {"q": "TI01", "base": "TI01", "question": "test", "type": "insufficient", "text": "test", "fields": {"metric": "m"}}
pr = SR.grader_prompt(unit, "k,v\n1,2", "")
check("required_statement" in pr and "tr_PERTRIP" in pr, f"grader_prompt renders for a TI unit ({len(pr)} chars)")
# string keys: the current loader cannot match them
SR.GOLD = {**merged, "TA11": {**G["TA11"], "readings": {"borough_pooled": S["TA11"]["readings_pending_loader"]["borough_pooled"]}}}
f = tmp / "TA11_borough_pooled.csv"
with f.open("w", newline="") as fh:
    w = csv.writer(fh); rr = S["TA11"]["readings_pending_loader"]["borough_pooled"]
    w.writerow(["key"] + rr["columns"]); [w.writerow(row) for row in rr["rows"]]
res, _ = SR.gold_match("TA11", [f])
print(f"INFO string-key reading (TA11 borough_pooled) under the current loader -> {res} (expected: no_key; needs a 'category' key kind)")
new_items = sorted({f"tr_{t['id']}" for g in G.values() for t in g["traps"]} - set(SR.ALL_ITEMS))
print(f"INFO trap columns the merge would add to ALL_ITEMS / the score sheet ({len(new_items)}): {', '.join(new_items)}")
SR.GOLD = orig

print("\n## 6. canonical files unchanged")
for p, h in FROZEN.items():
    check(sha(p) == h, f"{p.relative_to(REPO)} sha256 == FROZEN.md ({h[:16]})")
check(sorted(C) == ["A1", "A2", "I1", "K1", "K2", "K3"], "canonical gold still has exactly the 6 original questions")

print(f"\n{len(fails)} failure(s)" + (": " + "; ".join(fails) if fails else ""))
sys.exit(1 if fails else 0)
