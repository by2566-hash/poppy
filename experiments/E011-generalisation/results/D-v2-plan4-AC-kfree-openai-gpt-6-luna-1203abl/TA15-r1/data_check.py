import csv
import duckdb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
PARQUET = ROOT / "data" / "crashes.parquet"
con = duckdb.connect()
parquet_path = str(PARQUET).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, crash_time, number_of_pedestrians_injured, number_of_pedestrians_killed FROM read_parquet('{parquet_path}')")

def scalar(sql, params=None):
    return con.execute(sql, params or []).fetchone()[0]

min_date, max_date = con.execute("SELECT min(crash_date), max(crash_date) FROM crashes WHERE isfinite(crash_date)").fetchone()
years = [r[0] for r in con.execute("SELECT DISTINCT year(crash_date) FROM crashes WHERE crash_date IS NOT NULL AND isfinite(crash_date) ORDER BY 1").fetchall()]
first_year, last_year = years[0], years[-1]
analysis_years = [y for y in years if first_year < y < last_year]
analysis_first, analysis_last = analysis_years[0], analysis_years[-1]
year_start = f"{analysis_first}-01-01"
year_end = f"{analysis_last}-12-31"
base = "crash_date IS NOT NULL AND isfinite(crash_date) AND crash_date >= CAST(? AS DATE) AND crash_date <= CAST(? AS DATE)"
rows = {}

for i in (1, 2, 3):
    rows[i] = [
        ("all file years and date span", f"{first_year}–{last_year}; valid dates span {min_date} through {max_date}"),
        ("partial endpoint years", f"first year {first_year}: {'partial' if str(min_date) > f'{first_year}-01-01' else 'starts Jan 1'}; last year {last_year}: {'partial' if str(max_date) < f'{last_year}-12-31' else 'reaches Dec 31'}"),
        ("final complete analysis years", f"{analysis_first}–{analysis_last}"),
        ("crash_date missing / non-finite (cannot assign year)", scalar("SELECT count(*) FROM crashes WHERE crash_date IS NULL OR NOT isfinite(crash_date)")),
        ("dated rows in final analysis years before time/outcome filters", scalar(f"SELECT count(*) FROM crashes WHERE {base}", [year_start, year_end])),
        ("crash_time missing among dated rows before time filter", scalar(f"SELECT count(*) FROM crashes WHERE {base} AND crash_time IS NULL", [year_start, year_end])),
        ("crash_time midnight among dated rows with time (possible default; retained)", scalar(f"SELECT count(*) FROM crashes WHERE {base} AND crash_time = TIME '00:00:00'", [year_start, year_end])),
        ("crash_date sentinel 1900-01-01 among final analysis years (possible default; retained)", scalar(f"SELECT count(*) FROM crashes WHERE {base} AND crash_date = DATE '1900-01-01'", [year_start, year_end])),
        ("crash_date sentinel 1970-01-01 among final analysis years (possible default; retained)", scalar(f"SELECT count(*) FROM crashes WHERE {base} AND crash_date = DATE '1970-01-01'", [year_start, year_end])),
    ]

dated = f"crash_date IS NOT NULL AND isfinite(crash_date) AND crash_date >= DATE '{year_start}' AND crash_date <= DATE '{year_end}'"
dated_timed = f"{dated} AND crash_time IS NOT NULL"
both_known = "number_of_pedestrians_injured IS NOT NULL AND number_of_pedestrians_killed IS NOT NULL"
death_known = "number_of_pedestrians_killed IS NOT NULL"

for y in years:
    ystart, yend = f"{y}-01-01", f"{y}-12-31"
    ydated = f"crash_date IS NOT NULL AND isfinite(crash_date) AND crash_date >= DATE '{ystart}' AND crash_date <= DATE '{yend}'"
    ytimed = f"{ydated} AND crash_time IS NOT NULL"
    for i in (1, 2, 3):
        outcome = death_known if i == 2 else both_known
        desc = "pedestrian deaths present" if i == 2 else "both pedestrian counts present"
        label = "final analysis year" if y in analysis_years else "partial endpoint year excluded"
        rows[i].append((f"dated rows in {y} ({label}) before time/outcome filters", scalar(f"SELECT count(*) FROM crashes WHERE {ydated}")))
        rows[i].append((f"eligible crash rows in {y} ({label}; valid date/time and {desc})", scalar(f"SELECT count(*) FROM crashes WHERE {ytimed} AND {outcome}")))

for i, outcome_where in [(1, both_known), (2, death_known), (3, both_known)]:
    rows[i].extend([
        ("crash_time missing among dated rows, before time filter", scalar(f"SELECT count(*) FROM crashes WHERE {dated} AND crash_time IS NULL")),
        ("crash_date missing/impossible in eligible population", 0),
        ("crash_time missing/impossible in eligible population", 0),
        ("crash_time midnight among eligible rows (possible default; retained)", scalar(f"SELECT count(*) FROM crashes WHERE {dated_timed} AND {outcome_where} AND crash_time = TIME '00:00:00'")),
    ])
    if i in (1, 3):
        rows[i].append(("pedestrian injury count missing among valid date/time rows", scalar(f"SELECT count(*) FROM crashes WHERE {dated_timed} AND number_of_pedestrians_injured IS NULL")))
        rows[i].append(("pedestrian death count missing among valid date/time rows", scalar(f"SELECT count(*) FROM crashes WHERE {dated_timed} AND number_of_pedestrians_killed IS NULL")))
    else:
        rows[i].append(("pedestrian death count missing among valid date/time rows", scalar(f"SELECT count(*) FROM crashes WHERE {dated_timed} AND number_of_pedestrians_killed IS NULL")))
    rows[i].append(("eligible population rows, final complete analysis years", scalar(f"SELECT count(*) FROM crashes WHERE {dated_timed} AND {outcome_where}")))

for i, facts in rows.items():
    with (OUT / f"check_{i}.csv").open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)

print(f"Checked final complete years {analysis_first}–{analysis_last}; full file spans {first_year}–{last_year} ({min_date}–{max_date}); wrote check_1.csv through check_3.csv")
