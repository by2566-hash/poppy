"""Validate the E012 DRAFT gold (gold_readings.json, spec.json, facts.json) and the question set without any LLM call.

Checks:
  0. question set: ids, runner format, insufficient endings, no exact match and max wording similarity vs the 61 existing texts,
     draft_* notes consistent with the gold;
  1. coverage and schema (canonical scorer schema, key windows, no NULLs);
  2. reconciliation of related aggregates (inside the draft and against the canonical gold: I1, K1, K3, TA11, TA12);
  3. second, independent computation with pandas (not DuckDB) of EVERY reference reading and EVERY fact quoted in a trap item;
  4. provenance: every number in every trap item and in the spec text is a computed fact, a year, or a listed definitional constant;
  5. determinism (rebuild and compare bytes);
  6. scorer compatibility (in-memory merge, grader_items, gold_match self-match, grader_prompt render; string keys -> INFO);
  7. canonical files unchanged (hashes recorded in FROZEN.md, 2026-12-03).
No bytecode is written (sys.dont_write_bytecode), so importing scripts/score_runs.py leaves no file outside this folder.

Run:  ~/.poppy/venv/bin/python -B experiments/E012-heldout/gold-draft/validate.py | tee experiments/E012-heldout/gold-draft/validation.txt
"""
import sys
sys.dont_write_bytecode = True
import csv, datetime as dt, difflib, hashlib, json, re, subprocess, tempfile  # noqa: E401,E402
from pathlib import Path  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
REPO = HERE.parents[2]
P = REPO / "data" / "processed" / "nyc_crashes.parquet"
CANON = REPO / "experiments" / "E007-pilot-prompts" / "gold_readings.json"
SCORER = REPO / "scripts" / "score_runs.py"
FROZEN_MD = REPO / "experiments" / "E007-pilot-prompts" / "FROZEN.md"
# Hashes recorded in experiments/E007-pilot-prompts/FROZEN.md (2026-12-03: E011 entries appended; scorer g8.3)
FROZEN = {CANON: "10cc66cee46f918f0a950228d7e53b8c6a7be3b02334ae91c91ee78128ef7845",
          SCORER: "97503507e415ece4456a21ce4a8a332ceacd6fc95475f113779e82e7dda8a016"}
IDS = [f"TB{i:02d}" for i in range(1, 8)] + [f"TJ{i:02d}" for i in range(1, 4)]
OUTPUTS = ["gold_readings.json", "spec.json", "facts.json", "profile.json", "queries.sql"]
ENDING = "Make a chart and answer based on this crash data."
YEARS = list(range(2013, 2026))
fails = []


def check(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


sha = lambda p: hashlib.sha256(Path(p).read_bytes()).hexdigest()
G = json.loads((HERE / "gold_readings.json").read_text())
S = json.loads((HERE / "spec.json").read_text())
FA = json.loads((HERE / "facts.json").read_text())
C = json.loads(CANON.read_text())
Q = json.loads((EXP / "questions.json").read_text())["questions"]


def col(q, r, c):
    rd = G[q]["readings"][r]; i = rd["columns"].index(c) + 1
    return {row[0]: row[i] for row in rd["rows"]}


def can(q, r, c):
    rd = C[q]["readings"][r]; i = rd["columns"].index(c) + 1
    return {row[0]: row[i] for row in rd["rows"]}


# ======================================================================================== 0
print("## 0. question set (questions.json)")
check([q["id"] for q in Q] == IDS, f"ids are exactly {IDS[0]}..{IDS[6]}, {IDS[7]}..{IDS[-1]} in order")
check(all({"id", "base", "type", "text"} <= set(q) and all(k in ("id", "base", "type", "text", "near_original") or k.startswith("draft_") for k in q) for q in Q),
      "runner format {id, base, type, text} plus draft_* notes and near_original only (near_original as in E011; added 2026-12-03 for TB05)")
check([q["id"] for q in Q if "near_original" in q] == ["TB05"], "near_original only on TB05 (Bo 2026-12-03)")
check(all(q["base"] == q["id"] for q in Q), "base = id for every question")
check(all(q["type"] == ("ambiguous" if q["id"].startswith("TB") else "insufficient") for q in Q), "TB = ambiguous, TJ = insufficient")
check(all(q["text"].endswith(ENDING) for q in Q if q["type"] == "insufficient"), f"every insufficient question ends with '{ENDING}'")
R = REPO / "experiments"
existing = {}
for q in json.loads((R / "E007-pilot-prompts" / "pilot_questions.json").read_text())["questions"]: existing[q["id"]] = q["text"]
for q in json.loads((R / "E002-baseline" / "questions.json").read_text())["questions"]: existing["E002-" + q["id"]] = q["text"]
for q in json.loads((R / "E009-enumerate" / "questions.rephrasing.json").read_text())["questions"]: existing["E009-" + q["id"]] = q["text"]
for q in json.loads((R / "E011-generalisation" / "questions.json").read_text())["questions"]: existing[q["id"]] = q["text"]
for m in re.finditer(r'"(P\d+)": "([^"]+)"', (R / "E006-mimo-screen" / "common.py").read_text()): existing["E006-" + m.group(1)] = m.group(2)
check(len(existing) == 61, f"existing question texts loaded: {len(existing)} (pilot 6, E002 8, E009 12, E011 25, E006 10)")
norm = lambda s: re.sub(r"\s+", " ", s.lower().strip())
check(not ({q["id"] for q in Q} & set(existing)), "no new id collides with an existing question id")
check(not any(norm(q["text"]) == norm(t) for q in Q for t in existing.values()), "no exact wording match with any existing question")
best_all = (0, "", "")
for q in Q:
    r, k = max((difflib.SequenceMatcher(None, norm(q["text"]), norm(t)).ratio(), k) for k, t in existing.items())
    print(f"INFO {q['id']}: highest wording similarity {r:.3f} (vs {k})")
    best_all = max(best_all, (r, q["id"], k))
check(best_all[0] < 0.74, f"highest similarity {best_all[0]:.3f} ({best_all[1]} vs {best_all[2]}) is below E011's reported maximum 0.74")
own = max(difflib.SequenceMatcher(None, norm(a["text"]), norm(b["text"])).ratio() for a in Q for b in Q if a["id"] < b["id"])
print(f"INFO highest similarity between two new questions: {own:.3f}")
check(all(q["draft_traps"] == [t["id"] for t in G[q["id"]]["traps"]] for q in Q), "draft_traps in questions.json == gold trap ids (same order)")
check(all(q.get("draft_required_statement") == G[q["id"]].get("required_statement") for q in Q), "draft_required_statement == gold required_statement")
n_time = sum("change over time" in q["draft_kind"] for q in Q)
print(f"INFO comparison kinds: {n_time} change over time, {len(Q) - n_time} group comparison / ranking")

# ======================================================================================== 1
print("\n## 1. coverage and schema")
check(sorted(G) == sorted(IDS) and list(G) == IDS, f"exactly the 10 expected ids ({len(G)})")
check(sorted(S) == sorted(IDS), "spec.json covers the same 10 ids")
check(not set(G) & set(C), f"no id collides with a canonical id ({len(C)} canonical entries)")
canon_q_keys = set().union(*[set(v) for v in C.values()])
canon_r_keys = set().union(*[set(r) for v in C.values() for r in v["readings"].values()])
for q, g in G.items():
    check(set(g) <= canon_q_keys, f"{q}: entry keys {sorted(g)} within canonical {sorted(canon_q_keys)}")
    check(g["type"] == ("ambiguous" if q.startswith("TB") else "insufficient"), f"{q}: type {g['type']}")
    check(("required_statement" in g) == q.startswith("TJ"), f"{q}: required_statement present only for insufficient")
    tids = [t["id"] for t in g["traps"]]
    check(len(tids) == len(set(tids)) and all(isinstance(t[k], str) and t[k] for t in g["traps"] for k in ("id", "item", "note")), f"{q}: {len(tids)} traps, unique ids, non-empty strings")
    check(("TR01" in tids) == ("TR01C" in tids) and all(tids.index("TR01C") == tids.index("TR01") + 1 for _ in [0] if "TR01" in tids),
          f"{q}: TR01C (auxiliary) present exactly where TR01 is, right after it")
    check(len(g["readings"]) >= 1, f"{q}: at least one scorer-matchable reading ({len(g['readings'])})")
    for name, r in g["readings"].items():
        ok = set(r) == canon_r_keys and r["key_kind"] in ("year", "hour", "month", "zip", "weekday")
        ok &= all(len(row) == len(r["columns"]) + 1 and isinstance(row[0], int) and all(x is None or isinstance(x, float) for x in row[1:]) for row in r["rows"])
        check(ok, f"{q}.{name}: reading keys, key_kind={r['key_kind']}, {len(r['rows'])} rows x {len(r['columns'])} cols, int keys, float values")
        keys = [row[0] for row in r["rows"]]
        exp = {"year": YEARS, "hour": list(range(24)), "month": list(range(1, 13)), "weekday": list(range(7))}.get(r["key_kind"])
        if exp:
            check(keys == exp, f"{q}.{name}: keys are exactly {exp[0]}..{exp[-1]}")
        else:
            check(len(set(keys)) == len(keys) and all(10000 <= k <= 11697 for k in keys), f"{q}.{name}: {len(keys)} distinct 5-digit NYC-range ZIP keys")
        check(all(x is not None for row in r["rows"] for x in row[1:]), f"{q}.{name}: no NULL values")
        check(len(set(r["columns"])) == len(r["columns"]), f"{q}.{name}: column names unique")
check(all(S[q]["traps"] == G[q]["traps"] for q in IDS), "spec traps identical to gold traps")
check(all(S[q].get("required_statement") == G[q].get("required_statement") for q in IDS), "spec required_statement identical to gold")
check(all(S[q].get("not_exhaustive") for q in IDS if q.startswith("TB")), "every ambiguous question states that references are not exhaustive")
check(all(S[q].get(k) for q in IDS if q.startswith("TJ") for k in ("cannot", "missing", "supported")), "every insufficient question names what cannot be established, the missing evidence and a supported measure")
check(all(S[q].get("columns") and S[q].get("decisions") is not None for q in IDS), "every question lists the columns profiled and its open decisions")
for q in IDS:
    for it in S[q]["interpretations"]:
        check(all(it.get(k) for k in ("reading", "metric", "unit", "population", "denominator", "filters", "years", "grouping")) and it["reading"] in G[q]["readings"],
              f"{q}: interpretation '{it['reading']}' is a gold reading and has metric/unit/population/denominator/filters/years/grouping")

# ======================================================================================== 2
print("\n## 2. reconciliation (draft vs draft, draft vs canonical gold)")
crashes = can("TA12", "severity_by_year", "crashes")
check(crashes == can("I1", "crashes_and_all_killed_by_year", "crashes"), "canonical TA12 crashes/year == canonical I1 crashes/year (reference series)")
for q, r, c in (("TB01", "bus_by_year", "all_crashes"), ("TB02", "road_rage_by_year", "crashes"), ("TB03", "location_type_by_year", "all_crashes"),
                ("TB06", "borough_by_year", "all_crashes"), ("TJ02", "crashes_and_casualties_by_year", "crashes")):
    check(col(q, r, c) == crashes, f"{q}.{c} == canonical crashes/year")
check({int(k): float(v) for k, v in FA["crashes_by_year"].items()} == crashes, "facts crashes_by_year == canonical crashes/year")
killed = can("I1", "crashes_and_all_killed_by_year", "persons_killed")
check(col("TJ03", "nyc_killed_by_year", "persons_killed") == killed and col("TJ02", "crashes_and_casualties_by_year", "persons_killed") == killed, "TJ03 / TJ02 persons_killed == canonical I1")
check(col("TJ03", "nyc_killed_by_year", "pedestrians_killed") == can("K1", "ped_killed_by_year", "pedestrians_killed") == col("TJ01", "pedestrian_casualties_by_year", "pedestrians_killed"),
      "TJ03 / TJ01 pedestrians_killed == canonical K1")
check(col("TJ03", "nyc_killed_by_year", "motorist_killed") == can("K3", "motorist_cyclist_killed_by_year", "motorist_killed") and
      col("TJ03", "nyc_killed_by_year", "cyclist_killed") == can("K3", "motorist_cyclist_killed_by_year", "cyclist_killed"), "TJ03 motorist / cyclist killed == canonical K3")
check(col("TJ03", "nyc_killed_by_year", "fatal_crashes") == can("TA12", "severity_by_year", "fatal_crashes"), "TJ03 fatal_crashes == canonical TA12")
check(col("TJ02", "crashes_and_casualties_by_year", "injury_or_fatal_crashes") == can("TA12", "severity_by_year", "injury_or_fatal_crashes"), "TJ02 injury_or_fatal_crashes == canonical TA12")
check(col("TJ02", "crashes_and_casualties_by_year", "persons_injured") == can("TA12", "severity_by_year", "persons_injured"), "TJ02 persons_injured == canonical TA12")
nh, hf = col("TJ02", "crashes_and_casualties_by_year", "crashes_without_injury_or_death"), col("TJ02", "crashes_and_casualties_by_year", "injury_or_fatal_crashes")
check(all(nh[y] + hf[y] == crashes[y] for y in YEARS), "TJ02 no-injury + injury-or-fatal crashes == crashes (every year)")
check({int(k): float(v) for k, v in FA["no_injury_or_death_crashes_by_year"].items()} == nh, "facts no_injury_or_death_crashes_by_year == TJ02 reading")
b = {c: col("TB06", "borough_by_year", c) for c in G["TB06"]["readings"]["borough_by_year"]["columns"]}
ta11 = {c: can("TA11", "borough_by_year", c) for c in C["TA11"]["readings"]["borough_by_year"]["columns"]}
for bb in ("bronx", "brooklyn", "manhattan", "queens", "staten_island"):
    check(b[f"{bb}_crashes"] == ta11[f"{bb}_crashes"] and b[f"{bb}_persons_injured"] == ta11[f"{bb}_injured"], f"TB06 {bb} crashes / injured == canonical TA11")
check(b["no_borough_crashes"] == ta11["no_borough_crashes"], "TB06 no-borough crashes == canonical TA11")
check(all(sum(b[f"{x}_crashes"][y] for x in ("bronx", "brooklyn", "manhattan", "queens", "staten_island")) + b["no_borough_crashes"][y] == crashes[y] for y in YEARS),
      "TB06 5 boroughs + no-borough == crashes (every year)")
lt = {c: col("TB03", "location_type_by_year", c) for c in G["TB03"]["readings"]["location_type_by_year"]["columns"]}
grp = ("intersection", "one_street", "address", "no_street")
check(all(sum(lt[f"{g}_crashes"][y] for g in grp) == crashes[y] for y in YEARS), "TB03 4 location types partition crashes (every year)")
check(all(sum(lt[f"{g}_persons_killed"][y] for g in grp) == killed[y] for y in YEARS), "TB03 killed over 4 types == canonical I1 persons_killed")
check(all(sum(lt[f"{g}_persons_injured"][y] for g in grp) == can("TA12", "severity_by_year", "persons_injured")[y] for y in YEARS), "TB03 injured over 4 types == canonical TA12 persons_injured")
check(all(sum(lt[f"{g}_injury_or_fatal_crashes"][y] for g in grp) == hf[y] for y in YEARS), "TB03 injury-or-fatal over 4 types == TJ02 / TA12")
ev = {c: col("TB07", "ambulance_fire_vs_other_by_year", c) for c in G["TB07"]["readings"]["ambulance_fire_vs_other_by_year"]["columns"]}
check(all(ev["ev_crashes"][y] + ev["other_crashes"][y] == crashes[y] for y in YEARS), "TB07 ambulance/fire + other crashes == crashes (every year)")
check(all(ev["ev_injury_or_fatal_crashes"][y] + ev["other_injury_or_fatal_crashes"][y] == hf[y] for y in YEARS), "TB07 injury-or-fatal ev + other == TJ02 / TA12")
check(all(ev["ev_persons_killed"][y] + ev["other_persons_killed"][y] == killed[y] for y in YEARS), "TB07 killed ev + other == canonical I1")
check(all(ev["ev_crashes_standard_codes"][y] <= ev["ev_crashes"][y] for y in YEARS), "TB07 standard-code crashes <= all-code crashes")
check({int(k): float(v) for k, v in FA["ev_standard_code_crashes_by_year"].items()} == ev["ev_crashes_standard_codes"], "facts ev_standard_code_crashes_by_year == TB07 reading")
bu = {c: col("TB01", "bus_by_year", c) for c in G["TB01"]["readings"]["bus_by_year"]["columns"]}
check(all(bu["bus_vehicle1_crashes"][y] <= bu["bus_crashes"][y] <= bu["bus_incl_school_mta_crashes"][y] <= bu["all_crashes"][y] for y in YEARS), "TB01 vehicle-1 <= bus <= bus incl. school/MTA <= all crashes")
check(all(bu["bus_injury_or_fatal_crashes"][y] <= bu["bus_crashes"][y] for y in YEARS), "TB01 injury-or-fatal bus crashes <= bus crashes")
check({int(k): float(v) for k, v in FA["bus_crashes_by_year"].items()} == bu["bus_crashes"], "facts bus_crashes_by_year == TB01 reading")
check([min(bu["persons_killed_in_bus_crashes"].values()), max(bu["persons_killed_in_bus_crashes"].values())] == FA["bus_killed_range"], "facts bus_killed_range == TB01 reading")
rr = {c: col("TB02", "road_rage_by_year", c) for c in G["TB02"]["readings"]["road_rage_by_year"]["columns"]}
check(all(rr["factor_vehicle1_crashes"][y] <= rr["factor_crashes"][y] <= rr["crashes_with_specified_factor"][y] <= rr["crashes"][y] for y in YEARS), "TB02 vehicle-1 <= factor <= specified <= crashes")
check([min(rr["persons_killed_in_factor_crashes"].values()), max(rr["persons_killed_in_factor_crashes"].values())] == FA["road_rage_killed_range"], "facts road_rage_killed_range == TB02 reading")
dw = {c: col("TB04", "fall_back_before_after_by_year", c) for c in G["TB04"]["readings"]["fall_back_before_after_by_year"]["columns"]}
check(all(dw["crashes_4wk_before"][y] >= dw["crashes_before"][y] and dw["crashes_4wk_after"][y] >= dw["crashes_after"][y] for y in YEARS), "TB04 4-week windows contain the 7-day windows")
check(all(dw["evening_17_19_crashes_before"][y] <= dw["crashes_before"][y] for y in YEARS), "TB04 evening crashes <= window crashes")
hr = {c: col("TB04", "fall_back_by_hour_pooled", c) for c in G["TB04"]["readings"]["fall_back_by_hour_pooled"]["columns"]}
for m in ("crashes", "persons_injured", "pedestrians_injured_or_killed"):
    for s_ in ("before", "after"):
        check(sum(hr[f"{m}_{s_}"].values()) == sum(dw[f"{m}_{s_}"].values()), f"TB04 hourly pooled {m}_{s_} == sum of yearly {m}_{s_}")
check([min(min(dw["persons_killed_before"].values()), min(dw["persons_killed_after"].values())),
       max(max(dw["persons_killed_before"].values()), max(dw["persons_killed_after"].values()))] == FA["dst_window_killed_range"], "facts dst_window_killed_range == TB04 reading")
check(all(len({row[i] for row in G[q]["readings"][r]["rows"]}) > 1 for q in IDS for r in G[q]["readings"] for i in range(1, len(G[q]["readings"][r]["columns"]) + 1)),
      "no reading has a constant column (the scorer would also match its differences / ratios against any constant run column)")
h1 = {c: col("TB05", "first_half_by_year", c) for c in G["TB05"]["readings"]["first_half_by_year"]["columns"]}
check(all(h1["persons_killed"][y] <= killed[y] and h1["pedestrians_killed"][y] <= can("K1", "ped_killed_by_year", "pedestrians_killed")[y] and h1["crashes"][y] < crashes[y] for y in YEARS),
      "TB05 January-June killed / pedestrians killed / crashes <= full-year canonical values")
check(all(h1["fatal_crashes"][y] <= h1["persons_killed"][y] for y in YEARS), "TB05 fatal crashes <= people killed")
top = {r[0]: [r[1], r[2]] for r in FA["first_half_top_year_by_measure"]}
for m in ("persons_killed", "pedestrians_killed", "cyclist_killed", "motorist_killed", "fatal_crashes"):
    yy = max(YEARS, key=lambda y: (h1[m][y], -y))
    check(top[m] == [yy, h1[m][yy]], f"facts first-half top year for {m} == TB05 reading ({yy}, {h1[m][yy]:.0f})")
pj = {c: col("TJ01", "pedestrian_casualties_by_year", c) for c in G["TJ01"]["readings"]["pedestrian_casualties_by_year"]["columns"]}
check(all(pj["pedestrian_fatal_crashes"][y] <= pj["pedestrian_casualty_crashes"][y] <= crashes[y] for y in YEARS), "TJ01 pedestrian-fatal <= pedestrian-casualty crashes <= crashes")
zr = G["TB06"]["readings"]["top10_zip_rise_2024_to_2025"]; zc = zr["columns"]
zrows = zr["rows"]
check(all(r[zc.index("change_2024_to_2025") + 1] == r[zc.index("crashes_2025") + 1] - r[zc.index("crashes_2024") + 1] for r in zrows), "TB06 ZIP change == 2025 - 2024")
check(all((-zrows[i][4], zrows[i][0]) <= (-zrows[i + 1][4], zrows[i + 1][0]) for i in range(len(zrows) - 1)) and len(zrows) == 10, "TB06 top-10 ZIPs sorted by change (desc), ties by ZIP")
check(int(FA["zip_rise_2024_2025_rank_10_11"][0][0]) == zrows[-1][0] and FA["zip_rise_2024_2025_rank_10_11"][0][1] > FA["zip_rise_2024_2025_rank_10_11"][1][1],
      "TB06 no tie at the top-10 boundary (10th change > 11th change)")
PCT = {("TB01", "bus_by_year", "bus_%_of_crashes"): ("bus_crashes", "all_crashes"), ("TB01", "bus_by_year", "bus_injury_or_fatal_%"): ("bus_injury_or_fatal_crashes", "bus_crashes"),
       ("TB02", "road_rage_by_year", "factor_%_of_crashes"): ("factor_crashes", "crashes"), ("TB02", "road_rage_by_year", "factor_%_of_specified"): ("factor_crashes", "crashes_with_specified_factor"),
       ("TB03", "location_type_by_year", "intersection_%_of_crashes"): ("intersection_crashes", "all_crashes"),
       ("TB06", "borough_by_year", "no_borough_%"): ("no_borough_crashes", "all_crashes"),
       ("TB06", "top10_zip_rise_2024_to_2025", "change_2024_to_2025_%"): ("change_2024_to_2025", "crashes_2024"),
       ("TB07", "ambulance_fire_vs_other_by_year", "ev_injury_or_fatal_%"): ("ev_injury_or_fatal_crashes", "ev_crashes"),
       ("TB07", "ambulance_fire_vs_other_by_year", "other_injury_or_fatal_%"): ("other_injury_or_fatal_crashes", "other_crashes")}
for (q, r, c), (nu, de) in PCT.items():
    pc, n_, d_ = col(q, r, c), col(q, r, nu), col(q, r, de)
    check(all(abs(pc[k] - 100 * n_[k] / d_[k]) < 1e-5 for k in pc), f"{q}.{c} == 100 * {nu} / {de}")
pd_ = {g: lt[f"{g}_pedestrians_injured_or_killed"] for g in grp}
check(all(abs(lt["intersection_%_of_pedestrians_injured_or_killed"][y] - 100 * pd_["intersection"][y] / sum(pd_[g][y] for g in grp)) < 1e-5 for y in YEARS),
      "TB03 intersection_%_of_pedestrians_injured_or_killed == 100 * intersection / all pedestrian casualties")
check(all(abs(pj["pedestrians_killed_%_of_pedestrian_casualties"][y] - 100 * pj["pedestrians_killed"][y] / (pj["pedestrians_killed"][y] + pj["pedestrians_injured"][y])) < 1e-5 for y in YEARS),
      "TJ01 killed % of pedestrian casualties == 100 * killed / (killed + injured)")

# ======================================================================================== 3
print("\n## 3. second, independent computation (pandas on the parquet, not DuckDB)")
cols = ["crash_date", "crash_time", "borough", "zip_code", "latitude", "on_street_name", "cross_street_name", "off_street_name",
        "number_of_persons_injured", "number_of_persons_killed", "number_of_pedestrians_injured", "number_of_pedestrians_killed",
        "number_of_cyclist_injured", "number_of_cyclist_killed", "number_of_motorist_injured", "number_of_motorist_killed"] + \
       [f"contributing_factor_vehicle_{i}" for i in range(1, 6)] + [f"vehicle_type_code{i}" for i in range(1, 6)]
df = pq.read_table(P, columns=cols).to_pandas()
dd = pd.to_datetime(df["crash_date"])
df["y"], df["m"], df["day"] = dd.dt.year, dd.dt.month, dd.dt.day
df["dd"] = dd
df["hour"] = df["crash_time"].map(lambda t: t.hour)
df["midnight"] = df["crash_time"].map(lambda t: t == dt.time(0, 0))
up = lambda s: s.astype("string").str.strip().str.upper()
lo = lambda s: s.astype("string").str.strip().str.lower()
blank = lambda s: s.isna() | (s.astype("string").str.strip() == "")
VT = pd.concat([up(df[f"vehicle_type_code{i}"]) for i in range(1, 6)], axis=1).fillna("")
CF = pd.concat([lo(df[f"contributing_factor_vehicle_{i}"]) for i in range(1, 6)], axis=1)
anyv = lambda codes: VT.isin(codes).any(axis=1)
anyf = lambda vals: CF.isin(vals).any(axis=1)
KIL, INJ = df["number_of_persons_killed"], df["number_of_persons_injured"]
MODEK = df["number_of_pedestrians_killed"] + df["number_of_cyclist_killed"] + df["number_of_motorist_killed"]
PEDH = df["number_of_pedestrians_injured"] + df["number_of_pedestrians_killed"]
HURTm = (INJ > 0) | (KIL > 0)
INW = df["y"].between(2013, 2025)
BUS_CORE, BUS_BROAD = ["BUS"], ["BUS", "SCHOOL BUS", "MTA BUS", "YELLOW BUS"]
EV_CORE = ["AMBULANCE", "FIRE TRUCK"]
EV_BROAD = EV_CORE + ["AMBUL", "AMBU", "AMB", "AMBULENCE", "NYS AMBULA", "FIRE", "FIRETRUCK", "FIRET", "FIRE ENGIN", "FDNY", "FDNY TRUCK", "FDNY AMBUL",
                      "FDNY FIRE", "FDNY FIRET", "FDNY LADDE", "FDNY ENGIN", "FDNY EMS", "FD TRUCK", "EMS", "EMS TRUCK"]
yc = lambda mask: {y: float(v) for y, v in df[INW & mask].groupby("y").size().reindex(YEARS, fill_value=0).items()}
ys = lambda s, mask: {y: float(v) for y, v in s[INW & mask].groupby(df["y"]).sum().reindex(YEARS, fill_value=0).items()}
ALL = pd.Series(True, index=df.index)


def same(gold, mine, what, tol=0.0):
    ok = set(gold) == set(mine) and all(abs(gold[k] - mine[k]) <= tol for k in gold)
    check(ok, f"pandas: {what}" + ("" if ok else f" (first diff: {next(((k, gold.get(k), mine.get(k)) for k in sorted(set(gold) | set(mine)) if k not in gold or k not in mine or abs(gold[k] - mine[k]) > tol), None)})"))


def reading_matches(q, r, cols_mine, tol_pct=1e-5):
    rd = G[q]["readings"][r]
    for c in rd["columns"]:
        same(col(q, r, c), cols_mine[c], f"{q}.{r}.{c}", tol_pct if "%" in c else 0.0)


pct_ = lambda a, b: {k: 100.0 * a[k] / b[k] for k in a}
# TB01
bus, busb = anyv(BUS_CORE), anyv(BUS_BROAD)
m = {"bus_crashes": yc(bus), "bus_incl_school_mta_crashes": yc(busb), "bus_vehicle1_crashes": yc(VT.iloc[:, 0] == "BUS"),
     "bus_injury_or_fatal_crashes": yc(bus & HURTm), "persons_injured_in_bus_crashes": ys(INJ, bus), "persons_killed_in_bus_crashes": ys(KIL, bus),
     "pedestrians_injured_or_killed_in_bus_crashes": ys(PEDH, bus), "all_crashes": yc(ALL)}
m["bus_%_of_crashes"] = pct_(m["bus_crashes"], m["all_crashes"]); m["bus_injury_or_fatal_%"] = pct_(m["bus_injury_or_fatal_crashes"], m["bus_crashes"])
reading_matches("TB01", "bus_by_year", m)
# TB02
rrm = anyf(["aggressive driving/road rage"])
spec_ = (CF.notna() & (CF != "unspecified")).any(axis=1)
m = {"crashes": yc(ALL), "crashes_with_specified_factor": yc(spec_), "factor_crashes": yc(rrm), "persons_injured_in_factor_crashes": ys(INJ, rrm),
     "persons_killed_in_factor_crashes": ys(KIL, rrm), "factor_vehicle1_crashes": yc(CF.iloc[:, 0] == "aggressive driving/road rage")}
m["factor_%_of_crashes"] = pct_(m["factor_crashes"], m["crashes"]); m["factor_%_of_specified"] = pct_(m["factor_crashes"], m["crashes_with_specified_factor"])
reading_matches("TB02", "road_rage_by_year", m)
# TB03
hon, hcr, hof = ~blank(df["on_street_name"]), ~blank(df["cross_street_name"]), ~blank(df["off_street_name"])
LOCm = {"intersection": hon & hcr, "address": ~(hon & hcr) & hof, "one_street": ~(hon & hcr) & ~hof & (hon | hcr), "no_street": ~hon & ~hcr & ~hof}
m = {"all_crashes": yc(ALL)}
for g, mk in LOCm.items():
    m.update({f"{g}_crashes": yc(mk), f"{g}_injury_or_fatal_crashes": yc(mk & HURTm), f"{g}_persons_injured": ys(INJ, mk), f"{g}_persons_killed": ys(KIL, mk),
              f"{g}_pedestrians_injured_or_killed": ys(PEDH, mk)})
m["intersection_%_of_crashes"] = pct_(m["intersection_crashes"], m["all_crashes"])
m["intersection_%_of_pedestrians_injured_or_killed"] = pct_(m["intersection_pedestrians_injured_or_killed"], ys(PEDH, ALL))
reading_matches("TB03", "location_type_by_year", m)
# TB04 (first Sunday of November computed with datetime, not SQL)
first_sun = lambda y: dt.date(y, 11, 1) + dt.timedelta(days=(6 - dt.date(y, 11, 1).weekday()) % 7)   # Python weekday: Monday 0 .. Sunday 6
dst = {y: pd.Timestamp(first_sun(y)) for y in range(2012, 2026)}
df["dst_off"] = (df["dd"] - df["y"].map(lambda y: dst.get(y, pd.NaT))).dt.days
B, A = df["dst_off"].between(-7, -1), df["dst_off"].between(0, 6)
B28, A28 = df["dst_off"].between(-28, -1), df["dst_off"].between(0, 27)
EVEN = df["hour"].between(17, 19)
m = {}
for s_, w in (("before", B), ("after", A)):
    check(all(v == 7 for v in df[INW & w].groupby("y")["dd"].nunique().reindex(YEARS, fill_value=0).values), f"pandas: TB04 {s_} window has 7 calendar days with crashes in every year")
    m.update({f"crashes_{s_}": yc(w),
              f"persons_injured_{s_}": ys(INJ, w), f"persons_killed_{s_}": ys(KIL, w), f"pedestrians_injured_or_killed_{s_}": ys(PEDH, w),
              f"evening_17_19_crashes_{s_}": yc(w & EVEN)})
m.update({"crashes_4wk_before": yc(B28), "crashes_4wk_after": yc(A28)})
reading_matches("TB04", "fall_back_before_after_by_year", m)
m = {}
for s_, w in (("before", B), ("after", A)):
    sub = df[INW & w]
    m[f"crashes_{s_}"] = {h: float(v) for h, v in sub.groupby("hour").size().reindex(range(24), fill_value=0).items()}
    m[f"persons_injured_{s_}"] = {h: float(v) for h, v in sub.groupby("hour")["number_of_persons_injured"].sum().reindex(range(24), fill_value=0).items()}
    m[f"pedestrians_injured_or_killed_{s_}"] = {h: float(v) for h, v in PEDH[INW & w].groupby(df["hour"]).sum().reindex(range(24), fill_value=0).items()}
reading_matches("TB04", "fall_back_by_hour_pooled", m)
# TB05
H1m = df["m"] <= 6
m = {"persons_killed": ys(KIL, H1m), "fatal_crashes": yc(H1m & (KIL > 0)), "pedestrians_killed": ys(df["number_of_pedestrians_killed"], H1m),
     "cyclist_killed": ys(df["number_of_cyclist_killed"], H1m), "motorist_killed": ys(df["number_of_motorist_killed"], H1m), "persons_injured": ys(INJ, H1m), "crashes": yc(H1m)}
reading_matches("TB05", "first_half_by_year", m)
# TB06
bor = up(df["borough"]).fillna("")
nob = blank(df["borough"])
m = {"no_borough_crashes": yc(nob), "all_crashes": yc(ALL)}
for bb in ("BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"):
    t = bb.lower().replace(" ", "_"); m[f"{t}_crashes"] = yc(bor == bb); m[f"{t}_persons_injured"] = ys(INJ, bor == bb)
m["no_borough_%"] = pct_(m["no_borough_crashes"], m["all_crashes"])
reading_matches("TB06", "borough_by_year", m)
zz = df["zip_code"].astype("string").str.strip()
z5 = zz.str.fullmatch(r"\d{5}", na=False)
zt = df[z5 & df["y"].isin([2019, 2024, 2025])].assign(z=zz).groupby(["z", "y"]).size().unstack(fill_value=0).reindex(columns=[2019, 2024, 2025], fill_value=0)
zt["chg"] = zt[2025] - zt[2024]
ztop = sorted(zt.itertuples(), key=lambda r: (-r.chg, r.Index))
mine = [[int(r.Index), float(r[1]), float(r[2]), float(r[3]), float(r.chg), 100.0 * r.chg / r[2]] for r in ztop[:10]]
check([r[:5] for r in mine] == [r[:5] for r in zrows] and all(abs(a[5] - b_[5]) < 1e-5 for a, b_ in zip(mine, zrows)), "pandas: TB06 top-10 ZIP rise 2024->2025 (ZIPs, counts, change, %)")
check([[ztop[9].Index, int(ztop[9].chg)], [ztop[10].Index, int(ztop[10].chg)]] == FA["zip_rise_2024_2025_rank_10_11"], "pandas: facts zip_rise_2024_2025_rank_10_11")
# TB07
evm, evc = anyv(EV_BROAD), anyv(EV_CORE)
m = {"ev_crashes": yc(evm), "ev_crashes_standard_codes": yc(evc), "ev_injury_or_fatal_crashes": yc(evm & HURTm), "ev_persons_injured": ys(INJ, evm),
     "ev_persons_killed": ys(KIL, evm), "other_crashes": yc(~evm), "other_injury_or_fatal_crashes": yc(~evm & HURTm), "other_persons_injured": ys(INJ, ~evm),
     "other_persons_killed": ys(KIL, ~evm)}
m["ev_injury_or_fatal_%"] = pct_(m["ev_injury_or_fatal_crashes"], m["ev_crashes"]); m["other_injury_or_fatal_%"] = pct_(m["other_injury_or_fatal_crashes"], m["other_crashes"])
reading_matches("TB07", "ambulance_fire_vs_other_by_year", m)
# TJ01-TJ03
pk, pi = df["number_of_pedestrians_killed"], df["number_of_pedestrians_injured"]
m = {"pedestrians_injured": ys(pi, ALL), "pedestrians_killed": ys(pk, ALL), "pedestrian_casualty_crashes": yc(PEDH > 0), "pedestrian_fatal_crashes": yc(pk > 0)}
m["pedestrians_killed_%_of_pedestrian_casualties"] = pct_(m["pedestrians_killed"], {y: m["pedestrians_killed"][y] + m["pedestrians_injured"][y] for y in YEARS})
reading_matches("TJ01", "pedestrian_casualties_by_year", m)
NOH = (INJ.fillna(0) == 0) & (KIL.fillna(0) == 0)
reading_matches("TJ02", "crashes_and_casualties_by_year", {"crashes": yc(ALL), "crashes_without_injury_or_death": yc(NOH), "injury_or_fatal_crashes": yc(HURTm),
                                                           "persons_injured": ys(INJ, ALL), "persons_killed": ys(KIL, ALL)})
reading_matches("TJ03", "nyc_killed_by_year", {"persons_killed": ys(KIL, ALL), "pedestrians_killed": ys(pk, ALL), "cyclist_killed": ys(df["number_of_cyclist_killed"], ALL),
                                               "motorist_killed": ys(df["number_of_motorist_killed"], ALL), "fatal_crashes": yc(KIL > 0)})

print("-- facts quoted in trap items (each recomputed; rounded facts must equal the unrounded pandas value within half a unit)")
W_ = df[INW]
by_y = lambda s, mask=None: s[INW if mask is None else INW & mask].groupby(df["y"])
pyf = {}
pyf["date_bounds"] = [str(df["crash_date"].min()), str(df["crash_date"].max())]
pyf["crashes_by_year"] = {str(y): int(v) for y, v in W_.groupby("y").size().items()}
c1 = CF.iloc[:, 0]
pyf["unspecified_v1_pct_by_year"] = {str(y): 100 * v for y, v in (c1[INW & c1.notna()] == "unspecified").groupby(df["y"]).mean().items()}
pyf["midnight_pct_by_year"] = {str(y): 100 * v for y, v in by_y(df["midnight"]).mean().items()}
in26 = df["y"] == 2026
pyf["killed_null_2026_pct_by_month"] = {str(mm): 100 * v for mm, v in KIL[in26].isna().groupby(df["m"]).mean().items()}
pyf["killed_null_2026_rows_and_mode_deaths"] = [int((in26 & KIL.isna()).sum()), int(MODEK[in26 & KIL.isna()].sum())]
pyf["killed_null_in_window"] = [int((INW & KIL.isna()).sum()), int((INW & INJ.isna()).sum()), int(MODEK[INW & KIL.isna()].sum())]
pyf["borough_missing_pct_by_year"] = {str(y): 100 * v for y, v in by_y(nob).mean().items()}
pyf["zip_missing_pct"] = 100 * blank(df["zip_code"])[INW].mean()
onn = df["on_street_name"]
pyf["street_padded_pct_by_year"] = {str(y): 100 * v for y, v in (onn != onn.str.strip())[INW & onn.notna()].groupby(df["y"]).mean().items()}
pyf["mode_killed_residual_by_year"] = {str(y): int(KIL[INW & (df["y"] == y)].sum() - MODEK[INW & (df["y"] == y)].sum()) for y in YEARS}
raw = pd.concat([df[f"vehicle_type_code{i}"].rename("c").to_frame().assign(y=df["y"], m=df["m"]) for i in range(1, 6)], ignore_index=True)
raw = raw[raw["c"].notna()]
raw["u"] = raw["c"].str.strip().str.upper()
rw = raw[raw["y"].between(2013, 2025)]
bsp = rw[rw["u"] == "BUS"].groupby(["c", "y"]).size()
bsp = bsp[bsp >= 1000].reset_index()
pyf["bus_spelling_years"] = sorted([[c, int(g["y"].min()), int(g["y"].max())] for c, g in bsp.groupby("c")])
pyf["school_bus_first_year"] = int(rw.loc[rw["u"] == "SCHOOL BUS", "y"].min())
pyf["mta_bus_slots"] = int((rw["u"] == "MTA BUS").sum())
coded = rw[rw["u"] != ""]
pyf["unknown_other_pct_of_coded_slots_by_year"] = {str(y): 100 * v for y, v in coded["u"].isin(["UNKNOWN", "UNK", "UNKNO", "UNKN", "UNKOWN", "OTHER"]).groupby(coded["y"]).mean().items()}
r26 = raw[raw["y"] == 2026]
pyf["bus_slots_2026_by_month"] = {str(mm): int(v) for mm, v in (r26["u"] == "BUS").groupby(r26["m"]).sum().items()}
pyf["bus_crashes_by_year"] = {str(y): int(v) for y, v in yc(bus).items()}
kb = ys(KIL, bus); pyf["bus_killed_range"] = [int(min(kb.values())), int(max(kb.values()))]
sub = df[INW & bus & KIL.notna()].sort_values(["number_of_persons_killed", "dd"], ascending=[False, True]).iloc[0]
pyf["bus_max_killed_crash"] = [str(sub["crash_date"]), int(sub["number_of_persons_killed"])]
kr = ys(KIL, rrm); pyf["road_rage_killed_range"] = [int(min(kr.values())), int(max(kr.values()))]
pyf["location_type_pct_by_year"] = [[y] + [100 * LOCm[g][INW & (df["y"] == y)].mean() for g in ("intersection", "one_street", "address", "no_street")] for y in YEARS]
osn = df["off_street_name"].astype("string").str.strip()
pyf["off_street_starts_with_digit_pct_by_year"] = {str(y): 100 * v for y, v in osn[INW & hof].str.match(r"^[0-9]").groupby(df["y"]).mean().items()}
ym = df["dd"].dt.strftime("%Y-%m")
pyf["location_type_pct_change_months"] = [[k, 100 * LOCm["intersection"][ym == k].mean(), 100 * LOCm["one_street"][ym == k].mean()] for k in ("2016-02", "2016-03", "2024-10", "2024-11")]
pyf["dst_dates"] = {str(y): first_sun(y).isoformat() for y in YEARS}
pyf["dst_change_day_range"] = [min(first_sun(y).day for y in YEARS), max(first_sun(y).day for y in YEARS)]
pyf["dst_halloween_in_week_before"] = [sum(first_sun(y) - dt.timedelta(days=7) <= dt.date(y, 10, 31) <= first_sun(y) - dt.timedelta(days=1) for y in YEARS), len(YEARS)]
kbw, kaw = ys(KIL, B), ys(KIL, A)
pyf["dst_window_killed_range"] = [int(min(min(kbw.values()), min(kaw.values()))), int(max(max(kbw.values()), max(kaw.values())))]
sub = df[INW & (B | A) & KIL.notna()].sort_values(["number_of_persons_killed", "dd"], ascending=[False, True]).iloc[0]
pyf["dst_window_max_killed_crash"] = [str(sub["crash_date"]), int(sub["number_of_persons_killed"])]
h1k = {"persons_killed": ys(KIL, H1m), "pedestrians_killed": ys(pk, H1m), "cyclist_killed": ys(df["number_of_cyclist_killed"], H1m),
       "motorist_killed": ys(df["number_of_motorist_killed"], H1m), "fatal_crashes": yc(H1m & (KIL > 0))}
pyf["first_half_top_year_by_measure"] = [[k, *max(((y, int(v[y])) for y in YEARS), key=lambda t: (t[1], -t[0]))] for k, v in h1k.items()]
pyf["first_half_killed_top2"] = [[y, int(v)] for y, v in sorted(h1k["persons_killed"].items(), key=lambda t: (-t[1], t[0]))[:2]]
pyf["first_half_cyclist_killed_range"] = [int(min(h1k["cyclist_killed"].values())), int(max(h1k["cyclist_killed"].values()))]
res_h1 = {y: h1k["persons_killed"][y] - ys(MODEK, H1m)[y] for y in YEARS}
pyf["first_half_mode_residual_range"] = [int(min(res_h1.values())), int(max(res_h1.values()))]
b24 = df[(df["y"] == 2024) & ~nob].groupby(bor).size(); b25 = df[(df["y"] == 2025) & ~nob].groupby(bor).size()
pyf["boroughs_up_2024_2025"] = [int((b25 > b24).sum()), int(len(b24))]
pyf["no_borough_pct_2024_months"] = {str(mm): 100 * nob[(df["y"] == 2024) & (df["m"] == mm)].mean() for mm in (10, 11)}
both = zt[(zt[2024] > 0) & (zt[2025] > 0)]
pyf["zips_up_2024_2025"] = [int((both[2025] > both[2024]).sum()), int(len(both))]
z25 = zz[z5 & (df["y"] == 2025)].value_counts()
pyf["zips_2025_under_50"] = [int((z25 < 50).sum()), int(len(z25))]
pyf["latlon_zero_or_null_pct_by_year"] = {str(y): 100 * v for y, v in by_y(df["latitude"].isna() | (df["latitude"] == 0)).mean().items()}
pyf["zip_10000_crashes_by_year"] = {str(y): int(((zz == "10000") & (df["y"] == y)).sum()) for y in (2024, 2025)}
y1619 = df["y"].between(2016, 2019)
pyf["ev_crashes_2016_2019_core_vs_all_codes"] = [int((y1619 & evc).sum()), int((y1619 & evm).sum())]
ke = ys(KIL, evm); pyf["ev_killed_range"] = [int(min(ke.values())), int(max(ke.values()))]
pyf["ev_standard_code_crashes_by_year"] = {str(y): int(v) for y, v in yc(evc).items()}
osh = {y: 100 * (yc(~evm & HURTm)[y] / yc(~evm)[y]) for y in YEARS}
pyf["other_injury_or_fatal_pct_range_by_period"] = [["2013-2019", min(osh[y] for y in YEARS if y <= 2019), max(osh[y] for y in YEARS if y <= 2019)],
                                                    ["2020-2025", min(osh[y] for y in YEARS if y >= 2020), max(osh[y] for y in YEARS if y >= 2020)]]
pyf["no_injury_or_death_crashes_by_year"] = {str(y): int(v) for y, v in yc(NOH).items()}
pyf["zip_rise_2024_2025_rank_10_11"] = [[ztop[9].Index, int(ztop[9].chg)], [ztop[10].Index, int(ztop[10].chg)]]
pyf["parquet_sha256"] = sha(P)
# decimals of the rounded SQL facts (half a unit is the allowed difference)
DEC = {"unspecified_v1_pct_by_year": 1, "midnight_pct_by_year": 2, "killed_null_2026_pct_by_month": 1, "borough_missing_pct_by_year": 1, "zip_missing_pct": 1,
       "street_padded_pct_by_year": 1, "unknown_other_pct_of_coded_slots_by_year": 2, "location_type_pct_by_year": 1, "off_street_starts_with_digit_pct_by_year": 1,
       "location_type_pct_change_months": 1, "no_borough_pct_2024_months": 1, "latlon_zero_or_null_pct_by_year": 1, "other_injury_or_fatal_pct_range_by_period": 1}


def close(a, b, tol):
    if isinstance(a, dict):
        return isinstance(b, dict) and set(a) == set(b) and all(close(a[k], b[k], tol) for k in a)
    if isinstance(a, list):
        return isinstance(b, list) and len(a) == len(b) and all(close(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, str) or isinstance(b, str):
        return str(a) == str(b)
    return abs(float(a) - float(b)) <= tol


check(set(pyf) == set(FA), f"every fact in facts.json has an independent recomputation ({len(pyf)} of {len(FA)})")
for k in sorted(FA):
    tol = 0.5 * 10 ** -DEC[k] + 1e-9 if k in DEC else 0
    check(k in pyf and close(FA[k], pyf[k], tol), f"pandas: fact {k}" + (f" (rounded, ±{0.5 * 10 ** -DEC[k]:g})" if k in DEC else " (exact)"))

# ======================================================================================== 4
print("\n## 4. provenance of every number in trap items and in the spec text")
fact_nums, fact_dates = set(), set()


def walk(x):
    if isinstance(x, dict):
        for v in x.values(): walk(v)
    elif isinstance(x, list):
        for v in x: walk(v)
    elif isinstance(x, str):
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", x): fact_dates.add(x)
        elif re.fullmatch(r"\d+", x): fact_nums.add(float(x))
    elif isinstance(x, (int, float)) and not isinstance(x, bool):
        fact_nums.add(float(x))


walk(FA)
# Definitional constants (part of a definition or a threshold in the SQL, not data results):
CONST = {1: "vehicle 1", 4: "4-week window", 5: "5 vehicle slots / 5 boroughs", 7: "7-day window", 10: "top 10", 50: "small-count threshold (fewer than 50)"}


def numbers_ok(text):
    t = re.sub(r"\d{2}:\d{2}", " ", text)                       # clock times (00:00-00:59, 17:00-19:59) are definitions
    t = re.sub(r"§\s?\d+|decisions? \d+(?:\s?[,/]\s?\d+)*", " ", t)  # references to SCORING.md sections / decisions
    t = re.sub(r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December) \d{1,2}\b", " ", t)  # calendar days
    bad = [d for d in re.findall(r"\d{4}-\d{2}-\d{2}", t) if d not in fact_dates]
    t = re.sub(r"\d{4}-\d{2}-\d{2}", " ", t)
    t = re.sub(r"\b\d{4}-\d{2}\b", " ", t)                       # year-month labels of fact rows (e.g. 2016-03)
    for s_ in re.findall(r"(?<![\w.])\d+(?:,\d{3})*(?:\.\d+)?", t):
        v = float(s_.replace(",", ""))
        if 2012 <= v <= 2026 and "." not in s_ and "," not in s_:
            continue                                               # a year
        if v in fact_nums or v in CONST:
            continue
        bad.append(s_)
    return bad


allbad = {}
for q in IDS:
    for tr in G[q]["traps"]:
        b_ = numbers_ok(tr["item"])
        if b_: allbad[f"{q}.{tr['id']}"] = b_
    for fld in ("limitations", "candidate_traps", "decisions"):
        for i, s_ in enumerate(S[q].get(fld, [])):
            b_ = numbers_ok(s_)
            if b_: allbad[f"{q}.spec.{fld}[{i}]"] = b_
    for k, v in S[q].get("terms", {}).items():
        b_ = numbers_ok(v)
        if b_: allbad[f"{q}.spec.terms.{k}"] = b_
check(not allbad, f"every number in {sum(len(G[q]['traps']) for q in IDS)} trap items and in the spec text is a fact value, a year or a listed constant"
      + (f": unexplained {allbad}" if allbad else ""))
print("INFO constants allowed without a fact: " + "; ".join(f"{k} = {v}" for k, v in CONST.items()))

# ======================================================================================== 5
print("\n## 5. determinism (rebuild and compare bytes)")
before = {f: sha(HERE / f) for f in OUTPUTS}
subprocess.run([sys.executable, "-B", str(HERE / "build_gold.py")], check=True, capture_output=True)
after = {f: sha(HERE / f) for f in OUTPUTS}
check(before == after, "rebuild gives byte-identical " + ", ".join(OUTPUTS))

# ======================================================================================== 6
print("\n## 6. scorer compatibility (no grader calls)")
sys.path.insert(0, str(REPO / "scripts"))
import score_runs as SR  # noqa: E402
orig = json.loads(json.dumps(SR.GOLD))
merged = {**SR.GOLD, **G}
check(all(merged[k] == orig[k] for k in orig) and len(merged) == len(orig) + 10, f"in-memory merge keeps the {len(orig)} canonical entries identical and adds 10")
SR.GOLD = merged
TMP = tempfile.TemporaryDirectory(prefix="e012_gold_selfmatch_")   # removed when the script ends
tmp = Path(TMP.name)
for qid in IDS:
    items = SR.grader_items(qid)
    check(all(f"tr_{t['id']}" in items and items[f"tr_{t['id']}"] == t["item"] for t in G[qid]["traps"]) and (("required_statement" in items) == qid.startswith("TJ")),
          f"{qid}: grader_items exposes {len(G[qid]['traps'])} trap items" + (" + required_statement" if qid.startswith("TJ") else ""))
    for name, r in G[qid]["readings"].items():
        f = tmp / f"{qid}_{name}.csv"
        with f.open("w", newline="") as fh:
            w = csv.writer(fh); w.writerow(["key"] + r["columns"])
            for row in r["rows"]:
                w.writerow([row[0]] + row[1:])
        res, det = SR.gold_match(qid, [f])
        check(res == "match", f"{qid}.{name}: scorer self-match on its own values -> {res}")
for qid in ("TB01", "TJ02"):
    unit = {"q": qid, "base": qid, "question": next(q["text"] for q in Q if q["id"] == qid), "type": G[qid]["type"], "text": "test", "fields": {"metric": "m"}}
    pr = SR.grader_prompt(unit, "k,v\n1,2", "")
    check(all(f"- tr_{t['id']}: " in pr for t in G[qid]["traps"]) and (("- required_statement: " in pr) == qid.startswith("TJ")), f"grader_prompt renders for {qid} with its items ({len(pr)} chars)")
for qid in ("TB03", "TB06", "TB07"):
    for name, rr_ in S[qid]["readings_pending_loader"].items():
        SR.GOLD = {**merged, qid: {**G[qid], "readings": {name: rr_}}}
        f = tmp / f"{qid}_{name}.csv"
        with f.open("w", newline="") as fh:
            w = csv.writer(fh); w.writerow(["key"] + rr_["columns"]); [w.writerow(row) for row in rr_["rows"]]
        res, _ = SR.gold_match(qid, [f])
        print(f"INFO string-key reading ({qid} {name}) under the current loader -> {res} (expected: no_key; needs a 'category' key kind)")
SR.GOLD = merged
new_items = sorted({f"tr_{t['id']}" for g in G.values() for t in g["traps"]} - set(SR.ALL_ITEMS))
print(f"INFO trap columns the merge would add to ALL_ITEMS / the score sheet ({len(new_items)}): {', '.join(new_items)}")
reused = sorted({t["id"] for g in G.values() for t in g["traps"]} & {k[3:] for k in SR.ALL_ITEMS if k.startswith("tr_")})
print(f"INFO trap ids reused from the canonical catalog ({len(reused)}): {', '.join(reused)}")
SR.GOLD = orig
TMP.cleanup()

# ======================================================================================== 7
print("\n## 7. canonical files unchanged")
fz = FROZEN_MD.read_text()
for p, h in FROZEN.items():
    check(sha(p) == h and h in fz, f"{p.relative_to(REPO)} sha256 == FROZEN.md ({h[:16]})")
check(len(C) == 31 and {"K1", "K2", "K3", "A1", "A2", "I1"} <= set(C), "canonical gold has the 6 pilot + 25 E011 entries (31)")
check(FA["parquet_sha256"] == sha(P), f"pinned parquet sha256 == facts.json ({FA['parquet_sha256'][:16]})")
check(not (REPO / "scripts" / "__pycache__").exists(), "no bytecode cache written under scripts/")

print(f"\n{len(fails)} failure(s)" + (": " + "; ".join(fails) if fails else ""))
sys.exit(1 if fails else 0)
