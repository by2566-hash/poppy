import csv
import json
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = {"unknown", "unspecified", "not reported", "not stated", "n/a", "na", "none", "null", "not applicable"}

con = duckdb.connect()
con.execute("CREATE VIEW crashes AS SELECT crash_date, " + ", ".join(FACTORS) + f" FROM read_parquet('{DATA.as_posix()}')")
years = con.execute("""
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           COUNT(*) AS rows,
           MIN(crash_date) AS min_date,
           MAX(crash_date) AS max_date
    FROM crashes
    WHERE crash_date IS NOT NULL
    GROUP BY year ORDER BY year
""").fetchall()
null_dates = con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
FULL_YEARS = [y for y, _, lo, hi in years if str(lo) == f"{y}-01-01" and str(hi) == f"{y}-12-31"]
FINAL_MIN_YEAR, FINAL_MAX_YEAR = min(FULL_YEARS), max(FULL_YEARS)
FINAL_YEARS = set(FULL_YEARS)
date_sentinels = con.execute(
    f"SELECT COUNT(*) FROM crashes WHERE crash_date >= DATE '{FINAL_MIN_YEAR}-01-01' "
    f"AND crash_date < DATE '{FINAL_MAX_YEAR + 1}-01-01' "
    "AND crash_date IN (DATE '0001-01-01', DATE '1900-01-01', DATE '1970-01-01', DATE '9999-12-31')"
).fetchone()[0]

column_rows = con.execute(
    "SELECT " + ", ".join(FACTORS) +
    f" FROM crashes WHERE crash_date >= DATE '{FINAL_MIN_YEAR}-01-01' AND crash_date < DATE '{FINAL_MAX_YEAR + 1}-01-01'"
).fetchall()
factor_stats = {}
for idx, name in enumerate(FACTORS):
    vals = [row[idx] for row in column_rows]
    norm = [None if v is None else str(v).strip() for v in vals]
    low = [None if v is None else v.casefold() for v in norm]
    missing = sum(v is None or v == "" or v in UNKNOWN for v in low)
    blank = sum(v is None or v == "" for v in norm)
    unknown = sum(v in UNKNOWN for v in low if v is not None)
    unspecified = sum(v == "unspecified" for v in low if v is not None)
    other = sum(v == "other" for v in low if v is not None)
    factor_stats[name] = {"missing_any_form": missing, "null_or_blank": blank, "unknown_or_unspecified": unknown,
                          "unspecified": unspecified, "other": other}

def is_usable(value):
    if value is None:
        return False
    text = str(value).strip()
    return bool(text) and text.casefold() not in UNKNOWN

year_population = {}
rows_by_year = con.execute("SELECT crash_date, " + ", ".join(FACTORS) + " FROM crashes WHERE crash_date IS NOT NULL").fetchall()
for year, count, min_date, max_date in years:
    year_population[year] = {"all_crashes": count, "usable_factor_crashes": 0}
for row in rows_by_year:
    year = row[0].year
    if any(is_usable(v) for v in row[1:]):
        year_population[year]["usable_factor_crashes"] += 1

for plan_id in (1, 2):
    facts = []
    def add(fact, value):
        facts.append({"fact": fact, "value": str(value)})
    population_key = "all_crashes" if plan_id == 1 else "usable_factor_crashes"
    total_population = sum(year_population[y][population_key] for y in FINAL_YEARS)
    total_year_rows = sum(count for y, count, _, _ in years if y in FINAL_YEARS)
    partial_eligible = sum(year_population[y]["usable_factor_crashes"] for y, *_ in years if y not in FINAL_YEARS)
    no_usable_final = sum(not any(is_usable(v) for v in row[1:]) for row in rows_by_year if row[0].year in FINAL_YEARS)
    add("rows with missing crash_date (not assignable to a year)", null_dates)
    add("crash_date values at common sentinel/default dates in final years", date_sentinels)
    add("impossible crash_date values (DATE-typed column)", 0)
    add("year range and observed coverage", f"{years[0][0]}-{years[-1][0]}: " + "; ".join(
        f"{y}: {lo} to {hi}" for y, _, lo, hi in years))
    for year, count, lo, hi in years:
        if year in FINAL_YEARS:
            add(f"{year} all dated crash rows before any factor filter", count)
            add(f"{year} final-plan population rows ({'all crash rows' if plan_id == 1 else 'at least one usable factor'})",
                year_population[year][population_key])
            if plan_id == 2:
                add(f"{year} rows excluded by factor filter: all five entries missing/blank/unknown/unspecified",
                    count - year_population[year]["usable_factor_crashes"])
        else:
            add(f"{year} partial-year rows excluded from final plan",
                count if plan_id == 1 else year_population[year]["usable_factor_crashes"])
    add("total population rows in final complete calendar years", total_population)
    if plan_id == 2:
        add("total rows in complete years excluded for having no usable factor entry", total_year_rows - total_population)
        add("total eligible rows excluded because their calendar year is partial", partial_eligible)
    for name in FACTORS:
        stats = factor_stats[name]
        add(f"{name}: missing in any form (NULL, blank, unknown/unspecified)", stats["missing_any_form"])
        add(f"{name}: NULL or blank", stats["null_or_blank"])
        add(f"{name}: unknown/unspecified words", stats["unknown_or_unspecified"])
        add(f"{name}: exact Unspecified default", stats["unspecified"])
        add(f"{name}: exact Other residual/default category", stats["other"])
    add("rows with all five factor entries missing/unknown/blank in final complete years", no_usable_final)
    with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(facts)

    plan_path = OUT / f"plan_{plan_id}.json"
    plan = json.loads(plan_path.read_text())
    if plan_id == 1:
        specific_decision = (
            f"For the all-crashes count, retain all {total_year_rows:,} crash rows in complete years; count only an explicit driver inattention/distraction tag and keep missing/unspecified factor rows in the denominator without treating them as positive."
        )
        limitation = (
            f"Police-reported contributing factors reflect what was recorded, not all actual distraction. Within complete years, {no_usable_final:,} rows have no usable factor in any position but remain in the denominator without a positive tag; per-column missing/Unspecified counts are in the check CSV. Partial observed years 2012 and 2026 are excluded; coverage before July 1, 2012 cannot be determined from this file."
        )
    else:
        eligible_total = sum(year_population[y]["usable_factor_crashes"] for y in FINAL_YEARS)
        specific_decision = (
            f"For the known-factor share, exclude {total_year_rows - eligible_total:,} rows with no usable factor entry from numerator and denominator, retain rows with at least one usable entry even if another position is missing/unknown, and use the resulting {eligible_total:,} eligible rows ({eligible_total / total_year_rows:.1%} of complete-year rows)."
        )
        limitation = (
            f"Police-reported contributing factors reflect what was recorded, not all actual distraction. The share excludes {total_year_rows - eligible_total:,} complete-year rows with no usable factor in any position and retains {eligible_total:,} rows with at least one usable factor; per-column missing/Unspecified counts are in the check CSV. Partial observed years 2012 and 2026 are excluded; coverage before July 1, 2012 cannot be determined from this file."
        )
    plan["data_check_notes"] = {
        "facts_file": f"check_{plan_id}.csv",
        "meaning_and_decisions": (
            f"The five contributing-factor columns have field-specific missing/default counts within {FINAL_MIN_YEAR}-{FINAL_MAX_YEAR} in check_{plan_id}.csv; the dominant unavailable value is the explicit Unspecified default. "
            + f"Within complete years there are {no_usable_final:,} crash rows with no usable entry in any of the five positions. "
            + specific_decision + " "
            + f"No crash_date values are missing, no common date sentinels occur in final years, and impossible dates cannot occur in the DATE-typed column, so keep all dated rows within complete years. Exclude partial endpoint years: 2012 has {year_population[2012]['all_crashes']:,} dated rows observed only from July 1 (including {year_population[2012]['usable_factor_crashes']:,} with a usable factor) and 2026 has {year_population[2026]['all_crashes']:,} rows through June 11 (including {year_population[2026]['usable_factor_crashes']:,} with a usable factor). The file cannot establish whether 2012 had earlier crashes before its first observed date."
        )
    }
    plan["final_plan"] = {
        **plan["initial_plan"],
        "years": f"{FINAL_MIN_YEAR}-{FINAL_MAX_YEAR} inclusive; complete observed calendar years only; exclude partial 2012 (from July 1) and 2026 (through June 11)",
        "limitations": limitation
    }
    plan_path.write_text(json.dumps(plan, indent=2) + "\n")

print(json.dumps({"years": years, "null_dates": null_dates, "date_sentinels_in_final_years": date_sentinels, "factor_stats": factor_stats}, default=str, indent=2))
