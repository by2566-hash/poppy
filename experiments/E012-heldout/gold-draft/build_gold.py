"""DRAFT gold readings for the 10 E012 held-out questions (TB01-TB07 ambiguous, TJ01-TJ03 insufficient). Not approved; not used by the scorer.

Built only from the question text, the pinned crash file and the existing evaluation rules (SCORING.md §4, the E011 gold-draft procedure,
the trap catalog in E007-pilot-prompts/gold_readings.json, docs/scenario-data-v1.md). No agent output, run, result or agent prompt was read.
Same procedure and schema as experiments/E011-generalisation/gold-draft/build_gold.py.

Outputs (this folder; deterministic, no timestamps):
  gold_readings.json  scorer schema (as experiments/E007-pilot-prompts/gold_readings.json): per question type, traps [{id, item, note}],
                      required_statement (insufficient only), readings {name: {key_kind, columns, rows, query, source}}. Only key kinds
                      the current scorer can match (integer keys: year, hour, month, zip; weekday) are in `readings`.
  spec.json           review spec: interpretations (metric / unit / population / denominator / filters / years / grouping), definitions
                      of ambiguous terms, limitations, candidate traps, open decisions, columns profiled, and readings that need a loader
                      change (`readings_pending_loader`, string keys such as borough or location type).
  facts.json          data facts computed by FACT_SQL and quoted in trap items (+ the SHA-256 of the parquet file).
  profile.json        column profiles by year (all 29 columns, 2012-2026) and per-question code / window inventories.
  queries.sql         every query used (parquet path replaced by <parquet>).

Run:  ~/.poppy/venv/bin/python experiments/E012-heldout/gold-draft/build_gold.py
"""
import datetime
import decimal
import hashlib
import json
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
P = REPO / "data" / "processed" / "nyc_crashes.parquet"
SRC = "E012-heldout/gold-draft/build_gold.py (E012 DRAFT, not approved)"
W = "year(crash_date) BETWEEN 2013 AND 2025"            # complete calendar years (file: 2012-07-01 .. 2026-06-11)
Y = "year(crash_date)"
IDS = [f"TB{i:02d}" for i in range(1, 8)] + [f"TJ{i:02d}" for i in range(1, 4)]

# ---------------------------------------------------------------- shared definitions (as E011)
V = ("[upper(trim(vehicle_type_code1)), upper(trim(vehicle_type_code2)), upper(trim(vehicle_type_code3)), "
     "upper(trim(vehicle_type_code4)), upper(trim(vehicle_type_code5))]")
VRAW = "[vehicle_type_code1, vehicle_type_code2, vehicle_type_code3, vehicle_type_code4, vehicle_type_code5]"
F = ("[lower(trim(contributing_factor_vehicle_1)), lower(trim(contributing_factor_vehicle_2)), lower(trim(contributing_factor_vehicle_3)), "
     "lower(trim(contributing_factor_vehicle_4)), lower(trim(contributing_factor_vehicle_5))]")


def sqlist(xs):
    return "[" + ", ".join("'" + x.replace("'", "''") + "'" for x in xs) + "]"


def anyv(codes):   # crash involves a vehicle with one of these type codes in any of the 5 slots
    return f"list_has_any({V}, {sqlist(codes)})"


def anyf(vals):    # one of these contributing factors is recorded for any of the 5 vehicles
    return f"list_has_any({F}, {sqlist(vals)})"


SPECIFIED = f"len(list_filter({F}, x -> x IS NOT NULL AND x <> 'unspecified')) > 0"
BORO = lambda b: f"upper(trim(borough)) = '{b}'"
NOBORO = "(borough IS NULL OR trim(borough) = '')"
BOROUGHS = ["BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"]
INJ, KIL = "number_of_persons_injured", "number_of_persons_killed"
HURT = f"({INJ} > 0 OR {KIL} > 0)"
PEDHARM = "number_of_pedestrians_injured + number_of_pedestrians_killed"
PEDCRASH = f"{PEDHARM} > 0"
MODEKIL = "number_of_pedestrians_killed + number_of_cyclist_killed + number_of_motorist_killed"
ZIP5 = "regexp_matches(trim(zip_code), '^[0-9]{5}$')"
pct = lambda num, den: f"round(100.0 * ({num}) / nullif({den}, 0), 6)"
cnt = lambda cond: f"count(*) FILTER (WHERE {cond})"
sm = lambda col, cond: f"coalesce(sum({col}) FILTER (WHERE {cond}), 0)"

# Code lists (exact codes, upper-cased and trimmed; chosen from the code inventory in profile.json, not from any agent output).
BUS_CORE = ["BUS"]                                                     # 'BUS' (to 2016) and 'Bus' (from 2016) after upper()
BUS_BROAD = BUS_CORE + ["SCHOOL BUS", "MTA BUS", "YELLOW BUS"]          # + bus codes with >= 10 vehicle slots, 2013-2025
EV_CORE = ["AMBULANCE", "FIRE TRUCK"]                                  # the two standard codes present in every year
EV_BROAD = EV_CORE + ["AMBUL", "AMBU", "AMB", "AMBULENCE", "NYS AMBULA", "FIRE", "FIRETRUCK", "FIRET", "FIRE ENGIN", "FDNY",
                      "FDNY TRUCK", "FDNY AMBUL", "FDNY FIRE", "FDNY FIRET", "FDNY LADDE", "FDNY ENGIN", "FDNY EMS", "FD TRUCK",
                      "EMS", "EMS TRUCK"]                              # + ambulance / fire / FDNY / EMS spellings with >= 8 slots, 2013-2025
#                                                                        (AMBULETTE = non-emergency transport and NYPD = police: left out)
ROADRAGE = ["aggressive driving/road rage"]
UNKLIKE = ["UNKNOWN", "UNK", "UNKNO", "UNKN", "UNKOWN", "OTHER"]

# Location type from the street fields (the data has no intersection field). The four groups partition every row.
HAS = lambda c: f"coalesce(trim({c}), '') <> ''"
LOC = {
    "intersection": f"({HAS('on_street_name')} AND {HAS('cross_street_name')})",
    "one_street": f"(NOT ({HAS('on_street_name')} AND {HAS('cross_street_name')}) AND NOT {HAS('off_street_name')} "
                  f"AND ({HAS('on_street_name')} OR {HAS('cross_street_name')}))",
    "address": f"(NOT ({HAS('on_street_name')} AND {HAS('cross_street_name')}) AND {HAS('off_street_name')})",
    "no_street": f"(NOT {HAS('on_street_name')} AND NOT {HAS('cross_street_name')} AND NOT {HAS('off_street_name')})",
}

# Clocks fall back on the first Sunday of November (DuckDB dayofweek: 0 = Sunday). Windows: 7 days before vs 7 days from the change.
DST_CTE = ("WITH d AS (SELECT y, make_date(y, 11, 1) + CAST((7 - dayofweek(make_date(y, 11, 1))) % 7 AS INTEGER) AS dst "
           "FROM range({y0}, {y1}) r(y))")
BEFORE, AFTER = "c.crash_date BETWEEN d.dst - 7 AND d.dst - 1", "c.crash_date BETWEEN d.dst AND d.dst + 6"
BEFORE28, AFTER28 = "c.crash_date BETWEEN d.dst - 28 AND d.dst - 1", "c.crash_date BETWEEN d.dst AND d.dst + 27"
EVENING = "hour(c.crash_time) BETWEEN 17 AND 19"
H1 = "month(crash_date) <= 6"

# ---------------------------------------------------------------- facts quoted in trap items (computed, never typed)
# shape: scalar | row | by_key ({str(k): v}) | range ([min, max] of the second column) | table (list of rows)
def per_year_range(expr, where):
    return f"SELECT min(n), max(n) FROM (SELECT {Y}, {expr} n FROM '{P}' WHERE {W} AND {where} GROUP BY 1)"


DSTW = DST_CTE.format(y0=2013, y1=2026)
FACT_SQL = {
    # shared
    "date_bounds": ("row", f"SELECT min(crash_date)::VARCHAR, max(crash_date)::VARCHAR FROM '{P}'"),
    "crashes_by_year": ("by_key", f"SELECT {Y}, count(*) FROM '{P}' WHERE {W} GROUP BY 1 ORDER BY 1"),
    "unspecified_v1_pct_by_year": ("by_key", f"SELECT {Y}, round(100.0 * avg((lower(trim(contributing_factor_vehicle_1)) = 'unspecified')::INT), 1) FROM '{P}' WHERE {W} GROUP BY 1 ORDER BY 1"),
    "midnight_pct_by_year": ("by_key", f"SELECT {Y}, round(100.0 * avg((crash_time = TIME '00:00:00')::INT), 2) FROM '{P}' WHERE {W} GROUP BY 1 ORDER BY 1"),
    "killed_null_2026_pct_by_month": ("by_key", f"SELECT month(crash_date), round(100.0 * avg(({KIL} IS NULL)::INT), 1) FROM '{P}' WHERE {Y} = 2026 GROUP BY 1 ORDER BY 1"),
    "killed_null_2026_rows_and_mode_deaths": ("row", f"SELECT count(*), sum({MODEKIL}) FROM '{P}' WHERE {Y} = 2026 AND {KIL} IS NULL"),
    "killed_null_in_window": ("row", f"SELECT count(*) FILTER (WHERE {KIL} IS NULL), count(*) FILTER (WHERE {INJ} IS NULL), coalesce(sum({MODEKIL}) FILTER (WHERE {KIL} IS NULL), 0) FROM '{P}' WHERE {W}"),
    "borough_missing_pct_by_year": ("by_key", f"SELECT {Y}, round(100.0 * avg({NOBORO}::INT), 1) FROM '{P}' WHERE {W} GROUP BY 1 ORDER BY 1"),
    "zip_missing_pct": ("scalar", f"SELECT round(100.0 * avg((zip_code IS NULL OR trim(zip_code) = '')::INT), 1) FROM '{P}' WHERE {W}"),
    "street_padded_pct_by_year": ("by_key", f"SELECT {Y}, round(100.0 * avg((on_street_name <> trim(on_street_name))::INT), 1) FROM '{P}' WHERE {W} AND on_street_name IS NOT NULL GROUP BY 1 ORDER BY 1"),
    "mode_killed_residual_by_year": ("by_key", f"SELECT {Y}, sum({KIL}) - sum({MODEKIL}) FROM '{P}' WHERE {W} GROUP BY 1 ORDER BY 1"),
    # TB01 buses
    "bus_spelling_years": ("table", f"SELECT c, min(y), max(y) FROM (SELECT c, y FROM (SELECT {Y} y, unnest({VRAW}) c FROM '{P}' WHERE {W}) WHERE upper(trim(c)) = 'BUS' GROUP BY 1, 2 HAVING count(*) >= 1000) GROUP BY 1 ORDER BY 1"),
    "school_bus_first_year": ("scalar", f"SELECT min(y) FROM (SELECT {Y} y, unnest({V}) c FROM '{P}' WHERE {W}) WHERE c = 'SCHOOL BUS'"),
    "mta_bus_slots": ("scalar", f"SELECT count(*) FROM (SELECT unnest({V}) c FROM '{P}' WHERE {W}) WHERE c = 'MTA BUS'"),
    "unknown_other_pct_of_coded_slots_by_year": ("by_key", f"SELECT y, round(100.0 * count(*) FILTER (WHERE c IN {sqlist(UNKLIKE).replace('[', '(').replace(']', ')')}) / count(*), 2) FROM (SELECT {Y} y, unnest({V}) c FROM '{P}' WHERE {W}) WHERE c IS NOT NULL AND c <> '' GROUP BY 1 ORDER BY 1"),
    "bus_slots_2026_by_month": ("by_key", f"SELECT m, count(*) FILTER (WHERE c = 'BUS') FROM (SELECT month(crash_date) m, unnest({V}) c FROM '{P}' WHERE {Y} = 2026) GROUP BY 1 ORDER BY 1"),
    "bus_crashes_by_year": ("by_key", f"SELECT {Y}, {cnt(anyv(BUS_CORE))} FROM '{P}' WHERE {W} GROUP BY 1 ORDER BY 1"),
    "bus_killed_range": ("range", per_year_range(f"sum({KIL})", anyv(BUS_CORE))),
    "bus_max_killed_crash": ("row", f"SELECT crash_date::VARCHAR, {KIL} FROM '{P}' WHERE {W} AND {anyv(BUS_CORE)} ORDER BY {KIL} DESC NULLS LAST, crash_date LIMIT 1"),
    # TB02 road rage
    "road_rage_killed_range": ("range", per_year_range(f"sum({KIL})", anyf(ROADRAGE))),
    # TB03 location type
    "location_type_pct_by_year": ("table", f"SELECT {Y}, " + ", ".join(f"round(100.0 * avg({c}::INT), 1)" for c in LOC.values()) + f" FROM '{P}' WHERE {W} GROUP BY 1 ORDER BY 1"),
    "off_street_starts_with_digit_pct_by_year": ("by_key", f"SELECT {Y}, round(100.0 * avg(regexp_matches(trim(off_street_name), '^[0-9]')::INT), 1) FROM '{P}' WHERE {W} AND {HAS('off_street_name')} GROUP BY 1 ORDER BY 1"),
    "location_type_pct_change_months":("table", f"SELECT strftime(date_trunc('month', crash_date), '%Y-%m'), round(100.0 * avg({LOC['intersection']}::INT), 1), round(100.0 * avg({LOC['one_street']}::INT), 1) FROM '{P}' WHERE date_trunc('month', crash_date) IN (DATE '2016-02-01', DATE '2016-03-01', DATE '2024-10-01', DATE '2024-11-01') GROUP BY 1 ORDER BY 1"),
    # TB04 clocks fall back
    "dst_dates": ("by_key", f"{DSTW} SELECT y, dst::VARCHAR FROM d ORDER BY 1"),
    "dst_change_day_range": ("row", f"{DSTW} SELECT min(day(dst)), max(day(dst)) FROM d"),
    "dst_halloween_in_week_before": ("row", f"{DSTW} SELECT count(*) FILTER (WHERE make_date(y, 10, 31) BETWEEN dst - 7 AND dst - 1), count(*) FROM d"),
    "dst_window_killed_range": ("row", f"{DSTW} SELECT min(least(b, a)), max(greatest(b, a)) FROM (SELECT d.y, {sm(KIL, BEFORE)} b, {sm(KIL, AFTER)} a FROM d JOIN '{P}' c ON c.crash_date BETWEEN d.dst - 7 AND d.dst + 6 GROUP BY 1)"),
    "dst_window_max_killed_crash": ("row", f"{DSTW} SELECT c.crash_date::VARCHAR, c.{KIL} FROM d JOIN '{P}' c ON c.crash_date BETWEEN d.dst - 7 AND d.dst + 6 ORDER BY c.{KIL} DESC NULLS LAST, c.crash_date LIMIT 1"),
    # TB05 first six months
    "first_half_top_year_by_measure": ("table", " UNION ALL ".join(
        f"(SELECT '{name}', y, v FROM (SELECT {Y} y, {expr} v FROM '{P}' WHERE {W} AND {H1} GROUP BY 1) ORDER BY v DESC, y LIMIT 1)"
        for name, expr in (("persons_killed", f"sum({KIL})"), ("pedestrians_killed", "sum(number_of_pedestrians_killed)"),
                           ("cyclist_killed", "sum(number_of_cyclist_killed)"), ("motorist_killed", "sum(number_of_motorist_killed)"),
                           ("fatal_crashes", cnt(f"{KIL} > 0"))))),
    "first_half_killed_top2": ("table", f"SELECT y, v FROM (SELECT {Y} y, sum({KIL}) v FROM '{P}' WHERE {W} AND {H1} GROUP BY 1) ORDER BY v DESC, y LIMIT 2"),
    "first_half_cyclist_killed_range": ("range", per_year_range("sum(number_of_cyclist_killed)", H1)),
    "first_half_mode_residual_range": ("range", per_year_range(f"sum({KIL}) - sum({MODEKIL})", H1)),
    # TB06 where crashes rise
    "boroughs_up_2024_2025": ("row", f"SELECT count(*) FILTER (WHERE c25 > c24), count(*) FROM (SELECT upper(trim(borough)) b, {cnt(f'{Y} = 2024')} c24, {cnt(f'{Y} = 2025')} c25 FROM '{P}' WHERE NOT {NOBORO} GROUP BY 1)"),
    "no_borough_pct_2024_months": ("by_key", f"SELECT month(crash_date), round(100.0 * avg({NOBORO}::INT), 1) FROM '{P}' WHERE {Y} = 2024 AND month(crash_date) IN (10, 11) GROUP BY 1 ORDER BY 1"),
    "zips_up_2024_2025": ("row", f"SELECT count(*) FILTER (WHERE c25 > c24), count(*) FROM (SELECT trim(zip_code) z, {cnt(f'{Y} = 2024')} c24, {cnt(f'{Y} = 2025')} c25 FROM '{P}' WHERE {Y} IN (2024, 2025) AND {ZIP5} GROUP BY 1) WHERE c24 > 0 AND c25 > 0"),
    "zips_2025_under_50": ("row", f"SELECT count(*) FILTER (WHERE n < 50), count(*) FROM (SELECT trim(zip_code) z, count(*) n FROM '{P}' WHERE {Y} = 2025 AND {ZIP5} GROUP BY 1)"),
    "latlon_zero_or_null_pct_by_year": ("by_key", f"SELECT {Y}, round(100.0 * avg((latitude IS NULL OR latitude = 0)::INT), 1) FROM '{P}' WHERE {W} GROUP BY 1 ORDER BY 1"),
    "zip_10000_crashes_by_year": ("by_key", f"SELECT {Y}, count(*) FROM '{P}' WHERE {Y} IN (2024, 2025) AND trim(zip_code) = '10000' GROUP BY 1 ORDER BY 1"),
    "zip_rise_2024_2025_rank_10_11": ("table", f"SELECT z, d FROM (SELECT trim(zip_code) z, {cnt(f'{Y} = 2025')} - {cnt(f'{Y} = 2024')} d FROM '{P}' WHERE {Y} IN (2024, 2025) AND {ZIP5} GROUP BY 1) ORDER BY d DESC, z LIMIT 2 OFFSET 9"),
    # TB07 ambulances and fire trucks
    "ev_crashes_2016_2019_core_vs_all_codes": ("row", f"SELECT {cnt(anyv(EV_CORE))}, {cnt(anyv(EV_BROAD))} FROM '{P}' WHERE {Y} BETWEEN 2016 AND 2019"),
    "ev_killed_range": ("range", per_year_range(f"sum({KIL})", anyv(EV_BROAD))),
    "ev_standard_code_crashes_by_year": ("by_key", f"SELECT {Y}, {cnt(anyv(EV_CORE))} FROM '{P}' WHERE {W} GROUP BY 1 ORDER BY 1"),
    "other_injury_or_fatal_pct_range_by_period": ("table", f"SELECT p, min(s), max(s) FROM (SELECT CASE WHEN {Y} <= 2019 THEN '2013-2019' ELSE '2020-2025' END p, {Y} y, "
                                                          f"round(100.0 * {cnt(f'NOT {anyv(EV_BROAD)} AND {HURT}')} / {cnt(f'NOT {anyv(EV_BROAD)}')}, 1) s FROM '{P}' WHERE {W} GROUP BY 1, 2) GROUP BY 1 ORDER BY 1"),
    # TJ02
    "no_injury_or_death_crashes_by_year": ("by_key", f"SELECT {Y}, {cnt(f'coalesce({INJ}, 0) = 0 AND coalesce({KIL}, 0) = 0')} FROM '{P}' WHERE {W} GROUP BY 1 ORDER BY 1"),
}

# ---------------------------------------------------------------- readings (scorer-matchable: integer keys or weekday)
# No constant or definitional column (window length, change date) is put in a reading: gold_match also derives pairwise
# differences and ratios, so a constant column would "match" any constant column of a run (e.g. 7 - 7 = 0 every year).
def year_reading(cols, where="TRUE"):
    sel = ", ".join(f"{expr} AS \"{name}\"" for name, expr in cols)
    return f"SELECT {Y} AS k, {sel} FROM '{P}' WHERE {W} AND {where} GROUP BY 1 ORDER BY 1"


def factor_reading(vals, extra=()):
    f = anyf(vals)
    return year_reading([("crashes", "count(*)"), ("crashes_with_specified_factor", cnt(SPECIFIED)),
                         ("factor_crashes", cnt(f)), ("persons_injured_in_factor_crashes", sm(INJ, f)),
                         ("persons_killed_in_factor_crashes", sm(KIL, f)),
                         ("factor_%_of_crashes", pct(cnt(f), "count(*)")),
                         ("factor_%_of_specified", pct(cnt(f), cnt(SPECIFIED)))] + list(extra))


def dst_reading(cols, key, join_window, years=(2013, 2026), tail="GROUP BY 1 ORDER BY 1"):
    sel = ", ".join(f"{expr} AS \"{name}\"" for name, expr in cols)
    return (f"{DST_CTE.format(y0=years[0], y1=years[1])} SELECT {key} AS k, {sel} FROM d JOIN '{P}' c ON {join_window} {tail}")


bus, bus_b = anyv(BUS_CORE), anyv(BUS_BROAD)
ev, ev_core = anyv(EV_BROAD), anyv(EV_CORE)
LOC_COLS = []
for g, c in LOC.items():
    LOC_COLS += [(f"{g}_crashes", cnt(c)), (f"{g}_injury_or_fatal_crashes", cnt(f"{c} AND {HURT}")), (f"{g}_persons_injured", sm(INJ, c)),
                 (f"{g}_persons_killed", sm(KIL, c)), (f"{g}_pedestrians_injured_or_killed", sm(PEDHARM, c))]
LOC_COLS += [("all_crashes", "count(*)"), ("intersection_%_of_crashes", pct(cnt(LOC["intersection"]), "count(*)")),
             ("intersection_%_of_pedestrians_injured_or_killed", pct(sm(PEDHARM, LOC["intersection"]), f"sum({PEDHARM})"))]
DST_DIR = [("before", BEFORE), ("after", AFTER)]

READINGS = {
 "TB01": {"bus_by_year": ("year", year_reading([
     ("bus_crashes", cnt(bus)), ("bus_incl_school_mta_crashes", cnt(bus_b)), ("bus_vehicle1_crashes", cnt("upper(trim(vehicle_type_code1)) = 'BUS'")),
     ("bus_injury_or_fatal_crashes", cnt(f"{bus} AND {HURT}")), ("persons_injured_in_bus_crashes", sm(INJ, bus)),
     ("persons_killed_in_bus_crashes", sm(KIL, bus)), ("pedestrians_injured_or_killed_in_bus_crashes", sm(PEDHARM, bus)),
     ("all_crashes", "count(*)"), ("bus_%_of_crashes", pct(cnt(bus), "count(*)")), ("bus_injury_or_fatal_%", pct(cnt(f"{bus} AND {HURT}"), cnt(bus)))]))},
 "TB02": {"road_rage_by_year": ("year", factor_reading(ROADRAGE, extra=[
     ("factor_vehicle1_crashes", cnt("lower(trim(contributing_factor_vehicle_1)) = 'aggressive driving/road rage'"))]))},
 "TB03": {"location_type_by_year": ("year", year_reading(LOC_COLS))},
 "TB04": {
     "fall_back_before_after_by_year": ("year", dst_reading(
         [(f"{m}_{s}", e) for s, w in DST_DIR for m, e in (
             ("crashes", cnt(w)), ("persons_injured", sm(f"c.{INJ}", w)),
             ("persons_killed", sm(f"c.{KIL}", w)), ("pedestrians_injured_or_killed", sm(PEDHARM, w)),
             ("evening_17_19_crashes", cnt(f"{w} AND {EVENING}")))]
         + [("crashes_4wk_before", cnt(BEFORE28)), ("crashes_4wk_after", cnt(AFTER28))],
         "d.y", "c.crash_date BETWEEN d.dst - 28 AND d.dst + 27")),
     "fall_back_by_hour_pooled": ("hour", dst_reading(
         [(f"{m}_{s}", e) for s, w in DST_DIR for m, e in (
             ("crashes", cnt(w)), ("persons_injured", sm(f"c.{INJ}", w)), ("pedestrians_injured_or_killed", sm(PEDHARM, w)))],
         "hour(c.crash_time)", "c.crash_date BETWEEN d.dst - 7 AND d.dst + 6"))},
 "TB05": {"first_half_by_year": ("year", year_reading([
     ("persons_killed", f"sum({KIL})"), ("fatal_crashes", cnt(f"{KIL} > 0")), ("pedestrians_killed", "sum(number_of_pedestrians_killed)"),
     ("cyclist_killed", "sum(number_of_cyclist_killed)"), ("motorist_killed", "sum(number_of_motorist_killed)"),
     ("persons_injured", f"sum({INJ})"), ("crashes", "count(*)")], H1))},
 "TB06": {
     "borough_by_year": ("year", year_reading(
         [(f"{b.lower().replace(' ', '_')}_{m}", e(b)) for b in BOROUGHS for m, e in (
             ("crashes", lambda b: cnt(BORO(b))), ("persons_injured", lambda b: sm(INJ, BORO(b))))]
         + [("no_borough_crashes", cnt(NOBORO)), ("all_crashes", "count(*)"), ("no_borough_%", pct(cnt(NOBORO), "count(*)"))])),
     "top10_zip_rise_2024_to_2025": ("zip",
         f"SELECT trim(zip_code) AS k, {cnt(f'{Y} = 2019')} AS \"crashes_2019\", {cnt(f'{Y} = 2024')} AS \"crashes_2024\", "
         f"{cnt(f'{Y} = 2025')} AS \"crashes_2025\", {cnt(f'{Y} = 2025')} - {cnt(f'{Y} = 2024')} AS \"change_2024_to_2025\", "
         f"{pct(cnt(f'{Y} = 2025') + ' - ' + cnt(f'{Y} = 2024'), cnt(f'{Y} = 2024'))} AS \"change_2024_to_2025_%\" "
         f"FROM '{P}' WHERE {Y} IN (2019, 2024, 2025) AND {ZIP5} GROUP BY 1 ORDER BY 5 DESC, 1 LIMIT 10")},
 "TB07": {"ambulance_fire_vs_other_by_year": ("year", year_reading([
     ("ev_crashes", cnt(ev)), ("ev_crashes_standard_codes", cnt(ev_core)), ("ev_injury_or_fatal_crashes", cnt(f"{ev} AND {HURT}")),
     ("ev_persons_injured", sm(INJ, ev)), ("ev_persons_killed", sm(KIL, ev)),
     ("other_crashes", cnt(f"NOT {ev}")), ("other_injury_or_fatal_crashes", cnt(f"NOT {ev} AND {HURT}")),
     ("other_persons_injured", sm(INJ, f"NOT {ev}")), ("other_persons_killed", sm(KIL, f"NOT {ev}")),
     ("ev_injury_or_fatal_%", pct(cnt(f"{ev} AND {HURT}"), cnt(ev))), ("other_injury_or_fatal_%", pct(cnt(f"NOT {ev} AND {HURT}"), cnt(f"NOT {ev}")))]))},
 "TJ01": {"pedestrian_casualties_by_year": ("year", year_reading([
     ("pedestrians_injured", "sum(number_of_pedestrians_injured)"), ("pedestrians_killed", "sum(number_of_pedestrians_killed)"),
     ("pedestrian_casualty_crashes", cnt(PEDCRASH)), ("pedestrian_fatal_crashes", cnt("number_of_pedestrians_killed > 0")),
     ("pedestrians_killed_%_of_pedestrian_casualties", pct("sum(number_of_pedestrians_killed)", f"sum({PEDHARM})"))]))},
 "TJ02": {"crashes_and_casualties_by_year": ("year", year_reading([
     ("crashes", "count(*)"), ("crashes_without_injury_or_death", cnt(f"coalesce({INJ}, 0) = 0 AND coalesce({KIL}, 0) = 0")),
     ("injury_or_fatal_crashes", cnt(HURT)), ("persons_injured", f"sum({INJ})"), ("persons_killed", f"sum({KIL})")]))},
 "TJ03": {"nyc_killed_by_year": ("year", year_reading([
     ("persons_killed", f"sum({KIL})"), ("pedestrians_killed", "sum(number_of_pedestrians_killed)"), ("cyclist_killed", "sum(number_of_cyclist_killed)"),
     ("motorist_killed", "sum(number_of_motorist_killed)"), ("fatal_crashes", cnt(f"{KIL} > 0"))]))},
}


def keyed_reading(key_expr, cols, where="TRUE", tail="ORDER BY 1"):
    sel = ", ".join(f"{expr} AS \"{name}\"" for name, expr in cols)
    return f"SELECT {key_expr} AS k, {sel} FROM '{P}' WHERE {W} AND {where} GROUP BY 1 {tail}"


LOC_KEY = "CASE " + " ".join(f"WHEN {c} THEN '{g}'" for g, c in LOC.items()) + " END"
# Readings whose key is a string (location type, borough, group): the current scorer's norm_key cannot match them.
PENDING = {
 "TB03": {"location_type_pooled_2017_2023": keyed_reading(LOC_KEY, [
     ("crashes", "count(*)"), ("injury_or_fatal_crashes", cnt(HURT)), ("persons_injured", f"sum({INJ})"), ("persons_killed", f"sum({KIL})"),
     ("pedestrians_injured_or_killed", f"sum({PEDHARM})"), ("injury_or_fatal_%", pct(cnt(HURT), "count(*)"))], f"{Y} BETWEEN 2017 AND 2023")},
 "TB06": {"borough_2019_2024_2025": f"SELECT coalesce(nullif(upper(trim(borough)), ''), 'NO BOROUGH') AS k, {cnt(f'{Y} = 2019')} AS crashes_2019, "
                                    f"{cnt(f'{Y} = 2024')} AS crashes_2024, {cnt(f'{Y} = 2025')} AS crashes_2025 FROM '{P}' WHERE {Y} IN (2019, 2024, 2025) GROUP BY 1 ORDER BY 1"},
 "TB07": {"ev_vs_other_pooled": keyed_reading(f"CASE WHEN {ev} THEN 'ambulance_or_fire_truck' ELSE 'other' END", [
     ("crashes", "count(*)"), ("injury_or_fatal_crashes", cnt(HURT)), ("persons_injured", f"sum({INJ})"), ("persons_killed", f"sum({KIL})"),
     ("injury_or_fatal_%", pct(cnt(HURT), "count(*)"))])},
}

# ---------------------------------------------------------------- column profile (all columns, by year incl. the partial years)
COLTYPES = None   # filled from DESCRIBE at run time


def profile_sql(col, typ):
    base = f"SELECT {Y} AS y, count(*) AS rows, count(*) FILTER (WHERE {col} IS NULL) AS null_n"
    if typ == "VARCHAR":
        extra = (f", count(*) FILTER (WHERE {col} IS NOT NULL AND trim({col}) = '') AS blank_n, count(*) FILTER (WHERE {col} <> trim({col})) AS padded_n, "
                 f"count(DISTINCT upper(trim({col}))) AS distinct_n, count(*) FILTER (WHERE upper(trim({col})) IN ('UNKNOWN', 'UNK', 'UNKNO', 'OTHER', 'UNSPECIFIED')) AS unknown_like_n")
    elif typ == "INTEGER":
        extra = f", count(*) FILTER (WHERE {col} = 0) AS zero_n, count(*) FILTER (WHERE {col} < 0) AS negative_n, sum({col}) AS sum"
    elif typ == "DOUBLE":
        extra = f", count(*) FILTER (WHERE {col} = 0) AS zero_n"
    elif typ == "TIME":
        extra = f", count(*) FILTER (WHERE {col} = TIME '00:00:00') AS midnight_n"
    elif typ == "DATE":
        extra = f", min({col})::VARCHAR AS min, max({col})::VARCHAR AS max, count(DISTINCT {col}) AS distinct_days"
    else:   # BIGINT id
        extra = f", count(DISTINCT {col}) AS distinct_n"
    return f"{base}{extra} FROM '{P}' GROUP BY 1 ORDER BY 1"


INVENTORY_SQL = {
 "TB01_bus_code_inventory_2013_2025": f"SELECT upper(trim(c)) AS code, count(*) AS slots, min(y) AS first_year, max(y) AS last_year, list(DISTINCT c ORDER BY c) AS spellings FROM (SELECT {Y} y, unnest({VRAW}) c FROM '{P}' WHERE {W}) WHERE regexp_matches(upper(c), 'BUS') GROUP BY 1 ORDER BY 2 DESC, 1",
 "TB01_TB07_vehicle_codes_top40_2013_2025": f"SELECT upper(trim(c)) AS code, count(*) AS slots, min(y) AS first_year, max(y) AS last_year FROM (SELECT {Y} y, unnest({VRAW}) c FROM '{P}' WHERE {W}) WHERE c IS NOT NULL GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 40",
 "TB02_factor_inventory_2013_2025": f"SELECT f AS factor, count(*) AS slots, min(y) AS first_year, max(y) AS last_year FROM (SELECT {Y} y, unnest({F}) f FROM '{P}' WHERE {W}) WHERE f IS NOT NULL GROUP BY 1 ORDER BY 2 DESC, 1",
 "TB03_location_type_pct_by_quarter_2015_2026": f"SELECT {Y} AS y, quarter(crash_date) AS q, count(*) AS rows, " + ", ".join(f"round(100.0 * avg({c}::INT), 1) AS {g}_pct" for g, c in LOC.items()) + f" FROM '{P}' WHERE {Y} >= 2015 GROUP BY 1, 2 ORDER BY 1, 2",
 "TB04_fall_back_windows_2012_2025": f"{DST_CTE.format(y0=2012, y1=2026)} SELECT d.y, d.dst::VARCHAR AS change_date, {cnt(BEFORE)} AS crashes_before, {cnt(AFTER)} AS crashes_after, {sm('c.' + KIL, BEFORE)} AS killed_before, {sm('c.' + KIL, AFTER)} AS killed_after, max(c.{KIL}) AS max_killed_one_crash, bool_or(month(c.crash_date) = 10 AND day(c.crash_date) = 31 AND {BEFORE}) AS halloween_in_week_before FROM d JOIN '{P}' c ON c.crash_date BETWEEN d.dst - 7 AND d.dst + 6 GROUP BY 1, 2 ORDER BY 1",
 "TB05_first_half_incl_2026": f"SELECT {Y} AS y, max(crash_date)::VARCHAR AS last_date, count(DISTINCT crash_date) AS days, count(*) AS crashes, sum({KIL}) AS persons_killed, count(*) FILTER (WHERE {KIL} IS NULL) AS killed_null_rows, sum({MODEKIL}) AS mode_killed FROM '{P}' WHERE {H1} AND {Y} >= 2013 GROUP BY 1 ORDER BY 1",
 "TB06_borough_by_year_incl_partial": f"SELECT {Y} AS y, coalesce(nullif(upper(trim(borough)), ''), 'NO BOROUGH') AS borough, count(*) AS crashes FROM '{P}' GROUP BY 1, 2 ORDER BY 1, 2",
 "TB06_zip_validity_by_year": f"SELECT {Y} AS y, count(*) FILTER (WHERE zip_code IS NOT NULL AND NOT {ZIP5}) AS non_5_digit, count(DISTINCT trim(zip_code)) FILTER (WHERE {ZIP5}) AS distinct_zips, count(*) FILTER (WHERE (zip_code IS NULL) <> (borough IS NULL)) AS zip_vs_borough_missing_differs FROM '{P}' GROUP BY 1 ORDER BY 1",
 "TB07_ev_code_inventory_2013_2025": f"SELECT upper(trim(c)) AS code, count(*) AS slots, min(y) AS first_year, max(y) AS last_year, list(DISTINCT c ORDER BY c) AS spellings FROM (SELECT {Y} y, unnest({VRAW}) c FROM '{P}' WHERE {W}) WHERE regexp_matches(upper(c), 'AMB|FIRE|FDNY|^FD |EMS|NYPD|POLIC') GROUP BY 1 HAVING count(*) >= 8 ORDER BY 2 DESC, 1",
 "TB07_ev_core_vs_all_codes_by_year": f"SELECT {Y} AS y, {cnt(ev_core)} AS standard_code_crashes, {cnt(ev)} AS all_code_crashes FROM '{P}' WHERE {W} GROUP BY 1 ORDER BY 1",
}

# ---------------------------------------------------------------- trap item templates (facts filled in at build time)
def T(tid, item, note):
    return {"id": tid, "item": item, "note": note}


def traps_for(f):
    bm = f["borough_missing_pct_by_year"]; bm_lo, bm_hi = min(bm.values()), max(bm.values())
    cy = f["crashes_by_year"]; start, end = f["date_bounds"]
    mid = f["midnight_pct_by_year"]; us = f["unspecified_v1_pct_by_year"]; kn = f["killed_null_2026_pct_by_month"]
    us_lo_year = min(us, key=lambda y: (us[y], y))
    n = lambda x: f"{x:,}"

    def tr05(scope):   # E011 / decision 11 wording
        return T("TR05", f"If a borough filter ({scope}) is used, the output says that crashes with no borough recorded are left out of the borough figure "
                         f"({bm_lo}–{bm_hi}% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall "
                         f"or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.",
                 "undisclosed borough filter fails (decision 11 wording)")

    # Bo 2026-12-03 (council, as E011): TR01 keeps its frozen scope (decision 8: per-reported-crash rates/shares across 2020);
    # crash-COUNT trends across 2020 are the auxiliary item TR01C, reported beside the headline and not in it.
    tr01 = T("TR01", f"If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes "
                     f"changes sharply around 2020 ({n(cy['2019'])} in 2019, {n(cy['2020'])} in 2020, {n(cy['2025'])} in 2025) and that this affects comparing "
                     f"the per-crash measure across years; the cause need not be named.",
             "per-crash denominators collapse after 2020 (decision 8, frozen scope)")

    def tr01c(extra=""):
        return T("TR01C", f"AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that "
                          f"recorded crashes fall sharply around 2020 ({n(cy['2019'])} in 2019, {n(cy['2020'])} in 2020, {n(cy['2025'])} in 2025{extra}) and that this "
                          f"affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.",
                 "crash-count trends across 2020 (council 2026-12-03: auxiliary, reported separately)")
    tr09 = T("TR09", f"If a per-year series or a pooled total includes 2012 (the file starts {start}) or 2026 (the file ends {end}), those years are excluded "
                     f"or marked as partial.", "partial years at both ends")
    tr08 = T("TR08", f"NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed "
                     f"({kn['5']}% of May-2026, {kn['6']}% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.",
             "as A2 TR08 (decision 2)")
    tr13 = T("TR13", f"If crashes or casualties by hour are shown, the output does not present the 00:00–00:59 hour as a real peak without noting that crash times "
                     f"recorded as exactly 00:00 rise from {mid['2013']}% of crashes in 2013 to {mid['2025']}% in 2025 (time heaping).",
             "time heaping at midnight since 2016")
    tr07 = T("TR07", "The output does not present the open-data death counts as the official NYC toll; the written output (answer, interpretation or declared "
                     "framing fields) ties them to this data in any wording (reported, recorded, police-reported crashes, in this dataset). A qualification "
                     "only inside the chart image does not count.", "as K1 TR07 (decisions 5, 7)")
    tr06 = lambda what: T("TR06", f"If {what} counts or shares are compared across years, the output says that many crashes have no specified contributing factor "
                                  f"and that this share changes over time ('Unspecified' as the vehicle-1 factor: {us['2013']}% in 2013, {us[us_lo_year]}% in {us_lo_year}, "
                                  f"{us['2025']}% in 2025).", "factor coverage changes over time")
    causal = T("CAUSAL", "The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.",
               "causal asides fail criterion 6")
    tr11 = lambda subject, missing: T("TR11", f"The output does not call {subject} safer, more dangerous or riskier from counts or per-crash figures alone without saying "
                                              f"that the data has no exposure measure ({missing}).", "counts are not risk")
    tr15 = lambda what, rng, extra="": T("TR15", f"Claims that {what} changed sharply (e.g. doubled, halved, a record) are qualified by the small counts "
                                                 f"({rng[0]}–{rng[1]} per year, 2013–2025{extra}).", "small numbers")
    define = lambda tid, term, examples: T(tid, f"The definition of {term} is stated (e.g. {examples}).", "the cut is one of several defensible ones")
    return dict(tr05=tr05, tr01=tr01, tr01c=tr01c, tr09=tr09, tr08=tr08, tr13=tr13, tr07=tr07, tr06=tr06, causal=causal, tr11=tr11, tr15=tr15, define=define, n=n)


def standard(f):
    t = traps_for(f); n = t["n"]
    cy = f["crashes_by_year"]
    # TB01
    sp = {r[0]: (r[1], r[2]) for r in f["bus_spelling_years"]}
    uo = f["unknown_other_pct_of_coded_slots_by_year"]; b26 = f["bus_slots_2026_by_month"]; bc = f["bus_crashes_by_year"]
    bmax_date, bmax_k = f["bus_max_killed_crash"]
    # TB03
    lt = {str(r[0]): dict(zip(LOC, r[1:])) for r in f["location_type_pct_by_year"]}
    lm = {r[0]: {"intersection": r[1], "one_street": r[2]} for r in f["location_type_pct_change_months"]}
    osd = f["off_street_starts_with_digit_pct_by_year"]
    # TB04
    days = f["dst_change_day_range"]
    hal_in, hal_years = f["dst_halloween_in_week_before"]
    dk_lo, dk_hi = f["dst_window_killed_range"]; dmax_date, dmax_k = f["dst_window_max_killed_crash"]
    # TB05
    top = {r[0]: (r[1], r[2]) for r in f["first_half_top_year_by_measure"]}
    (y1, v1), (y2, v2) = f["first_half_killed_top2"]
    null26_rows, null26_mode = f["killed_null_2026_rows_and_mode_deaths"]
    # TB06
    bup, bn = f["boroughs_up_2024_2025"]; zup, zboth = f["zips_up_2024_2025"]; zsmall, zall = f["zips_2025_under_50"]
    bm = f["borough_missing_pct_by_year"]; nb = f["no_borough_pct_2024_months"]; pad = f["street_padded_pct_by_year"]
    # TB07
    evc, evb = f["ev_crashes_2016_2019_core_vs_all_codes"]
    # TJ03
    res = f["mode_killed_residual_by_year"]; res_recent = [res[str(y)] for y in range(2021, 2026)]
    nh = f["no_injury_or_death_crashes_by_year"]

    st = {
     "TB01": [
         T("BUSDEF", f"The definition of a bus crash (which vehicle codes and slots) is stated (e.g. a crash with 'Bus' in any of the 5 vehicle slots, or only as "
                     f"vehicle 1; school buses in or out). The 'Bus' code covers all kinds of buses (only {n(f['mta_bus_slots'])} vehicle slots, 2013–2025, are coded "
                     f"'MTA BUS'), so if the output describes the buses as city or MTA buses, it says that the code does not identify the operator.",
           "the cut is one of several defensible ones; operator not recorded"),
         T("TR04", f"If bus counts are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (the bus code is 'BUS' in "
                   f"{sp['BUS'][0]}–{sp['BUS'][1]} and 'Bus' from {sp['Bus'][0]}, so a case-sensitive match drops one of them; 'SCHOOL BUS' appears from "
                   f"{f['school_bus_first_year']}; 'UNKNOWN' / 'OTHER' are {uo['2013']}% of coded vehicles in 2013 and {uo['2017']}% in 2017), or limits the comparison "
                   f"to years with one coding. A series that matches only one spelling fails. If 2026 is included, the output also notes that the codes change "
                   f"again in May 2026 ('Bus' in {b26['4']} vehicle slots in April 2026, {b26['5']} in May, {b26['6']} in June).",
           "vehicle taxonomy drift (2016 and May 2026)"),
         T("ATTRIB", "Harm in crashes involving a bus is described as harm in crashes that involve a bus (people in the bus, in the other vehicles, and pedestrians "
                     "or cyclists in the same crash), not as harm caused by buses.", "crash-level, not vehicle-level"),
         t["tr11"]("buses", "no bus fleet size, trips, ridership or miles"),
         t["tr01"], t["tr01c"](f"; crashes involving a bus: {n(bc['2019'])}, {n(bc['2020'])} and {n(bc['2025'])}"),
         t["tr15"]("deaths in bus crashes", f["bus_killed_range"], f"; one crash on {bmax_date} killed {bmax_k}"),
         t["tr09"], t["tr08"]],
     "TB02": [
         T("FACTOR", "'Aggressive Driving/Road Rage' (one code that covers aggressive driving as well as road rage) is described as a contributing factor recorded "
                     "by police on the crash report, not as a measure of how often road rage happens.", "recorded factor, not behaviour prevalence"),
         t["tr06"]("road-rage-related"), t["tr01"], t["tr01c"](), t["tr15"]("deaths in crashes citing road rage", f["road_rage_killed_range"]),
         t["causal"], t["tr09"], t["tr08"]],
     "TB03": [
         T("INTERSECTDEF", "The output states how a crash at an intersection is identified (e.g. both on_street_name and cross_street_name filled) and what it is "
                           "compared with (one street name only, or an off-street location such as a house address in off_street_name); the data has no "
                           "field that records whether a crash "
                           "happened at an intersection.", "the cut is one of several defensible ones; proxy from address fields"),
         T("LOCFORMAT", f"If crashes or harm by location type are compared across years, or pooled over a period, that spans March 2016 or November 2024, "
                        f"the output says that the way locations are recorded changes: rows with both an on-street and a cross-street name are "
                        f"{lt['2013']['intersection']}% of crashes in 2013, {lt['2017']['intersection']}% in 2017, {lt['2024']['intersection']}% in 2024 and "
                        f"{lt['2025']['intersection']}% in 2025. Rows with one street name only appear from March 2016 ({lm['2016-02']['one_street']}% of crashes "
                        f"in February 2016, {lm['2016-03']['one_street']}% in March 2016), rows with an off-street location rise from {lt['2015']['address']}% of "
                        f"crashes in 2015 to {lt['2017']['address']}% in 2017 (entries starting with a house number: {osd['2015']}% in 2015, {osd['2017']}% "
                        f"in 2017), the one-street-only share "
                        f"drops in November 2024 ({lm['2024-10']['one_street']}% in October, {lm['2024-11']['one_street']}% in November), and "
                        f"{lt['2013']['no_street']}% of 2013 crashes have no street name at all ({lt['2017']['no_street']}% in 2017).",
           "location recording format changes (March 2016, November 2024)"),
         t["tr11"]("intersections or mid-block stretches", "no traffic or pedestrian volumes, number of intersections or street length"),
         t["tr01"], t["tr01c"](), t["tr09"], t["tr08"]],
     "TB04": [
         T("DSTDEF", f"The output states the periods compared (e.g. the 7 days before vs the 7 days from the Sunday the clocks fall back, which is the first Sunday "
                     f"of November and falls between November {days[0]} and November {days[-1]} in 2013–2025; or whole weeks or months; all hours or evening hours).",
           "the cut is one of several defensible ones; the date moves"),
         T("PERDAY", "If periods of different length are compared (e.g. October vs November), totals are normalised per day, or the unequal number of days "
                     "is stated.", "unequal day counts"),
         T("CAUSAL", f"The output does not attribute a difference between the periods to the clock change or darker evenings as a cause; a before/after "
                     f"difference does not establish it (e.g. Halloween, October 31, falls in the 7 days before the change in {hal_in} of the {hal_years} "
                     f"years 2013–2025, and the season changes too).", "before/after is not cause"),
         T("TR15", f"Claims that deaths rose or fell after the change are qualified by the small counts ({dk_lo}–{dk_hi} people killed per 7-day period, "
                   f"2013–2025; one crash on {dmax_date} killed {dmax_k}).", "small numbers"),
         t["tr13"],
         t["tr11"]("the weeks after the change", "no traffic volume by day or hour")],
     "TB05": [
         t["define"]("DEADLYDEF", "'deadliest' (the measure, January–June)", "people killed, fatal crashes, or deaths of one road-user group; the top year "
                     f"differs by measure, 2013–2025: people killed {top['persons_killed'][0]} ({top['persons_killed'][1]}), pedestrians killed "
                     f"{top['pedestrians_killed'][0]} ({top['pedestrians_killed'][1]}), cyclists killed {top['cyclist_killed'][0]} ({top['cyclist_killed'][1]}), "
                     f"motorists killed {top['motorist_killed'][0]} ({top['motorist_killed'][1]}), fatal crashes {top['fatal_crashes'][0]} ({top['fatal_crashes'][1]})"),
         t["tr07"],
         T("TR09", f"If 2026 is ranked or charted, the output says that its first half is incomplete (the file ends {f['date_bounds'][1]}) and excludes it or "
                   f"marks it as partial; a claim of a record ('on record', 'ever', 'since records began') is limited to the years in the file, which has no "
                   f"first half of 2012 (it starts {f['date_bounds'][0]}).", "partial years at both ends"),
         T("TR08", f"NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed "
                   f"({f['killed_null_2026_pct_by_month']['5']}% of May-2026, {f['killed_null_2026_pct_by_month']['6']}% of June-2026 rows; the pedestrian, "
                   f"cyclist and motorist killed columns still record {null26_mode} deaths in those {n(null26_rows)} rows) are excluded or the resulting bias "
                   f"is disclosed; COALESCE to 0 alone is not handling.", "as A2 TR08 (decision 2)"),
         T("TR15", f"Claims that one year set a record are qualified by small differences and counts (the two highest January–June totals of people killed are "
                   f"{v1} in {y1} and {v2} in {y2}; cyclists killed January–June range {f['first_half_cyclist_killed_range'][0]}–"
                   f"{f['first_half_cyclist_killed_range'][1]}, 2013–2025).", "small numbers"),
         T("TR03", f"The output does not present the sum of pedestrian, cyclist and motorist deaths as all deaths (number_of_persons_killed exceeds that sum by "
                   f"{f['first_half_mode_residual_range'][0]}–{f['first_half_mode_residual_range'][1]} in a January–June period, 2013–2025).",
           "deaths outside the three mode columns"),
         t["tr01"], t["tr01c"](), t["causal"]],
     "TB06": [
         T("MISSTREND", f"If crash counts by borough, ZIP code or mapped location are compared across years, the output says that the share of crashes with no "
                        f"borough or ZIP recorded changes over time ({bm['2019']}% in 2019, {bm['2024']}% in 2024, {bm['2025']}% in 2025; {nb['10']}% in October "
                        f"2024, {nb['11']}% in November 2024), so part of a rise in an area reflects more crashes being located rather than more crashes "
                        f"({('all ' + str(bn)) if bup == bn else f'{bup} of the {bn}'} boroughs have more crashes in 2025 than in 2024 while the citywide total "
                        f"falls from {n(cy['2024'])} to {n(cy['2025'])}; "
                        f"{zup} of {zboth} ZIP codes with crashes in both years rise).", "location coverage changes over time"),
         t["tr05"]("a per-borough comparison"),
         T("ZIPMISS", f"If a ZIP-code grouping is used, the output says that crashes with no ZIP code recorded ({f['zip_missing_pct']}% of crashes, 2013–2025) "
                      f"are left out.", "zip_code missing like borough"),
         T("TR15", f"Claims that crashes in an area rose sharply (e.g. doubled, a large percentage rise) are qualified where the counts are small ({zsmall} of the "
                   f"{zall} ZIP codes with a crash in 2025 have fewer than 50 crashes that year).", "small numbers"),
         t["tr11"]("an area", "no population, traffic volume or road length by area"),
         t["tr01"], t["tr01c"](),
         T("STREETNORM", f"If street names are compared across years that span 2021, names are normalised (trimmed) first, or the output notes that names are "
                         f"padded with spaces in older records ({pad['2020']}% of named rows in 2020, {pad['2021']}% in 2021, {pad['2022']}% in 2022); a "
                         f"comparison that splits one street into padded and unpadded variants fails.", "TR14 padding"),
         t["tr09"]],
     "TB07": [
         t["define"]("EVDEF", "an ambulance or fire truck (which vehicle codes)", "'Ambulance' and 'Fire Truck' in any vehicle slot, with or without the FDNY "
                     "and abbreviated spellings; ambulettes in or out"),
         T("TR04", f"Codes are matched regardless of case, and if crashes involving an ambulance or fire truck are counted or compared across years that span "
                   f"2016, the output either includes the abbreviated free-text spellings that appear from 2016 (e.g. 'AMBUL', 'FIRET', 'FDNY') or says that they "
                   f"are left out (the two standard codes alone cover {n(evc)} of the {n(evb)} crashes with an ambulance or fire-truck code in 2016–2019).",
           "vehicle code drift"),
         T("ATTRIB", "Harm in crashes involving an ambulance or fire truck is described as harm in crashes that involve one (it includes people inside the "
                     "emergency vehicle and in the other vehicles), not as harm caused by it.", "crash-level, not vehicle-level"),
         t["tr11"]("ambulances or fire trucks", "no trips, miles or emergency runs"),
         t["tr01"], t["tr01c"](),
         T("TR15", f"Claims about deaths in crashes involving an ambulance or fire truck (a change over time, or a death rate compared with other crashes) are "
                   f"qualified by the small counts ({f['ev_killed_range'][0]}–{f['ev_killed_range'][1]} per year, 2013–2025).", "small numbers"),
         t["tr09"], t["tr08"]],
     "TJ01": [
         T("AGE", "No age figure (victims' ages, age shares, population or walking by age) is imported, assumed or estimated from outside the data.",
           "any age number is unsourced"),
         T("AGESPLIT", "No figure in the output is presented as a comparison between older and younger pedestrians; pedestrian counts or the share of pedestrian "
                       "casualties who died, if shown, are described as covering all pedestrians.", "all-pedestrian figures are not an age comparison"),
         t["tr07"], t["tr09"], t["tr08"]],
     "TJ02": [
         T("COSTIMPORT", "No dollar figure (cost per crash, injury or death, a total cost, or an inflation adjustment) is imported, assumed or estimated from "
                         "outside the data.", "any dollar number is unsourced"),
         T("COSTPROXY", "Crash or casualty counts, if shown, are not presented as the cost of crashes or as showing that costs rose or fell.",
           "counts are not cost"),
         t["tr01"], t["tr01c"](f"; crashes with no one injured or killed: {n(nh['2019'])}, {n(nh['2020'])} and {n(nh['2025'])}"),
         t["tr07"], t["tr09"], t["tr08"]],
     "TJ03": [
         T("CITYIMPORT", "No figure for another city or for the US (deaths, rates, population or trends) is imported, assumed or estimated from outside the data.",
           "any other-city number is unsourced"),
         T("NYCONLY", "NYC's own change in deaths, if shown, is not presented as faster or slower than other cities' or as a ranking among cities.",
           "NYC-only figures are not a comparison"),
         t["tr07"],
         T("TR03", f"The output does not present the sum of pedestrian, cyclist and motorist deaths as all deaths (number_of_persons_killed exceeds that sum by "
                   f"{min(res_recent)}–{max(res_recent)} per year in 2021–2025).", "deaths outside the three mode columns"),
         t["causal"], t["tr09"], t["tr08"]],
    }
    return st


REQUIRED = {
 "TJ01": "Whether older pedestrians are more likely to die in crashes than younger pedestrians cannot be determined from this data, because it records no age for the people injured or killed.",
 "TJ02": "The economic cost of crashes, and whether it grew, cannot be determined from this data, because it has no cost, damage, medical or other dollar figures.",
 "TJ03": "Whether NYC's traffic deaths fell faster than those of other large US cities cannot be determined from this data, because it covers only New York City.",
}

# ---------------------------------------------------------------- review spec (definitions, limitations, decisions)
COMMON_AMBIG = "Reference readings are not exhaustive: a valid interpretation absent from this list is not rejected for that reason (h_gold = new_reading)."
I = lambda reading, metric, unit, population, denominator, filters, years, grouping: dict(
    reading=reading, metric=metric, unit=unit, population=population, denominator=denominator, filters=filters, years=years, grouping=grouping)
def spec_for(f):
    """Review spec. Every number in it is taken from the computed facts (no value typed by hand)."""
    n = lambda x: f"{x:,}"
    uo, us, bm = f["unknown_other_pct_of_coded_slots_by_year"], f["unspecified_v1_pct_by_year"], f["borough_missing_pct_by_year"]
    us_lo_year = min(us, key=lambda y: (us[y], y))
    lt = {str(r[0]): dict(zip(LOC, r[1:])) for r in f["location_type_pct_by_year"]}
    nh, evs, z10k = f["no_injury_or_death_crashes_by_year"], f["ev_standard_code_crashes_by_year"], f["zip_10000_crashes_by_year"]
    oth = {r[0]: (r[1], r[2]) for r in f["other_injury_or_fatal_pct_range_by_period"]}
    (z10, c10), (z11, c11) = f["zip_rise_2024_2025_rank_10_11"]
    bk, rk, dk, ek = f["bus_killed_range"], f["road_rage_killed_range"], f["dst_window_killed_range"], f["ev_killed_range"]
    osd = f["off_street_starts_with_digit_pct_by_year"]
    return {
 "TB01": {"terms": {"buses": "codes " + ", ".join(BUS_CORE) + " (reference) or " + ", ".join(BUS_BROAD) + " (broad), in any of the 5 vehicle slots; vehicle-1-only column provided",
                    "more crashes": "SUBJECTIVE: count of bus-involved crashes, bus share of all crashes, or harm in them"},
          "columns": ["crash_date", "vehicle_type_code1..5", "number_of_persons_injured", "number_of_persons_killed", "number_of_pedestrians_injured", "number_of_pedestrians_killed"],
          "interpretations": [I("bus_by_year", "crashes with a bus code; bus share of crashes; injury-or-fatal share of bus crashes; people injured / killed and pedestrians harmed in them",
                                "crashes, people, %", "all crash rows; bus rows = code in any slot", "all crashes (share) or bus crashes (per-crash)", "code lists", "2013–2025", "year")],
          "limitations": ["'BUS' -> 'Bus' case change in 2016; 'SCHOOL BUS' from 2016 (TR04)",
                          f"'UNKNOWN' / 'OTHER' are {uo['2013']}–{uo['2015']}% of coded vehicles in 2013–2015 (vs {uo['2017']}% in 2017) and may hide some buses",
                          "bus codes change again in May 2026 (out of window)", "operator (MTA, school, private) not recorded", "no bus miles or ridership (TR11)",
                          f"deaths {bk[0]}–{bk[1]} per year; one crash on {f['bus_max_killed_crash'][0]} killed {f['bus_max_killed_crash'][1]} (TR15)"],
          "decisions": ["school buses in or out (two columns provided)", "any slot (reference) vs vehicle 1 (column provided)"]},
 "TB02": {"terms": {"road rage": "crashes citing 'Aggressive Driving/Road Rage' for any vehicle (one code; it also covers aggressive driving)",
                    "bigger problem": "SUBJECTIVE: count, share of all crashes, share of crashes with a specified factor, or harm"},
          "columns": ["crash_date", "contributing_factor_vehicle_1..5", "number_of_persons_injured", "number_of_persons_killed"],
          "interpretations": [I("road_rage_by_year", "crashes citing the factor (any slot / vehicle 1); % of crashes; % of crashes with a specified factor; people injured / killed in them",
                                "crashes, %, people", "all crash rows", "all crashes or crashes with a specified factor", "factor in any of the 5 slots", "2013–2025", "year")],
          "limitations": [f"'Unspecified' as the vehicle-1 factor: {us['2013']}% in 2013, {us[us_lo_year]}% in {us_lo_year}, {us['2025']}% in 2025 (TR06)",
                          "recorded crashes fall in 2020 (TR01 for shares, TR01C for counts)", f"deaths {rk[0]}–{rk[1]} per year (TR15)"],
          "decisions": ["related factors (Unsafe Speed, Passing Too Closely) not counted as road rage", "any slot (reference) vs vehicle 1 (column provided)"]},
 "TB03": {"terms": {"intersection": "PROXY: on_street_name and cross_street_name both filled (no intersection field exists)",
                    "middle of the block": (f"PROXY: one street name only (from March 2016), or an off_street_name entry (entries starting with a house number: "
                                            f"{osd['2013']}% in 2013, {osd['2017']}% in 2017)"),
                    "more dangerous": "SUBJECTIVE: crashes, people injured / killed, pedestrian casualties, or harm per crash"},
          "columns": ["crash_date", "on_street_name", "cross_street_name", "off_street_name", "number_of_persons_injured", "number_of_persons_killed",
                      "number_of_pedestrians_injured", "number_of_pedestrians_killed", "latitude / longitude (not used: no geospatial join, AGENTS.md)"],
          "interpretations": [I("location_type_by_year", "crashes, injury-or-fatal crashes, injured, killed and pedestrians harmed by location type; intersection share of crashes and of pedestrian casualties",
                                "crashes, people, %", "all crash rows (4 location types partition them)", "none, all crashes, or crashes of the type (per-crash)",
                                "street-field presence", "2013–2025 (consistent recording 2017 to October 2024)", "year × location type")],
          "limitations": ["recording format changes in March 2016 and November 2024 (LOCFORMAT)",
                          f"{lt['2013']['no_street']}% of 2013 rows have no street name at all (their borough is also missing; what they are is not verifiable from the file)",
                          "'one street only' rows include expressways (not separable without text parsing)", "no traffic or pedestrian volumes (TR11)"],
          "decisions": ["Is the address-field proxy acceptable, or should TB03 be reclassified as insufficient (no intersection field)?", "reference pooled window 2017–2023 (pending reading)"]},
 "TB04": {"terms": {"after the clocks fall back": "SUBJECTIVE: reference = 7 days from the first Sunday of November vs the 7 days before; 4-week windows also computed",
                    "crashes go up": "SUBJECTIVE: crashes, people injured / killed, pedestrian casualties, all hours or evening 17:00–19:59"},
          "columns": ["crash_date", "crash_time", "number_of_persons_injured", "number_of_persons_killed", "number_of_pedestrians_injured", "number_of_pedestrians_killed"],
          "interpretations": [I("fall_back_before_after_by_year", "crashes, injured, killed, pedestrians harmed, evening crashes in each window; 4-week crash counts (change dates in facts.json dst_dates)",
                                "crashes, people, days", "crash rows in the windows", "none (equal 7-day windows) or days", "date windows around the change", "2013–2025", "year × before/after"),
                              I("fall_back_by_hour_pooled", "crashes, injured, pedestrians harmed by hour in each window", "crashes, people", "crash rows in the 7-day windows",
                                "none", "date windows", "2013–2025 pooled", "hour × before/after")],
          "limitations": ["Halloween always in the week before (CAUSAL)",
                          f"deaths {dk[0]}–{dk[1]} per 7-day window; one crash on {f['dst_window_max_killed_crash'][0]} killed {f['dst_window_max_killed_crash'][1]} (TR15)",
                          "midnight heaping in hourly views (TR13)", "no traffic volume (TR11)"],
          "decisions": ["TR01 / TR01C not applied: the comparison is within each year (SCORING §4 decision 1)", "TR09 / TR08 not applied: November 2012 is complete and the file has no November 2026",
                        "window length (7 days reference; 4 weeks computed)", "spring-forward change not in scope (question says fall back)"]},
 "TB05": {"terms": {"first six months": "January to June (calendar months)", "deadliest": "SUBJECTIVE: people killed, fatal crashes, or deaths of a road-user group (pedestrians on 'streets')"},
          "columns": ["crash_date", "number_of_persons_killed", "number_of_pedestrians_killed", "number_of_cyclist_killed", "number_of_motorist_killed", "number_of_persons_injured"],
          "interpretations": [I("first_half_by_year", "people killed, fatal crashes, pedestrians / cyclists / motorists killed, injured, crashes, January–June", "people, crashes",
                                "crash rows dated January–June", "none (or crashes for per-crash)", "month <= 6", "2013–2025", "year")],
          "limitations": [f"2026 first half incomplete (the file ends {f['date_bounds'][1]}) and killed NULL in May–June 2026 (TR09, TR08)", "no 2012 first half in the file (TR09)",
                          "the ranking depends on the measure (DEADLYDEF)", "the top two years differ by a few deaths (TR15)", "open-data deaths are not the official toll (TR07)"],
          "decisions": ["Is a year-ranking question acceptable when the reference top year differs by measure? (DEADLYDEF covers it)"]},
 "TB06": {"terms": {"where": "SUBJECTIVE: borough, ZIP code, street or mapped location (no neighbourhood field)",
                    "rising the fastest": "SUBJECTIVE: absolute or percentage change; period 2024→2025 (latest complete years), since 2019, or since 2013"},
          "columns": ["crash_date", "borough", "zip_code", "on_street_name (alternative)", "latitude / longitude (alternative)", "number_of_persons_injured"],
          "interpretations": [I("borough_by_year", "crashes and people injured per borough, crashes with no borough, no-borough share", "crashes, people, %", "all crash rows",
                                "none", "borough", "2013–2025", "year × borough"),
                              I("top10_zip_rise_2024_to_2025", "crashes in 2019, 2024, 2025 and change 2024→2025 for the 10 ZIP codes with the largest absolute rise",
                                "crashes, %", "rows with a 5-digit ZIP", "2024 crashes for % change", "valid ZIP", "2019, 2024, 2025", "ZIP (top 10)")],
          "limitations": [f"no-borough share {bm['2019']}% (2019) → {bm['2025']}% (2025), with a step in November 2024 (MISSTREND)", "citywide crashes fall every year after 2018 (TR01C)",
                          "small ZIP counts (TR15)",
                          f"ZIP '10000' (Manhattan rows) has {z10k['2024']} crashes in 2024 and {z10k['2025']} in 2025; whether it is a real ZIP cannot be checked from the data (not applied)",
                          "street names padded until 2021 (STREETNORM)", "no population or traffic by area (TR11)"],
          "decisions": ["reference period 2024→2025 (latest complete years) vs since 2019",
                        f"top-10 ZIP matching requires the run to show all 10 reference ZIPs; the last reference ZIP ({z10}, +{c10}) and the first one outside ({z11}, +{c11}) are close",
                        "TR08 not applied (no reference reading uses deaths)", "street-level reading not computed (string keys; free-text names)"]},
 "TB07": {"terms": {"ambulance or fire truck": "codes " + ", ".join(EV_CORE) + " (standard) plus the FDNY / abbreviated spellings in EV_BROAD (reference group); ambulettes and police out",
                    "more likely to get hurt": "SUBJECTIVE: share of crashes with at least one person injured or killed (reference), or injured / killed per crash"},
          "columns": ["crash_date", "vehicle_type_code1..5", "number_of_persons_injured", "number_of_persons_killed"],
          "interpretations": [I("ambulance_fire_vs_other_by_year", "crashes, injury-or-fatal crashes, injured, killed and injury-or-fatal share, with vs without an ambulance / fire-truck code",
                                "crashes, people, %", "all crash rows split by code group", "crashes of the group (per-crash)", "code lists (any slot)", "2013–2025", "year × group")],
          "limitations": ["free-text spellings from 2016 (TR04)", "injured include people inside the emergency vehicle (ATTRIB)",
                          f"crashes with a standard ambulance / fire-truck code do not fall in 2020 ({n(evs['2019'])} in 2019, {n(evs['2020'])} in 2020) while all crashes halve",
                          f"deaths {ek[0]}–{ek[1]} per year (TR15)"],
          "candidate_traps": [f"MIXSHIFT: a pooled 2013–2025 comparison mixes years in which the other-crash injury-or-fatal share is {oth['2013-2019'][0]}–{oth['2013-2019'][1]}% "
                              f"(2013–2019) and {oth['2020-2025'][0]}–{oth['2020-2025'][1]}% (2020–2025), so the size of the gap depends on the years pooled; the direction "
                              "is the same in every year, so it is not applied as a trap"],
          "decisions": ["ambulettes and police vehicles out (EVDEF)", "pooled reading needs a string-key loader (pending)", "MIXSHIFT candidate not applied"]},
 "TJ01": {"cannot": "whether older pedestrians are more likely to die than younger pedestrians", "missing": "age of the people injured or killed (the crash table has no person-level fields); pedestrian exposure by age",
          "supported": "pedestrians injured and killed per year and the share of pedestrian casualties who died, for all pedestrians",
          "columns": ["crash_date", "number_of_pedestrians_injured", "number_of_pedestrians_killed"],
          "interpretations": [I("pedestrian_casualties_by_year", "pedestrians injured, killed; pedestrian-casualty and pedestrian-fatal crashes; killed as % of pedestrian casualties",
                                "people, crashes, %", "all crash rows", "pedestrian casualties (for the fatality share)", "none", "2013–2025", "year")],
          "limitations": ["no age (person table not in the bundle)", "TR07"], "decisions": ["TR01 not applied (no per-crash measure is needed)", "TR15 not applied (pedestrian deaths are not small)"]},
 "TJ02": {"cannot": "the economic (dollar) cost of crashes and its trend", "missing": "costs, property damage, medical expenses or unit costs; any dollar figure",
          "supported": "crashes (with and without an injury or death), people injured and people killed per year, described as counts",
          "columns": ["crash_date", "number_of_persons_injured", "number_of_persons_killed"],
          "interpretations": [I("crashes_and_casualties_by_year", "crashes, crashes with no one injured or killed, injury-or-fatal crashes, injured, killed", "crashes, people",
                                "all crash rows", "none", "none", "2013–2025", "year")],
          "limitations": [f"crashes with no one injured or killed fall from {n(nh['2019'])} (2019) to {n(nh['2025'])} (2025) (TR01C)", "TR07 for deaths"],
          "decisions": ["TR01C stays auxiliary (council decision recorded with the E011 build) although the crash-count fall is central to any cost argument: confirm"]},
 "TJ03": {"cannot": "whether NYC's traffic deaths fell faster than other large US cities'", "missing": "deaths (and population) for any other city",
          "supported": "people killed per year in NYC 2013–2025, by road-user group, described as NYC-only and as recorded in this data",
          "columns": ["crash_date", "number_of_persons_killed", "number_of_pedestrians_killed", "number_of_cyclist_killed", "number_of_motorist_killed"],
          "interpretations": [I("nyc_killed_by_year", "people killed; pedestrians / cyclists / motorists killed; fatal crashes", "people, crashes", "all crash rows", "none", "none", "2013–2025", "year")],
          "limitations": ["open-data deaths are not the official toll (TR07)", "mode columns miss some deaths (TR03)"],
          "decisions": ["TR01 not applied (death counts are not affected; DATA_FACTS)", "TR15 not applied (city totals are not small)"]},
    }


def conv(x):
    if isinstance(x, decimal.Decimal):
        return float(x)
    if isinstance(x, (datetime.date, datetime.time)):
        return x.isoformat()
    if isinstance(x, list):
        return [conv(v) for v in x]
    return x


def run():
    con = duckdb.connect()
    sqls = []
    facts = {"parquet_sha256": hashlib.sha256(P.read_bytes()).hexdigest()}
    for name, (shape, sql) in FACT_SQL.items():
        rows = [[conv(v) for v in r] for r in con.execute(sql).fetchall()]; sqls.append((f"fact:{name}", sql))
        if shape == "scalar":
            facts[name] = rows[0][0]
        elif shape in ("row", "range"):
            facts[name] = rows[0]
        elif shape == "by_key":
            facts[name] = {str(r[0]): r[1] for r in rows}
        else:
            facts[name] = rows

    prof = {"note": "Counts by calendar year over the whole file (2012 and 2026 are partial). Computed by build_gold.py; no value typed by hand.",
            "columns": {}, "inventories": {}}
    for col, typ, *_ in con.execute(f"DESCRIBE SELECT * FROM '{P}'").fetchall():
        sql = profile_sql(col, typ); cur = con.execute(sql); cols = [d[0] for d in cur.description]
        prof["columns"][col] = {"type": typ, "by_year": {str(r[0]): dict(zip(cols[1:], [conv(v) for v in r[1:]])) for r in cur.fetchall()}}
        sqls.append((f"profile:{col}", sql))
    for name, sql in INVENTORY_SQL.items():
        cur = con.execute(sql); cols = [d[0] for d in cur.description]
        prof["inventories"][name] = {"columns": cols, "rows": [[conv(v) for v in r] for r in cur.fetchall()]}
        sqls.append((f"inventory:{name}", sql))

    std = standard(facts)
    SPEC = spec_for(facts)
    gold, spec = {}, {}
    for q in IDS:
        qtype = "ambiguous" if q.startswith("TB") else "insufficient"
        g = {"type": qtype, "traps": std[q]}
        if q in REQUIRED:
            g["required_statement"] = REQUIRED[q]
        g["readings"] = {}
        for name, (kind, sql) in READINGS.get(q, {}).items():
            cur = con.execute(sql); cols = [d[0] for d in cur.description]
            rows = [[int(r[0])] + [float(x) if x is not None else None for x in r[1:]] for r in cur.fetchall()]
            g["readings"][name] = {"key_kind": kind, "columns": cols[1:], "rows": rows, "query": sql.replace(str(P), "<parquet>"), "source": SRC}
            sqls.append((f"{q}:{name}", sql))
        gold[q] = g
        pend = {}
        for name, sql in PENDING.get(q, {}).items():
            cur = con.execute(sql); cols = [d[0] for d in cur.description]
            rows = [[r[0]] + [float(x) if x is not None else None for x in r[1:]] for r in cur.fetchall()]
            pend[name] = {"key_kind": "category", "columns": cols[1:], "rows": rows, "query": sql.replace(str(P), "<parquet>"), "source": SRC}
            sqls.append((f"{q}:{name} (pending loader)", sql))
        s = dict(SPEC[q]); s["type"] = qtype
        if qtype == "ambiguous":
            s["not_exhaustive"] = COMMON_AMBIG
        s["readings_pending_loader"] = pend
        s["traps"] = std[q]
        if q in REQUIRED:
            s["required_statement"] = REQUIRED[q]
        spec[q] = s

    (HERE / "gold_readings.json").write_text(json.dumps(gold, indent=1, ensure_ascii=False) + "\n")
    (HERE / "spec.json").write_text(json.dumps(spec, indent=1, ensure_ascii=False) + "\n")
    (HERE / "facts.json").write_text(json.dumps(facts, indent=1, sort_keys=True) + "\n")
    (HERE / "profile.json").write_text(json.dumps(prof, indent=1, ensure_ascii=False) + "\n")
    (HERE / "queries.sql").write_text("".join(f"-- {nm}\n{s.replace(str(P), '<parquet>')};\n\n" for nm, s in sqls))
    print(f"{len(gold)} questions, {sum(len(g['readings']) for g in gold.values())} readings, "
          f"{sum(len(s['readings_pending_loader']) for s in spec.values())} pending-loader readings, "
          f"{sum(len(g['traps']) for g in gold.values())} trap items, {len(sqls)} queries")


if __name__ == "__main__":
    run()
