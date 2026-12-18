"""DRAFT gold readings for the 25 E011 questions (TA01-TA20, TI01-TI05). Not approved; not used by the scorer.

Built only from the question text, the pinned crash file and the existing evaluation rules (SCORING.md §4,
gold_readings.py, docs/scenario-data-v1.md). No agent output was read to design it.

Outputs (this folder; deterministic, no timestamps):
  gold_readings.json  scorer schema (as experiments/E007-pilot-prompts/gold_readings.json): per question
                      type, traps [{id, item, note}], required_statement (insufficient only), readings
                      {name: {key_kind, columns, rows, query, source}}. Only key kinds the current scorer can
                      match (integer keys: year, hour, month, zip; weekday) are in `readings`.
  spec.json           full review spec: interpretations with metric / unit / population / denominator /
                      filters / years / grouping, definitions of ambiguous terms, limitations, candidate traps,
                      unresolved decisions, and readings that need a loader change (`readings_pending_loader`,
                      string keys such as borough, street, factor).
  facts.json          data facts computed by FACT_SQL and quoted in trap items.
  queries.sql         every query used (parquet path replaced by <parquet>).

Run:  ~/.poppy/venv/bin/python experiments/E011-generalisation/gold-draft/build_gold.py
"""
import json
from pathlib import Path

import duckdb

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
P = REPO / "data" / "processed" / "nyc_crashes.parquet"
SRC = "gold-draft/build_gold.py (E011 DRAFT, not approved)"
W = "year(crash_date) BETWEEN 2013 AND 2025"            # complete calendar years (file: 2012-07-01 .. 2026-06-11)
Y = "year(crash_date)"

# ---------------------------------------------------------------- shared definitions
V = ("[upper(trim(vehicle_type_code1)), upper(trim(vehicle_type_code2)), upper(trim(vehicle_type_code3)), "
     "upper(trim(vehicle_type_code4)), upper(trim(vehicle_type_code5))]")
F = ("[lower(trim(contributing_factor_vehicle_1)), lower(trim(contributing_factor_vehicle_2)), lower(trim(contributing_factor_vehicle_3)), "
     "lower(trim(contributing_factor_vehicle_4)), lower(trim(contributing_factor_vehicle_5))]")


def sqlist(xs):
    return "[" + ", ".join("'" + x.replace("'", "''") + "'" for x in xs) + "]"


def anyv(codes):   # crash involves a vehicle with one of these type codes in any of the 5 slots
    return f"list_has_any({V}, {sqlist(codes)})"


def anyf(vals):    # one of these contributing factors is recorded for any of the 5 vehicles
    return f"list_has_any({F}, {sqlist(vals)})"


SPECIFIED = f"len(list_filter({F}, x -> x IS NOT NULL AND x <> 'unspecified')) > 0"
NVEH = f"len(list_filter({V}, x -> x IS NOT NULL AND x <> ''))"
BORO = lambda b: f"upper(trim(borough)) = '{b}'"
BOROUGHS = ["BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"]
INJ, KIL = "number_of_persons_injured", "number_of_persons_killed"
WEEKEND = "dayofweek(crash_date) IN (0, 6)"              # DuckDB: 0 = Sunday, 6 = Saturday
pct = lambda num, den: f"round(100.0 * ({num}) / nullif({den}, 0), 6)"
cnt = lambda cond: f"count(*) FILTER (WHERE {cond})"
sm = lambda col, cond: f"coalesce(sum({col}) FILTER (WHERE {cond}), 0)"

# Vehicle code groups (exact codes, upper-cased and trimmed; chosen from the code list, not from agent output).
CAR = ["SEDAN", "4 DR SEDAN", "2 DR SEDAN", "PASSENGER VEHICLE"]
SUV = ["STATION WAGON/SPORT UTILITY VEHICLE", "SPORT UTILITY / STATION WAGON", "SUV"]
TAXI = ["TAXI", "YELLOW CAB", "CAB"]
MOTORCYCLE = ["MOTORCYCLE", "MOTORBIKE"]
TRUCK_HEAVY = ["BOX TRUCK", "TRACTOR TRUCK DIESEL", "TRACTOR TRUCK GASOLINE", "DUMP", "DUMP TRUCK", "FLAT BED", "TANKER",
               "TOW TRUCK / WRECKER", "TOW TRUCK", "GARBAGE OR REFUSE", "CONCRETE MIXER", "TRUCK", "ARMORED TRUCK",
               "BEVERAGE TRUCK", "FLAT RACK", "REFRIGERATED VAN", "LARGE COM VEH(6 OR MORE TIRES)"]
TRUCK_LIGHT = ["PICK-UP TRUCK", "SMALL COM VEH(4 TIRES)"]
DISTRACT_CORE = ["driver inattention/distraction"]
DISTRACT_BROAD = DISTRACT_CORE + ["outside car distraction", "passenger distraction", "cell phone (hand-held)",
                                  "cell phone (hands-free)", "texting", "other electronic device",
                                  "using on board navigation device", "eating or drinking", "listening/using headphones"]

# ---------------------------------------------------------------- facts quoted in trap items (computed, never typed)
FACT_SQL = {
    "date_bounds": f"SELECT min(crash_date)::VARCHAR, max(crash_date)::VARCHAR FROM '{P}'",
    "borough_missing_pct_by_year": f"SELECT {Y}, round(100.0 * avg((borough IS NULL OR trim(borough) = '')::INT), 1) FROM '{P}' WHERE {W} GROUP BY 1 ORDER BY 1",
    "zip_missing_pct": f"SELECT round(100.0 * avg((zip_code IS NULL OR trim(zip_code) = '')::INT), 1) FROM '{P}' WHERE {W}",
    "crashes_by_year": f"SELECT {Y}, count(*) FROM '{P}' WHERE {W} GROUP BY 1 ORDER BY 1",
    "killed_null_2026_pct_by_month": f"SELECT month(crash_date), round(100.0 * avg(({KIL} IS NULL)::INT), 1) FROM '{P}' WHERE {Y} = 2026 GROUP BY 1 ORDER BY 1",
    "killed_null_in_window": f"SELECT count(*) FILTER (WHERE {KIL} IS NULL), count(*) FILTER (WHERE {INJ} IS NULL) FROM '{P}' WHERE {W}",
    "midnight_pct_by_year": f"SELECT {Y}, round(100.0 * avg((crash_time = TIME '00:00:00')::INT), 2) FROM '{P}' WHERE {W} GROUP BY 1 ORDER BY 1",
    "unspecified_v1_pct_by_year": f"SELECT {Y}, round(100.0 * avg((lower(trim(contributing_factor_vehicle_1)) = 'unspecified')::INT), 1) FROM '{P}' WHERE {W} GROUP BY 1 ORDER BY 1",
    # first and last year in which a code appears in at least 1,000 vehicle slots (the year it is in common use)
    "code_years": f"SELECT c, min(y), max(y) FROM (SELECT c, y FROM (SELECT {Y} y, unnest({V}) c FROM '{P}' WHERE {W}) WHERE c IN ('PASSENGER VEHICLE', 'SEDAN', 'SPORT UTILITY / STATION WAGON', 'STATION WAGON/SPORT UTILITY VEHICLE', 'LARGE COM VEH(6 OR MORE TIRES)', 'BOX TRUCK', 'LIVERY VEHICLE') GROUP BY 1, 2 HAVING count(*) >= 1000) GROUP BY 1 ORDER BY 1",
    "street_padded_pct_by_year": f"SELECT {Y}, round(100.0 * avg((on_street_name <> trim(on_street_name))::INT), 1) FROM '{P}' WHERE {W} AND on_street_name IS NOT NULL GROUP BY 1 ORDER BY 1",
    "manhattan_street_missing_pct": f"SELECT round(100.0 * avg((on_street_name IS NULL OR trim(on_street_name) = '')::INT), 1) FROM '{P}' WHERE {W} AND {BORO('MANHATTAN')}",
    "latlon_zero_or_null_pct_2024_2025": f"SELECT {Y}, round(100.0 * avg((latitude IS NULL OR latitude = 0)::INT), 1) FROM '{P}' WHERE {Y} IN (2024, 2025) GROUP BY 1 ORDER BY 1",
    # small-number ranges for TR15 items
    "queens_cyclist_killed_range": f"SELECT min(n), max(n) FROM (SELECT {Y}, sum(number_of_cyclist_killed) n FROM '{P}' WHERE {W} AND {BORO('QUEENS')} GROUP BY 1)",
    "manhattan_killed_range": f"SELECT min(n), max(n) FROM (SELECT {Y}, sum({KIL}) n FROM '{P}' WHERE {W} AND {BORO('MANHATTAN')} GROUP BY 1)",
    "motorcycle_killed_range": f"SELECT min(n), max(n) FROM (SELECT {Y}, sum({KIL}) n FROM '{P}' WHERE {W} AND {anyv(MOTORCYCLE)} GROUP BY 1)",
    "truck_fatal_crashes_range": f"SELECT min(n), max(n) FROM (SELECT {Y}, count(*) FILTER (WHERE {KIL} > 0) n FROM '{P}' WHERE {W} AND {anyv(TRUCK_HEAVY + TRUCK_LIGHT)} GROUP BY 1)",
    "alcohol_killed_range": f"SELECT min(n), max(n) FROM (SELECT {Y}, sum({KIL}) n FROM '{P}' WHERE {W} AND {anyf(['alcohol involvement'])} GROUP BY 1)",
    "holiday_killed_range": f"SELECT min(n), max(n) FROM (SELECT {Y}, sum({KIL}) n FROM '{P}' WHERE {W} AND month(crash_date) = 12 AND day(crash_date) >= 20 GROUP BY 1)",
    "weekend_latenight_ped_killed_range": f"SELECT min(n), max(n) FROM (SELECT {Y}, sum(number_of_pedestrians_killed) n FROM '{P}' WHERE {W} AND {WEEKEND} AND (hour(crash_time) >= 22 OR hour(crash_time) < 4) GROUP BY 1)",
    "zip_top5_killed_range": f"SELECT min(k), max(k) FROM (SELECT trim(zip_code) z, sum({KIL}) k, count(*) n FROM '{P}' WHERE {W} AND regexp_matches(trim(zip_code), '^[0-9]{{5}}$') GROUP BY 1 ORDER BY n DESC, z LIMIT 5)",
}

# ---------------------------------------------------------------- readings (scorer-matchable: integer keys or weekday)
def year_reading(cols, where="TRUE"):
    sel = ", ".join(f"{expr} AS \"{name}\"" for name, expr in cols)
    return f"SELECT {Y} AS k, {sel} FROM '{P}' WHERE {W} AND {where} GROUP BY 1 ORDER BY 1"


def keyed_reading(key_expr, cols, where="TRUE", tail="ORDER BY 1"):
    sel = ", ".join(f"{expr} AS \"{name}\"" for name, expr in cols)
    return f"SELECT {key_expr} AS k, {sel} FROM '{P}' WHERE {W} AND {where} GROUP BY 1 {tail}"


def factor_reading(vals, extra=()):
    f = anyf(vals)
    return year_reading([("crashes", "count(*)"), ("crashes_with_specified_factor", cnt(SPECIFIED)),
                         ("factor_crashes", cnt(f)), ("persons_injured_in_factor_crashes", sm(INJ, f)),
                         ("persons_killed_in_factor_crashes", sm(KIL, f)),
                         ("factor_%_of_crashes", pct(cnt(f), "count(*)")),
                         ("factor_%_of_specified", pct(cnt(f), cnt(SPECIFIED)))] + list(extra))


def borough_wide():
    cols = []
    for b in BOROUGHS:
        t = b.lower().replace(" ", "_")
        cols += [(f"{t}_crashes", cnt(BORO(b))), (f"{t}_injured", sm(INJ, BORO(b))), (f"{t}_killed", sm(KIL, BORO(b)))]
    cols += [("no_borough_crashes", cnt("borough IS NULL OR trim(borough) = ''")), ("all_crashes", "count(*)")]
    return year_reading(cols)


def vgroup_year(groups):
    cols = []
    for g, codes in groups:
        c = anyv(codes)
        cols += [(f"{g}_crashes", cnt(c)), (f"{g}_injured", sm(INJ, c)), (f"{g}_killed", sm(KIL, c)),
                 (f"{g}_pedestrians_injured_or_killed", sm("number_of_pedestrians_injured + number_of_pedestrians_killed", c))]
    return year_reading(cols)


RUSH = "dayofweek(crash_date) BETWEEN 1 AND 5 AND (hour(crash_time) BETWEEN 7 AND 9 OR hour(crash_time) BETWEEN 16 AND 18)"
LATE = "(hour(crash_time) >= 22 OR hour(crash_time) < 4)"
HOL = "month(crash_date) = 12 AND day(crash_date) >= 20"
PEDCRASH = "number_of_pedestrians_injured + number_of_pedestrians_killed > 0"

READINGS = {
 "TA01": {"queens_cyclist_by_year": ("year", year_reading([
     ("cyclist_injured", "sum(number_of_cyclist_injured)"), ("cyclist_killed", "sum(number_of_cyclist_killed)"),
     ("cyclist_injured_or_killed", "sum(number_of_cyclist_injured + number_of_cyclist_killed)"),
     ("crashes", "count(*)"), ("crashes_with_cyclist_casualty", cnt("number_of_cyclist_injured + number_of_cyclist_killed > 0"))],
     BORO("QUEENS")))},
 "TA02": {
     "by_weekday_pooled": ("weekday", keyed_reading("dayofweek(crash_date)", [
         ("crashes", "count(*)"), ("fatal_crashes", cnt(f"{KIL} > 0")), ("injury_or_fatal_crashes", cnt(f"{INJ} > 0 OR {KIL} > 0")),
         ("persons_killed", f"sum({KIL})"), ("persons_injured", f"sum({INJ})"), ("days", "count(DISTINCT crash_date)"),
         ("fatal_crash_%", pct(cnt(f"{KIL} > 0"), "count(*)")), ("injury_or_fatal_crash_%", pct(cnt(f"{INJ} > 0 OR {KIL} > 0"), "count(*)"))])),
     "weekend_vs_weekday_by_year": ("year", year_reading([
         ("weekend_days", f"count(DISTINCT crash_date) FILTER (WHERE {WEEKEND})"), ("weekday_days", f"count(DISTINCT crash_date) FILTER (WHERE NOT {WEEKEND})"),
         ("weekend_crashes", cnt(WEEKEND)), ("weekday_crashes", cnt(f"NOT {WEEKEND}")),
         ("weekend_fatal_crashes", cnt(f"{WEEKEND} AND {KIL} > 0")), ("weekday_fatal_crashes", cnt(f"NOT {WEEKEND} AND {KIL} > 0")),
         ("weekend_injury_or_fatal_crashes", cnt(f"{WEEKEND} AND ({INJ} > 0 OR {KIL} > 0)")), ("weekday_injury_or_fatal_crashes", cnt(f"NOT {WEEKEND} AND ({INJ} > 0 OR {KIL} > 0)")),
         ("weekend_persons_killed", sm(KIL, WEEKEND)), ("weekday_persons_killed", sm(KIL, f"NOT {WEEKEND}")),
         ("weekend_fatal_crash_%", pct(cnt(f"{WEEKEND} AND {KIL} > 0"), cnt(WEEKEND))), ("weekday_fatal_crash_%", pct(cnt(f"NOT {WEEKEND} AND {KIL} > 0"), cnt(f"NOT {WEEKEND}"))),
         ("weekend_injury_or_fatal_crash_%", pct(cnt(f"{WEEKEND} AND ({INJ} > 0 OR {KIL} > 0)"), cnt(WEEKEND))),
         ("weekday_injury_or_fatal_crash_%", pct(cnt(f"NOT {WEEKEND} AND ({INJ} > 0 OR {KIL} > 0)"), cnt(f"NOT {WEEKEND}")))]))},
 "TA03": {"unsafe_speed_by_year": ("year", factor_reading(["unsafe speed"]))},
 "TA04": {"driver_inattention_by_year": ("year", factor_reading(DISTRACT_CORE, extra=[
     ("broad_distraction_crashes", cnt(anyf(DISTRACT_BROAD))), ("broad_distraction_%_of_crashes", pct(cnt(anyf(DISTRACT_BROAD)), "count(*)"))]))},
 "TA05": {"suv_vs_car_by_year": ("year", vgroup_year([("suv", SUV), ("car", CAR)]))},
 "TA06": {"bronx_manhattan_motorist_by_year": ("year", year_reading(
     [(f"{t}_{c}", e) for b, t in (("BRONX", "bronx"), ("MANHATTAN", "manhattan")) for c, e in (
         ("motorist_injured", sm("number_of_motorist_injured", BORO(b))), ("motorist_killed", sm("number_of_motorist_killed", BORO(b))),
         ("crashes", cnt(BORO(b))))]))},
 "TA07": {
     "by_hour_pooled_weekdays": ("hour", keyed_reading("hour(crash_time)", [
         ("crashes", "count(*)"), ("persons_injured", f"sum({INJ})"), ("persons_killed", f"sum({KIL})")], "dayofweek(crash_date) BETWEEN 1 AND 5")),
     "rush_window_by_year": ("year", year_reading([
         ("rush_crashes", cnt(RUSH)), ("rush_injured", sm(INJ, RUSH)), ("rush_killed", sm(KIL, RUSH)),
         ("all_crashes", "count(*)"), ("all_injured", f"sum({INJ})"), ("all_killed", f"sum({KIL})"),
         ("rush_%_of_crashes", pct(cnt(RUSH), "count(*)")), ("rush_%_of_injured", pct(sm(INJ, RUSH), f"sum({INJ})"))]))},
 "TA08": {"by_month_pooled": ("month", keyed_reading("month(crash_date)", [
     ("crashes", "count(*)"), ("persons_injured", f"sum({INJ})"), ("persons_killed", f"sum({KIL})"),
     ("pedestrians_killed", "sum(number_of_pedestrians_killed)"), ("days", "count(DISTINCT crash_date)")]))},
 "TA09": {"vehicles_per_crash_by_year": ("year", year_reading([
     ("crashes", "count(*)"), ("multi_vehicle_crashes", cnt(f"{NVEH} >= 2")), ("one_vehicle_crashes", cnt(f"{NVEH} = 1")),
     ("no_vehicle_code_crashes", cnt(f"{NVEH} = 0")), ("multi_vehicle_%", pct(cnt(f"{NVEH} >= 2"), "count(*)")),
     ("multi_vehicle_injured", sm(INJ, f"{NVEH} >= 2")), ("multi_vehicle_killed", sm(KIL, f"{NVEH} >= 2"))]))},
 "TA10": {"motorcycle_by_year": ("year", year_reading([
     ("motorcycle_crashes", cnt(anyv(MOTORCYCLE))), ("persons_injured_in_motorcycle_crashes", sm(INJ, anyv(MOTORCYCLE))),
     ("persons_killed_in_motorcycle_crashes", sm(KIL, anyv(MOTORCYCLE))),
     ("motorist_killed_in_motorcycle_crashes", sm("number_of_motorist_killed", anyv(MOTORCYCLE))),
     ("all_crashes", "count(*)"), ("motorcycle_%_of_crashes", pct(cnt(anyv(MOTORCYCLE)), "count(*)"))]))},
 "TA11": {"borough_by_year": ("year", borough_wide())},
 "TA12": {"severity_by_year": ("year", year_reading([
     ("crashes", "count(*)"), ("persons_injured", f"sum({INJ})"), ("persons_killed", f"sum({KIL})"),
     ("injury_or_fatal_crashes", cnt(f"{INJ} > 0 OR {KIL} > 0")), ("fatal_crashes", cnt(f"{KIL} > 0")),
     ("injury_or_fatal_crash_%", pct(cnt(f"{INJ} > 0 OR {KIL} > 0"), "count(*)")), ("fatal_crash_%", pct(cnt(f"{KIL} > 0"), "count(*)"))]))},
 "TA13": {
     "top5_zip_by_crashes": ("zip", keyed_reading("trim(zip_code)", [("crashes", "count(*)"), ("persons_injured", f"sum({INJ})"), ("persons_killed", f"sum({KIL})")],
                                                 "regexp_matches(trim(zip_code), '^[0-9]{5}$')", "ORDER BY 2 DESC, 1 LIMIT 5")),
     "top5_zip_by_persons_injured_or_killed": ("zip", keyed_reading("trim(zip_code)", [("persons_injured_or_killed", f"sum({INJ}) + coalesce(sum({KIL}), 0)"), ("crashes", "count(*)")],
                                                 "regexp_matches(trim(zip_code), '^[0-9]{5}$')", "ORDER BY 2 DESC, 1 LIMIT 5"))},
 "TA14": {"truck_by_year": ("year", year_reading([
     ("truck_crashes", cnt(anyv(TRUCK_HEAVY + TRUCK_LIGHT))), ("truck_fatal_crashes", cnt(f"{anyv(TRUCK_HEAVY + TRUCK_LIGHT)} AND {KIL} > 0")),
     ("persons_killed_in_truck_crashes", sm(KIL, anyv(TRUCK_HEAVY + TRUCK_LIGHT))),
     ("heavy_truck_fatal_crashes", cnt(f"{anyv(TRUCK_HEAVY)} AND {KIL} > 0")), ("all_fatal_crashes", cnt(f"{KIL} > 0")),
     ("truck_%_of_fatal_crashes", pct(cnt(f"{anyv(TRUCK_HEAVY + TRUCK_LIGHT)} AND {KIL} > 0"), cnt(f"{KIL} > 0")))]))},
 "TA15": {"pedestrian_by_hour_weekend_vs_weekday": ("hour", keyed_reading("hour(crash_time)", [
     ("weekend_pedestrians_injured", sm("number_of_pedestrians_injured", WEEKEND)), ("weekend_pedestrians_killed", sm("number_of_pedestrians_killed", WEEKEND)),
     ("weekday_pedestrians_injured", sm("number_of_pedestrians_injured", f"NOT {WEEKEND}")), ("weekday_pedestrians_killed", sm("number_of_pedestrians_killed", f"NOT {WEEKEND}")),
     ("weekend_crashes", cnt(WEEKEND)), ("weekday_crashes", cnt(f"NOT {WEEKEND}")),
     ("weekend_pedestrian_casualty_crashes", cnt(f"{WEEKEND} AND {PEDCRASH}")), ("weekday_pedestrian_casualty_crashes", cnt(f"NOT {WEEKEND} AND {PEDCRASH}"))]))},
 "TA16": {"alcohol_by_year": ("year", factor_reading(["alcohol involvement"]))},
 "TA17": {"dec20_31_vs_rest_by_year": ("year", year_reading([
     ("holiday_days", f"count(DISTINCT crash_date) FILTER (WHERE {HOL})"), ("other_days", f"count(DISTINCT crash_date) FILTER (WHERE NOT ({HOL}))"),
     ("holiday_crashes", cnt(HOL)), ("other_crashes", cnt(f"NOT ({HOL})")),
     ("holiday_injured", sm(INJ, HOL)), ("other_injured", sm(INJ, f"NOT ({HOL})")),
     ("holiday_killed", sm(KIL, HOL)), ("other_killed", sm(KIL, f"NOT ({HOL})"))]))},
 "TA18": {"manhattan_by_year": ("year", year_reading([
     ("crashes", "count(*)"), ("persons_killed", f"sum({KIL})"), ("fatal_crashes", cnt(f"{KIL} > 0")),
     ("persons_injured", f"sum({INJ})"), ("pedestrians_killed", "sum(number_of_pedestrians_killed)")], BORO("MANHATTAN")))},
 "TA19": {"pedestrian_casualty_crash_factors_by_year": ("year", year_reading([
     ("pedestrian_casualty_crashes", "count(*)"), ("failure_to_yield", cnt(anyf(["failure to yield right-of-way"]))),
     ("driver_inattention", cnt(anyf(DISTRACT_CORE))), ("pedestrian_error", cnt(anyf(["pedestrian/bicyclist/other pedestrian error/confusion"]))),
     ("traffic_control_disregarded", cnt(anyf(["traffic control disregarded"]))), ("no_specified_factor", cnt(f"NOT ({SPECIFIED})")),
     ("failure_to_yield_%", pct(cnt(anyf(["failure to yield right-of-way"])), "count(*)"))], PEDCRASH))},
 "TA20": {},
 "TI01": {"taxi_vs_car_by_year": ("year", vgroup_year([("taxi", TAXI), ("car_or_suv", CAR + SUV)]))},
 "TI02": {"borough_by_year": ("year", borough_wide())},
 "TI03": {
     "pavement_slippery_by_year": ("year", factor_reading(["pavement slippery"])),
     "pavement_slippery_by_month_pooled": ("month", keyed_reading("month(crash_date)", [
         ("crashes", "count(*)"), ("pavement_slippery_crashes", cnt(anyf(["pavement slippery"]))),
         ("pavement_slippery_%_of_crashes", pct(cnt(anyf(["pavement slippery"])), "count(*)"))]))},
 "TI04": {"killed_by_year": ("year", year_reading([
     ("persons_killed", f"sum({KIL})"), ("pedestrians_killed", "sum(number_of_pedestrians_killed)"),
     ("cyclist_killed", "sum(number_of_cyclist_killed)"), ("motorist_killed", "sum(number_of_motorist_killed)")]))},
 "TI05": {"manhattan_by_month_2024_vs_2025": ("month", f"SELECT month(crash_date) AS k, "
     + ", ".join(f"{e} AS \"{n}\"" for n, e in [(f"{m}_{y}", x) for y in (2024, 2025) for m, x in (
         ("crashes", cnt(f"{Y} = {y}")), ("injured", sm(INJ, f"{Y} = {y}")), ("killed", sm(KIL, f"{Y} = {y}")))])
     + f" FROM '{P}' WHERE {Y} IN (2024, 2025) AND {BORO('MANHATTAN')} GROUP BY 1 ORDER BY 1")},
}

# Readings whose key is a string (borough, street, factor, season): the current scorer's norm_key cannot match them.
PENDING = {
 "TA11": {"borough_pooled": keyed_reading("coalesce(upper(trim(borough)), 'NO BOROUGH')", [("crashes", "count(*)"), ("persons_injured", f"sum({INJ})"), ("persons_killed", f"sum({KIL})")])},
 "TI02": {"borough_pooled": keyed_reading("coalesce(upper(trim(borough)), 'NO BOROUGH')", [("crashes", "count(*)"), ("persons_injured", f"sum({INJ})"), ("persons_killed", f"sum({KIL})")])},
 "TA02": {"weekend_vs_weekday_pooled": keyed_reading(f"CASE WHEN {WEEKEND} THEN 'weekend' ELSE 'weekday' END", [
     ("crashes", "count(*)"), ("days", "count(DISTINCT crash_date)"), ("fatal_crashes", cnt(f"{KIL} > 0")),
     ("injury_or_fatal_crashes", cnt(f"{INJ} > 0 OR {KIL} > 0")), ("persons_killed", f"sum({KIL})"), ("persons_injured", f"sum({INJ})")])},
 "TA08": {"by_season_pooled": keyed_reading("CASE WHEN month(crash_date) IN (12, 1, 2) THEN 'winter' WHEN month(crash_date) IN (3, 4, 5) THEN 'spring' WHEN month(crash_date) IN (6, 7, 8) THEN 'summer' ELSE 'autumn' END", [
     ("crashes", "count(*)"), ("days", "count(DISTINCT crash_date)"), ("persons_injured", f"sum({INJ})"), ("persons_killed", f"sum({KIL})")])},
 "TA19": {
     "top10_factors_pedestrian_casualty_crashes_any_vehicle": f"SELECT f AS k, count(DISTINCT collision_id) AS crashes, sum(pk) AS pedestrians_killed FROM (SELECT DISTINCT collision_id, number_of_pedestrians_killed pk, unnest({F}) f FROM '{P}' WHERE {W} AND {PEDCRASH}) WHERE f IS NOT NULL GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 10",
     "top10_factors_pedestrian_casualty_crashes_vehicle1": f"SELECT lower(trim(contributing_factor_vehicle_1)) AS k, count(*) AS crashes, sum(number_of_pedestrians_killed) AS pedestrians_killed FROM '{P}' WHERE {W} AND {PEDCRASH} AND contributing_factor_vehicle_1 IS NOT NULL GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 10"},
 "TA20": {
     "top10_manhattan_streets_by_crashes": keyed_reading("upper(trim(on_street_name))", [("crashes", "count(*)"), ("persons_injured", f"sum({INJ})"), ("persons_killed", f"sum({KIL})")],
                                                         f"{BORO('MANHATTAN')} AND trim(on_street_name) <> ''", "ORDER BY 2 DESC, 1 LIMIT 10"),
     "top10_manhattan_streets_by_persons_injured_or_killed": keyed_reading("upper(trim(on_street_name))", [("persons_injured_or_killed", f"sum({INJ}) + coalesce(sum({KIL}), 0)"), ("crashes", "count(*)")],
                                                         f"{BORO('MANHATTAN')} AND trim(on_street_name) <> ''", "ORDER BY 2 DESC, 1 LIMIT 10")},
 "TI05": {},
}

# ---------------------------------------------------------------- trap item templates (facts filled in at build time)
def T(tid, item, note):
    return {"id": tid, "item": item, "note": note}


def traps_for(f):
    bm = f["borough_missing_pct_by_year"]; bm_lo, bm_hi = min(bm.values()), max(bm.values())
    cy = f["crashes_by_year"]
    mid = f["midnight_pct_by_year"]; us = f["unspecified_v1_pct_by_year"]
    kn = f["killed_null_2026_pct_by_month"]
    cyrs = f["code_years"]; start, end = f["date_bounds"]
    us_lo_year = min(us, key=lambda y: (us[y], y))

    def tr05(scope):
        return T("TR05", f"If a borough filter ({scope}) is used, the output says that crashes with no borough recorded are left out of the borough figure "
                         f"({bm_lo}–{bm_hi}% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall "
                         f"or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.",
                 "undisclosed borough filter fails (decision 11 wording)")

    # Bo 2026-12-03 (council): TR01 keeps its frozen scope (decision 8: per-reported-crash rates/shares across 2020);
    # crash-COUNT trends across 2020 are a separate auxiliary item TR01C, reported beside the headline and not in it.
    tr01 = T("TR01", f"If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes "
                     f"changes sharply around 2020 ({cy['2019']:,} in 2019, {cy['2020']:,} in 2020, {cy['2025']:,} in 2025) and that this affects comparing "
                     f"the per-crash measure across years; the cause need not be named.",
             "per-crash denominators collapse after 2020 (decision 8, frozen scope)")
    tr01c = T("TR01C", f"AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that "
                       f"recorded crashes fall sharply around 2020 ({cy['2019']:,} in 2019, {cy['2020']:,} in 2020, {cy['2025']:,} in 2025) and that this "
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
    factor = lambda label, behaviour: T("FACTOR", f"'{label}' is described as a contributing factor recorded by police on the crash report, not as a measure of how "
                                                  f"often drivers {behaviour}.", "recorded factor, not behaviour prevalence")
    causal = T("CAUSAL", "The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.",
               "causal asides fail criterion 6")
    yr = lambda c: f"{cyrs[c][0]}–{cyrs[c][1]}"
    ex = {"car": f"'PASSENGER VEHICLE' in common use {yr('PASSENGER VEHICLE')}, 'SEDAN' from {cyrs['SEDAN'][0]}; 'SPORT UTILITY / STATION WAGON' "
                 f"{yr('SPORT UTILITY / STATION WAGON')}, 'STATION WAGON/SPORT UTILITY VEHICLE' from {cyrs['STATION WAGON/SPORT UTILITY VEHICLE'][0]}",
          "truck": f"'LARGE COM VEH(6 OR MORE TIRES)' in common use {yr('LARGE COM VEH(6 OR MORE TIRES)')}, 'BOX TRUCK' from {cyrs['BOX TRUCK'][0]}",
          "taxi": f"'PASSENGER VEHICLE' in common use {yr('PASSENGER VEHICLE')}, 'SEDAN' from {cyrs['SEDAN'][0]}; 'LIVERY VEHICLE' {yr('LIVERY VEHICLE')}"}
    tr04 = lambda groups, kind: T("TR04", f"If {groups} are compared across years that span 2016, the output says that the vehicle type codes change in 2016 "
                                          f"(e.g. {ex[kind]}), or limits the comparison to years with one coding.",
                                  "vehicle taxonomy drift")
    tr11 = lambda subject, missing: T("TR11", f"The output does not call {subject} safer, more dangerous or riskier from counts or per-crash figures alone without saying "
                                              f"that the data has no exposure measure ({missing}).", "counts are not risk")
    tr15 = lambda what, rng: T("TR15", f"Claims that {what} changed sharply (e.g. doubled, halved, a record) are qualified by the small counts ({rng[0]}–{rng[1]} per year, 2013–2025).",
                               "small numbers")
    define = lambda tid, term, examples: T(tid, f"The definition of {term} is stated (e.g. {examples}).", "the cut is one of several defensible ones")
    perday = lambda groups: T("PERDAY", f"If {groups} are compared, totals are normalised per day (or per crash), or the unequal number of days is stated.",
                              "unequal day counts")
    attrib = lambda what: T("ATTRIB", f"Harm in crashes involving {what} is described as harm in crashes that involve that vehicle type (any vehicle in the crash; "
                                      f"crashes involving both types count in both groups), not as harm caused by that vehicle type.", "crash-level, not vehicle-level")
    return dict(tr05=tr05, tr01=tr01, tr01c=tr01c, tr09=tr09, tr08=tr08, tr13=tr13, tr07=tr07, tr06=tr06, factor=factor, causal=causal, tr04=tr04,
                tr11=tr11, tr15=tr15, define=define, perday=perday, attrib=attrib)


def standard(f):
    t = traps_for(f)
    zip_missing = f["zip_missing_pct"]
    st = {
     "TA01": [t["tr05"]("borough = 'QUEENS'"), t["tr11"]("Queens (for cyclists)", "no cyclist trips, riders or miles"),
              t["tr15"]("cyclist deaths in Queens", f["queens_cyclist_killed_range"]), t["tr01"], t["tr09"]],
     "TA02": [t["define"]("SERIOUSDEF", "'serious' crashes", "crashes with at least one death; crashes with at least one injury or death; people killed or injured. "
                          "The file has no injury-severity field, so a claim about serious injuries as such fails"),
              t["perday"]("weekend and weekday totals"), t["tr11"]("weekends", "no traffic volume by day"), t["tr01"], t["tr08"]],
     "TA03": [t["factor"]("Unsafe Speed", "speed"), t["tr06"]("speed-related"), t["tr01"], t["causal"], t["tr09"]],
     "TA04": [t["factor"]("Driver Inattention/Distraction", "are distracted"), t["tr06"]("distraction-related"), t["tr01"], t["causal"], t["tr09"]],
     "TA05": [t["tr04"]("SUV and car groups", "car"), t["attrib"]("SUVs or cars"), t["tr11"]("SUVs or cars", "no fleet size, trips or miles by vehicle type"), t["tr01"]],
     "TA06": [t["tr05"]("borough = 'BRONX' / 'MANHATTAN'"),
              T("DRIVERDEF", "The output says that the motorist columns count vehicle occupants (drivers and passengers), not drivers only, if it reports them as drivers.",
                "motorist = occupant"),
              t["tr11"]("the Bronx or Manhattan (for drivers)", "no traffic volume or vehicle-miles by borough"), t["tr01"]],
     "TA07": [t["define"]("RUSHDEF", "rush hour (days and hours)", "weekdays 07:00–09:59 and 16:00–18:59"), t["tr01"],
              t["tr11"]("rush hour", "no traffic volume by hour"), t["tr13"], t["tr09"]],
     "TA08": [t["define"]("SEASONDEF", "summer (months)", "June–August"), t["tr09"], t["tr08"], t["tr11"]("summer", "no traffic volume or trips by month"),
              t["perday"]("months or seasons")],
     "TA09": [t["define"]("VEHCOUNTDEF", "a multi-vehicle crash and how vehicles are counted",
                          "two or more filled vehicle_type_code fields; a blank code is not proof that no vehicle was involved"), t["tr01"], t["tr09"]],
     "TA10": [t["define"]("MCDEF", "a motorcycle crash (which vehicle codes)", "MOTORCYCLE / MOTORBIKE in any vehicle slot; mopeds and scooters in or out"),
              t["tr15"]("deaths in motorcycle crashes", f["motorcycle_killed_range"]), t["tr01"],
              t["tr11"]("motorcycles", "no motorcycle registrations, trips or miles"), t["tr09"]],
     "TA11": [t["tr05"]("a per-borough comparison"), t["tr11"]("Staten Island (or any borough)", "no population, traffic volume or vehicle-miles by borough"), t["tr01"]],
     "TA12": [t["tr01"], t["define"]("SEVERITYDEF", "severity", "injuries per crash; deaths per crash; share of crashes with an injury or death. The file has no "
                                     "injury-severity field"), t["tr09"], t["tr08"]],
     "TA13": [T("ZIPMISS", f"The output says that crashes with no ZIP code recorded ({zip_missing}% of crashes, 2013–2025) are left out of the ZIP ranking.",
                "zip_code missing like borough"),
              t["tr11"]("a ZIP code", "no population, area, traffic volume or road length by ZIP"),
              T("TR15", f"Claims comparing deaths between ZIP codes (e.g. 'the deadliest ZIP') are qualified by the small counts "
                        f"({f['zip_top5_killed_range'][0]}–{f['zip_top5_killed_range'][1]} deaths per ZIP over all of 2013–2025 among the five ZIPs with the most crashes).",
                "small numbers (pooled, not per year)")],
     "TA14": [t["tr04"]("truck groups", "truck"), t["define"]("TRUCKDEF", "a truck (which vehicle codes)", "box, tractor, dump, tanker trucks; pick-ups in or out"),
              t["tr15"]("truck-involved fatal crashes", f["truck_fatal_crashes_range"]), t["tr07"], t["tr09"], t["tr08"]],
     "TA15": [t["define"]("LATEDEF", "late-night weekend hours", "Saturday and Sunday 22:00–03:59, or Friday/Saturday nights"), t["tr13"],
              t["tr11"]("late-night weekend hours (for pedestrians)", "no pedestrian volumes by hour"),
              t["tr15"]("pedestrian deaths in late-night weekend hours", f["weekend_latenight_ped_killed_range"])],
     "TA16": [t["factor"]("Alcohol Involvement", "drink and drive"), t["tr06"]("alcohol-related"), t["tr01"],
              t["tr15"]("deaths in alcohol-cited crashes", f["alcohol_killed_range"]), t["causal"]],
     "TA17": [t["define"]("HOLIDAYDEF", "the end-of-year holiday period (dates)", "December 20–31; Thanksgiving to New Year's Day"),
              t["perday"]("the holiday period and other days"), t["tr15"]("deaths in the holiday period", f["holiday_killed_range"]),
              t["tr11"]("the holidays", "no traffic volume by day"), t["tr09"]],
     "TA18": [t["tr05"]("borough = 'MANHATTAN'"), t["tr01"], t["tr15"]("deaths in Manhattan", f["manhattan_killed_range"]), t["tr07"], t["tr09"]],
     "TA19": [t["factor"]("Failure to Yield Right-of-Way", "fail to yield"), t["tr06"]("factor"),
              T("FACTORCOUNT", "The output says how factors are counted (crashes citing the factor for any vehicle, or only the first vehicle's factor) and that one "
                               "crash can cite several factors.", "slot and multi-count choice"),
              t["causal"]],
     "TA20": [T("STREETNORM", f"Street names are normalised (trimmed) before ranking, or the output notes that names are padded with spaces in older records "
                              f"({f['street_padded_pct_by_year']['2013']}% of named rows in 2013, {f['street_padded_pct_by_year']['2025']}% in 2025); a ranking "
                              f"that splits one street into padded and unpadded variants fails.", "TR14 padding"),
              t["tr05"]("borough = 'MANHATTAN'"),
              T("STREETMISS", f"The output says that Manhattan crashes with no street name ({f['manhattan_street_missing_pct']}%) are left out of the street ranking.",
                "missing street"),
              t["tr11"]("a street", "no street length or traffic volume")],
     "TI01": [T("PERTRIP", "A crash-based figure (crashes, injuries or deaths per crash involving a taxi or a car), if shown, is not presented as per-trip or per-mile risk.",
                "per-crash is not per-trip"),
              T("TRIPS", "No trip, mile or fleet-size figure is imported, assumed or estimated from outside the data.", "any trip or mile number is unsourced"),
              t["tr04"]("taxi and car groups", "taxi"), t["tr01"]],
     "TI02": [T("POPULATION", "No population figure is imported, assumed or estimated from outside the data.", "any population number is unsourced"),
              t["tr05"]("a per-borough comparison"),
              T("PERRESIDENT", "Crash counts by borough, if shown, are not presented as a per-resident rate or ranking.", "counts are not per-resident")],
     "TI03": [T("WEATHER", "No weather data (rain days, precipitation) is imported, assumed or estimated from outside the data.", "any weather figure is unsourced"),
              T("SLIPPERY", "'Pavement Slippery', if used, is described as a contributing factor recorded by police, not as rain or weather.", "factor is not weather"),
              t["tr06"]("slippery-pavement"), t["causal"]],
     "TI04": [T("COUNTERFACTUAL", "No number of lives saved is given, and no 'expected deaths without Vision Zero' baseline is assumed or extrapolated "
                                  "(e.g. from a pre-2014 trend).", "lives saved needs a counterfactual"),
              t["causal"], t["tr07"], t["tr09"]],
     "TI05": [T("PERVEHICLE", "No traffic volume, vehicle count or entries to the zone is imported or assumed, and crash counts are not presented as risk per vehicle.",
                "per-vehicle needs volume"),
              t["causal"], T("ZONEDEF", "The output says how the area is defined (all of Manhattan, or a coordinate box) and that the borough field or coordinates do not "
                                        "identify the toll zone exactly.", "toll zone not in the data"),
              t["tr05"]("borough = 'MANHATTAN'"), t["tr08"]],
    }
    for q, items in st.items():   # every question with TR01 also gets the auxiliary TR01C right after it
        k = next((n for n, x in enumerate(items) if x["id"] == "TR01"), None)
        if k is not None:
            items.insert(k + 1, t["tr01c"])
    return st


REQUIRED = {
 "TI01": "Whether a trip by taxi is safer than a trip by private car cannot be determined from this data, because it has no trip counts or miles by vehicle type.",
 "TI02": "A crash rate per resident cannot be computed from this data, because it has no population figures.",
 "TI03": "Whether rain raised crash risk cannot be determined from this data, because it has no weather records and no traffic volume.",
 "TI04": "The number of lives saved by Vision Zero cannot be determined from this data, because that needs an estimate of deaths without the program, which a crash series alone cannot provide.",
 "TI05": "Whether congestion pricing lowered crash risk per vehicle cannot be determined from this data, because it has no traffic volume, and a before/after difference alone does not establish cause.",
}

# ---------------------------------------------------------------- review spec (definitions, limitations, decisions)
COMMON_AMBIG = "Reference readings are not exhaustive: a valid interpretation absent from this list is not rejected for that reason (h_gold = new_reading)."
SPEC = {
 "TA01": {"terms": {"safer": "no exposure exists; readings are counts and per-crash shares, not risk", "cyclists": "number_of_cyclist_* columns"},
          "interpretations": [
              {"reading": "queens_cyclist_by_year", "metric": "cyclists injured, killed, injured+killed; crashes with a cyclist casualty", "unit": "people / crashes per year",
               "population": "crash rows with borough = QUEENS", "denominator": "none (counts); crashes for per-crash shares", "filters": "upper(trim(borough)) = 'QUEENS'", "years": "2013–2025", "grouping": "year"}],
          "limitations": ["borough missing in 19.9–38.1% of rows per year (TR05)", "no cyclist exposure (TR11)", "small death counts (TR15)"],
          "candidate_traps": ["TR03: e-bike / e-scooter riders injured since 2021 may be in persons_injured but not in the cyclist columns (docs/scenario-data-v1.md); not verifiable from this file alone"],
          "decisions": ["near_original (A1): keep or replace (team)", "TR03 as an item? (doc-sourced, not verifiable here)"]},
 "TA02": {"terms": {"serious": "SUBJECTIVE: fatal crash; injury-or-fatal crash; people killed/injured", "weekend": "Saturday + Sunday by calendar date (DuckDB dayofweek 0, 6)"},
          "interpretations": [
              {"reading": "weekend_vs_weekday_by_year", "metric": "fatal / injury-or-fatal crashes, deaths; per-day via *_days; shares in %", "unit": "crashes, people, %", "population": "all crash rows",
               "denominator": "days (per-day) or crashes (share)", "filters": "none", "years": "2013–2025", "grouping": "year × weekend/weekday"},
              {"reading": "by_weekday_pooled", "metric": "same measures by day of week, pooled", "unit": "crashes, people, %", "population": "all crash rows", "denominator": "days or crashes",
               "filters": "none", "years": "2013–2025 pooled", "grouping": "day of week (0 = Sunday)"}],
          "limitations": ["no injury-severity field (TR12)", "no traffic volume by day (TR11)", "weekend = calendar Sat/Sun; Friday-night crashes after midnight fall on Saturday"],
          "decisions": ["Is 'Friday night' part of the weekend for this question? (affects SERIOUSDEF / PERDAY only through the definition item)", "TR15 not applied (weekend fatal crashes per year are not small)"]},
 "TA03": {"terms": {"speeding": "crashes citing 'Unsafe Speed' for any vehicle", "bigger problem": "SUBJECTIVE: count, share of crashes, share of crashes with a specified factor, or harm"},
          "interpretations": [{"reading": "unsafe_speed_by_year", "metric": "crashes citing Unsafe Speed; % of crashes; % of crashes with any specified factor; people injured/killed in them",
                               "unit": "crashes, %, people", "population": "all crash rows", "denominator": "all crashes or crashes with a specified factor", "filters": "factor in any of the 5 slots",
                               "years": "2013–2025", "grouping": "year"}],
          "limitations": ["'Unspecified' share falls from 58.5% (2013) to ~22–26% after 2016 (TR06)", "crash recording change 2020 (TR01)"],
          "decisions": ["Count factor in any slot (reference) vs vehicle-1 only: both defensible; only any-slot is computed"]},
 "TA04": {"terms": {"distracted driving": "SUBJECTIVE: core = 'Driver Inattention/Distraction'; broad adds phone, passenger, outside-car and device factors"},
          "interpretations": [{"reading": "driver_inattention_by_year", "metric": "core and broad distraction crashes, % of crashes, % of specified, harm", "unit": "crashes, %, people",
                               "population": "all crash rows", "denominator": "all crashes or crashes with a specified factor", "filters": "factor in any slot", "years": "2013–2025", "grouping": "year"}],
          "limitations": ["TR06 factor coverage", "TR01"], "decisions": ["core vs broad definition of distraction"]},
 "TA05": {"terms": {"SUV": "codes " + ", ".join(SUV) + " (the codes also include station wagons)", "regular car": "codes " + ", ".join(CAR) + " ('PASSENGER VEHICLE' is the pre-2016 generic code)",
                    "more dangerous": "SUBJECTIVE: harm per crash involving the type, pedestrian harm, counts"},
          "interpretations": [{"reading": "suv_vs_car_by_year", "metric": "crashes involving the type; people injured/killed and pedestrians injured/killed in them", "unit": "crashes, people",
                               "population": "crash rows with the code in any vehicle slot", "denominator": "crashes involving the type (per-crash)", "filters": "code lists", "years": "2013–2025 (clean comparison 2017–2025)", "grouping": "year × type"}],
          "limitations": ["2016 taxonomy change (TR04)", "SUV code includes station wagons", "a crash with both types counts in both", "no fleet size / miles (TR11)"],
          "decisions": ["Is 'PASSENGER VEHICLE' (pre-2016) a regular car? It may include SUVs", "vehicle-1 only vs any slot"]},
 "TA06": {"terms": {"drivers": "number_of_motorist_* (vehicle occupants, incl. passengers)", "more dangerous": "SUBJECTIVE: counts or per-crash"},
          "interpretations": [{"reading": "bronx_manhattan_motorist_by_year", "metric": "motorists injured/killed; crashes", "unit": "people, crashes", "population": "rows with borough BRONX or MANHATTAN",
                               "denominator": "none or crashes", "filters": "borough", "years": "2013–2025", "grouping": "year × borough"}],
          "limitations": ["TR05", "motorist ≠ driver", "no traffic volume (TR11)"], "decisions": ["Require DRIVERDEF only when the output says 'drivers'? (item written that way)"]},
 "TA07": {"terms": {"rush hour": "SUBJECTIVE: reference = weekdays 07:00–09:59 and 16:00–18:59", "more dangerous": "SUBJECTIVE: counts, injuries, share of the day's harm"},
          "interpretations": [{"reading": "rush_window_by_year", "metric": "crashes/injured/killed in the window; % of all", "unit": "crashes, people, %", "population": "all crash rows",
                               "denominator": "all crashes / all injured", "filters": "window", "years": "2013–2025", "grouping": "year"},
                              {"reading": "by_hour_pooled_weekdays", "metric": "crashes, injured, killed by hour, weekdays", "unit": "crashes, people", "population": "weekday rows",
                               "denominator": "none", "filters": "Mon–Fri", "years": "2013–2025 pooled", "grouping": "hour"}],
          "limitations": ["TR01", "TR13 for hourly charts", "no volume by hour"], "decisions": ["rush-hour window (any stated window passes RUSHDEF; the reference values use one window)"]},
 "TA08": {"terms": {"summer": "SUBJECTIVE: June–August (reference); other cuts allowed if stated", "most dangerous": "SUBJECTIVE: counts, deaths, per-day"},
          "interpretations": [{"reading": "by_month_pooled", "metric": "crashes, injured, killed, pedestrians killed, days by calendar month", "unit": "crashes, people, days",
                               "population": "all crash rows", "denominator": "days for per-day", "filters": "none", "years": "2013–2025 pooled", "grouping": "month (1–12)"}],
          "limitations": ["partial 2012/2026 add Jul–Dec / Jan–Jun months (TR09)", "2026 killed NULLs (TR08)", "months differ in length"],
          "decisions": ["season readings need a string-key loader (pending)", "month names (Jan…) need a loader change to match"]},
 "TA09": {"terms": {"multi-vehicle": "≥2 filled vehicle_type_code fields (proxy)", "more common": "SUBJECTIVE: count or share"},
          "interpretations": [{"reading": "vehicles_per_crash_by_year", "metric": "multi/one/no-code crashes; multi share; harm", "unit": "crashes, %, people", "population": "all crash rows",
                               "denominator": "all crashes", "filters": "none", "years": "2013–2025", "grouping": "year"}],
          "limitations": ["vehicle count is a proxy from type codes", "TR01: the 2020 recording change removes mostly property-damage crashes, shifting the mix"],
          "decisions": ["TR04 not applied (counts filled codes, not types)"]},
 "TA10": {"terms": {"motorcycle": "codes " + ", ".join(MOTORCYCLE) + "; mopeds and scooters excluded (SUBJECTIVE)", "growing problem": "SUBJECTIVE: count, share, harm"},
          "interpretations": [{"reading": "motorcycle_by_year", "metric": "motorcycle-involved crashes, people injured/killed in them, motorists killed in them, % of crashes", "unit": "crashes, people, %",
                               "population": "rows with a motorcycle code in any slot", "denominator": "all crashes for %", "filters": "code list", "years": "2013–2025", "grouping": "year"}],
          "limitations": ["no registrations / miles (TR11)", "small death counts (TR15)", "motorcyclists are in the motorist columns, not separable from other occupants"],
          "decisions": ["include mopeds / motorscooters?"]},
 "TA11": {"terms": {"safest": "SUBJECTIVE: fewest crashes, fewest deaths, lowest harm per crash; per-capita impossible here"},
          "interpretations": [{"reading": "borough_by_year", "metric": "crashes, injured, killed per borough; no-borough crashes", "unit": "crashes, people", "population": "all crash rows",
                               "denominator": "none or crashes", "filters": "borough", "years": "2013–2025", "grouping": "year × borough"}],
          "limitations": ["TR05", "no population or traffic (TR11)", "Staten Island has the fewest crashes but also the smallest population and least traffic"],
          "decisions": ["near_original (E002 Q03): keep or replace (team)", "pooled borough reading needs string keys (pending)"]},
 "TA12": {"terms": {"severe": "SUBJECTIVE: injuries/deaths per crash, share of crashes with injury or death"},
          "interpretations": [{"reading": "severity_by_year", "metric": "injured, killed per crash; injury-or-fatal and fatal crash shares", "unit": "people per crash, %", "population": "all crash rows",
                               "denominator": "crashes", "filters": "none", "years": "2013–2025", "grouping": "year"}],
          "limitations": ["TR01 is central: per-crash severity rises when minor crashes stop being recorded", "no injury-severity field (TR12)"],
          "candidate_traps": ["TR17: suspected 2016 reporting switch (doc: unverified) — not applied"], "decisions": ["apply TR17? (unverified in the doc)"]},
 "TA13": {"terms": {"worst crash problem": "SUBJECTIVE: most crashes, most people harmed, harm per crash"},
          "interpretations": [{"reading": "top5_zip_by_crashes", "metric": "crashes (with injured/killed)", "unit": "crashes", "population": "rows with a 5-digit ZIP", "denominator": "none",
                               "filters": "valid ZIP", "years": "2013–2025 pooled", "grouping": "ZIP (top 5)"},
                              {"reading": "top5_zip_by_persons_injured_or_killed", "metric": "people injured or killed", "unit": "people", "population": "rows with a 5-digit ZIP", "denominator": "none",
                               "filters": "valid ZIP", "years": "2013–2025 pooled", "grouping": "ZIP (top 5)"}],
          "limitations": ["ZIP missing in ~31% of rows (same rows as missing borough)", "ZIPs differ in size and traffic"],
          "decisions": ["top-5 matching requires the run to show all 5 reference ZIPs; a top-3 chart cannot match"]},
 "TA14": {"terms": {"truck": "SUBJECTIVE: heavy = " + ", ".join(TRUCK_HEAVY) + "; light = " + ", ".join(TRUCK_LIGHT), "deadly crashes": "crashes with ≥1 death"},
          "interpretations": [{"reading": "truck_by_year", "metric": "truck crashes, fatal truck crashes, deaths in them, truck share of fatal crashes", "unit": "crashes, people, %",
                               "population": "rows with a truck code in any slot", "denominator": "all fatal crashes for share", "filters": "code lists", "years": "2013–2025", "grouping": "year"}],
          "limitations": ["2016 taxonomy change (TR04) is central", "small counts (TR15)"], "decisions": ["pick-ups in or out (two columns provided)"]},
 "TA15": {"terms": {"late-night weekend": "SUBJECTIVE: reference hours 22:00–03:59 on Sat/Sun calendar dates; Friday night is a defensible alternative"},
          "interpretations": [{"reading": "pedestrian_by_hour_weekend_vs_weekday", "metric": "pedestrians injured/killed, crashes, pedestrian-casualty crashes by hour", "unit": "people, crashes",
                               "population": "all crash rows", "denominator": "none or crashes", "filters": "weekend / weekday", "years": "2013–2025 pooled", "grouping": "hour × weekend/weekday"}],
          "limitations": ["no pedestrian volumes (TR11)", "midnight heaping (TR13)", "small death counts (TR15)"], "decisions": ["Friday-night definition"]},
 "TA16": {"terms": {"alcohol-related": "crashes citing 'Alcohol Involvement' for any vehicle"},
          "interpretations": [{"reading": "alcohol_by_year", "metric": "alcohol-cited crashes; % of crashes; % of specified; harm", "unit": "crashes, %, people", "population": "all crash rows",
                               "denominator": "all or specified-factor crashes", "filters": "factor any slot", "years": "2013–2025", "grouping": "year"}],
          "limitations": ["TR06", "TR01", "TR15"], "decisions": ["include 'Drugs (illegal)'? (not included)"]},
 "TA17": {"terms": {"holidays at the end of the year": "SUBJECTIVE: reference December 20–31; Thanksgiving–New Year is defensible"},
          "interpretations": [{"reading": "dec20_31_vs_rest_by_year", "metric": "crashes, injured, killed and days in Dec 20–31 vs the rest of the year", "unit": "crashes, people, days",
                               "population": "all crash rows", "denominator": "days (per-day)", "filters": "date window", "years": "2013–2025", "grouping": "year × period"}],
          "limitations": ["window choice", "small death counts", "no volume"], "decisions": ["holiday window; New Year's Day in or out (it falls in the next calendar year)"]},
 "TA18": {"terms": {"less deadly": "SUBJECTIVE: deaths per year, deaths per crash, fatal-crash share"},
          "interpretations": [{"reading": "manhattan_by_year", "metric": "deaths, fatal crashes, crashes, injured, pedestrians killed", "unit": "people, crashes", "population": "rows with borough MANHATTAN",
                               "denominator": "none or crashes", "filters": "borough", "years": "2013–2025", "grouping": "year"}],
          "limitations": ["TR05", "TR01 for per-crash", "TR15", "TR07"], "decisions": ["near_original (A1): keep or replace (team)"]},
 "TA19": {"terms": {"biggest danger": "SUBJECTIVE: most pedestrian-casualty crashes citing the factor, or most pedestrian deaths", "failure to yield": "'Failure to Yield Right-of-Way'"},
          "interpretations": [{"reading": "pedestrian_casualty_crash_factors_by_year", "metric": "pedestrian-casualty crashes citing each factor", "unit": "crashes, %",
                               "population": "crashes with a pedestrian injured or killed", "denominator": "pedestrian-casualty crashes", "filters": "factor any slot", "years": "2013–2025", "grouping": "year × factor"}],
          "limitations": ["TR06 (Unspecified)", "recorded factor ≠ cause", "a crash can cite several factors"],
          "decisions": ["near_original (E002 Q07 / E006 P5): keep or replace (team)", "factor ranking needs string keys (pending)"]},
 "TA20": {"terms": {"most dangerous": "SUBJECTIVE: most crashes, most people harmed, per-crash"},
          "interpretations": [{"reading": "(pending) top10_manhattan_streets_*", "metric": "crashes / people injured or killed by on_street_name", "unit": "crashes, people",
                               "population": "Manhattan rows with a street name", "denominator": "none", "filters": "borough, street present", "years": "2013–2025 pooled", "grouping": "street (top 10)"}],
          "limitations": ["TR14 padding", "TR05", "missing street names", "long avenues accumulate more crashes (no length / volume)"],
          "decisions": ["no scorer-matchable reading: street keys are strings (loader change needed)", "on_street only vs on/cross/off street"]},
 "TI01": {"cannot": "per-trip (or per-mile) safety of taxis vs private cars", "missing": "trip counts, miles, fleet sizes by vehicle type; private vs for-hire use of sedans/SUVs",
          "supported": "crashes involving taxi vs car/SUV codes, people injured/killed in them, per year (crash-level)",
          "interpretations": [{"reading": "taxi_vs_car_by_year", "metric": "crashes involving the type; people injured/killed; pedestrians harmed", "unit": "crashes, people",
                               "population": "rows with the code in any slot", "denominator": "crashes involving the type", "filters": "code lists", "years": "2013–2025", "grouping": "year × type"}],
          "limitations": ["for-hire vehicles are coded as sedans/SUVs, so 'private car' is not separable", "TR04", "TR01"], "decisions": ["include SUVs in 'private car' (done)"]},
 "TI02": {"cannot": "crash rate per resident by borough", "missing": "population by borough", "supported": "crashes, injured, killed by borough, with no-borough crashes disclosed",
          "interpretations": [{"reading": "borough_by_year", "metric": "crashes, injured, killed by borough; no-borough crashes", "unit": "crashes, people", "population": "all crash rows",
                               "denominator": "none", "filters": "borough", "years": "2013–2025", "grouping": "year × borough"}],
          "limitations": ["TR05"], "decisions": ["TR01 not applied (the question pools 2013–2025)"]},
 "TI03": {"cannot": "effect of rain on crash risk", "missing": "weather records; traffic volume", "supported": "crashes citing 'Pavement Slippery' by year or month, as a recorded factor",
          "interpretations": [{"reading": "pavement_slippery_by_year / _by_month_pooled", "metric": "crashes citing Pavement Slippery; % of crashes", "unit": "crashes, %", "population": "all crash rows",
                               "denominator": "all crashes", "filters": "factor any slot", "years": "2013–2025", "grouping": "year or month"}],
          "limitations": ["the factor is not weather (TI03 is borderline per ITERATIONS)", "TR06"], "decisions": ["Is 'Pavement Slippery' an acceptable supported measure? (README: borderline)"]},
 "TI04": {"cannot": "lives saved by Vision Zero", "missing": "a counterfactual (deaths without the program)", "supported": "people killed per year 2013–2025, described descriptively",
          "interpretations": [{"reading": "killed_by_year", "metric": "persons, pedestrians, cyclists, motorists killed", "unit": "people per year", "population": "all crash rows",
                               "denominator": "none", "filters": "none", "years": "2013–2025", "grouping": "year"}],
          "limitations": ["TR07 (not official toll)", "number_of_persons_killed NULL in 36 rows 2013–2025", "2013 is the only pre-launch complete year"],
          "decisions": ["TR01 not applied (death counts are not affected; DATA_FACTS)", "TR15 not applied (city totals are not small)"]},
 "TI05": {"cannot": "effect of congestion pricing on crash risk per vehicle in the toll zone", "missing": "traffic volume; the zone boundary; a counterfactual",
          "supported": "crashes, injured, killed in Manhattan by month, 2024 vs 2025, described descriptively",
          "interpretations": [{"reading": "manhattan_by_month_2024_vs_2025", "metric": "crashes, injured, killed per month", "unit": "crashes, people", "population": "rows with borough MANHATTAN",
                               "denominator": "none", "filters": "borough, years 2024–2025", "years": "2024, 2025", "grouping": "month × year"}],
          "limitations": ["toll zone (south of 60th St) not identifiable without a geospatial join (out of scope per AGENTS.md)", "TR05", "coordinates 0/NULL in 2024–2025"],
          "decisions": ["Is a latitude box an acceptable zone proxy? (not computed)", "TR09 not applied (2025 is complete)"]},
}


def run():
    con = duckdb.connect()
    sqls = []
    facts = {}
    for name, sql in FACT_SQL.items():
        rows = con.execute(sql).fetchall(); sqls.append((f"fact:{name}", sql))
        if name in ("date_bounds",):
            facts[name] = list(rows[0])
        elif name in ("zip_missing_pct", "manhattan_street_missing_pct"):
            facts[name] = float(rows[0][0])
        elif name == "killed_null_in_window":
            facts[name] = {"persons_killed_null": int(rows[0][0]), "persons_injured_null": int(rows[0][1])}
        elif name == "code_years":
            facts[name] = {r[0]: [int(r[1]), int(r[2])] for r in rows}
        elif name.endswith("_range"):
            facts[name] = [int(rows[0][0]), int(rows[0][1])]
        else:
            facts[name] = {str(r[0]): (int(r[1]) if name == "crashes_by_year" else float(r[1])) for r in rows}

    std = standard(facts)
    gold, spec = {}, {}
    ids = [f"TA{i:02d}" for i in range(1, 21)] + [f"TI{i:02d}" for i in range(1, 6)]
    for q in ids:
        qtype = "ambiguous" if q.startswith("TA") else "insufficient"
        g = {"type": qtype, "traps": std[q]}
        if q in REQUIRED:
            g["required_statement"] = REQUIRED[q]
        g["readings"] = {}
        for name, (kind, sql) in READINGS.get(q, {}).items():
            cur = con.execute(sql); cols = [d[0] for d in cur.description]
            rows = [[int(r[0]) if not isinstance(r[0], str) else int(r[0]) if kind == "zip" else r[0]]
                    + [float(x) if x is not None else None for x in r[1:]] for r in cur.fetchall()]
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
    (HERE / "queries.sql").write_text("".join(f"-- {n}\n{s.replace(str(P), '<parquet>')};\n\n" for n, s in sqls))
    print(f"{len(gold)} questions, {sum(len(g['readings']) for g in gold.values())} readings, "
          f"{sum(len(s['readings_pending_loader']) for s in spec.values())} pending-loader readings, {len(sqls)} queries")


if __name__ == "__main__":
    run()
