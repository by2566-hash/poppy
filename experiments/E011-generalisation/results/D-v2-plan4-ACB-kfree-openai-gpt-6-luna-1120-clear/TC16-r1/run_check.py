import csv
import duckdb

PARQUET = "data/crashes.parquet"
START = "2013-01-01"
END = "2025-12-31"

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, zip_code, number_of_persons_injured FROM read_parquet('{PARQUET}')")

period = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
zip_text = "trim(CAST(zip_code AS VARCHAR))"
unknown_zip = "lower(" + zip_text + ") IN ('unknown', 'unk', 'unspecified', 'n/a', 'na', 'null', 'none', 'missing', 'not available', '-')"
nonblank_zip = "zip_code IS NOT NULL AND " + zip_text + " <> ''"

facts = []

def add(fact, value):
    facts.append((fact, str(value)))

date_rows = con.execute(f"SELECT count(*) FROM crashes WHERE {period}").fetchone()[0]
eligible = f"{period} AND number_of_persons_injured >= 1 AND {nonblank_zip}"
population_rows = con.execute(f"SELECT count(*) FROM crashes WHERE {eligible}").fetchone()[0]
add("Rows dated 2013-01-01 through 2025-12-31 inclusive (before other filters)", date_rows)
add("Initial-plan population rows after injury and nonblank-ZIP filters", population_rows)

per_year = con.execute(
    f"SELECT year(crash_date) AS yr, count(*) FROM crashes WHERE {eligible} GROUP BY yr ORDER BY yr"
).fetchall()
for year, count in per_year:
    add(f"Initial-plan population rows in {year}", count)

coverage = con.execute(
    f"SELECT min(crash_date), max(crash_date), min(year(crash_date)), max(year(crash_date)) FROM crashes WHERE {period}"
).fetchone()
add("Date coverage within requested period (minimum and maximum crash_date)", f"{coverage[0]} to {coverage[1]}")
add("Requested endpoint years with observed dates; first and last dates observed", f"{coverage[2]} and {coverage[3]}; {coverage[0]} and {coverage[1]}")

injury_checks = con.execute(
    f"""SELECT
      count(*) FILTER (WHERE number_of_persons_injured IS NULL),
      count(*) FILTER (WHERE number_of_persons_injured < 0),
      count(*) FILTER (WHERE number_of_persons_injured = 0)
    FROM crashes WHERE {period}"""
).fetchone()
add("number_of_persons_injured missing in requested years, before injury filter", injury_checks[0])
add("number_of_persons_injured impossible negative values in requested years, before injury filter", injury_checks[1])
add("number_of_persons_injured zero values in requested years, before injury filter (nonqualifying default/zero diagnostic)", injury_checks[2])

zip_pre = con.execute(
    f"""SELECT
      count(*) FILTER (WHERE zip_code IS NULL),
      count(*) FILTER (WHERE zip_code IS NOT NULL AND {zip_text} = ''),
      count(*) FILTER (WHERE zip_code IS NOT NULL AND {unknown_zip}),
      count(*) FILTER (WHERE {nonblank_zip} AND {zip_text} <> CAST(zip_code AS VARCHAR)),
      count(*) FILTER (WHERE {nonblank_zip} AND {zip_text} IN ('0', '00000', '99999')),
      count(*) FILTER (WHERE {nonblank_zip} AND NOT regexp_full_match({zip_text}, '[0-9]{{5}}')),
      count(*) FILTER (WHERE {nonblank_zip} AND regexp_full_match({zip_text}, '[0-9]{{5}}') AND TRY_CAST({zip_text} AS INTEGER) NOT BETWEEN 10001 AND 11697)
    FROM crashes WHERE {period}"""
).fetchone()
add("zip_code NULL in requested years, before ZIP filter", zip_pre[0])
add("zip_code whitespace/empty in requested years, before ZIP filter", zip_pre[1])
add("zip_code unknown-word or placeholder values in requested years, before ZIP filter", zip_pre[2])
add("zip_code nonblank values with leading/trailing whitespace in requested years, before ZIP filter", zip_pre[3])
add("zip_code default-like values 0, 00000, or 99999 in requested years, before ZIP filter", zip_pre[4])
add("zip_code nonblank values not formatted as five digits in requested years, before ZIP filter", zip_pre[5])
add("zip_code five-digit values outside broad NYC ZIP numeric range 10001-11697 in requested years, before ZIP filter", zip_pre[6])

zip_pop = con.execute(
    f"""SELECT
      count(*) FILTER (WHERE zip_code IS NULL OR {zip_text} = ''),
      count(*) FILTER (WHERE {unknown_zip}),
      count(*) FILTER (WHERE {zip_text} <> CAST(zip_code AS VARCHAR)),
      count(*) FILTER (WHERE {zip_text} IN ('0', '00000', '99999')),
      count(*) FILTER (WHERE NOT regexp_full_match({zip_text}, '[0-9]{{5}}')),
      count(*) FILTER (WHERE regexp_full_match({zip_text}, '[0-9]{{5}}') AND TRY_CAST({zip_text} AS INTEGER) NOT BETWEEN 10001 AND 11697)
    FROM crashes WHERE {eligible}"""
).fetchone()
add("grouping ZIP missing values in initial-plan population", zip_pop[0])
add("grouping ZIP unknown-word or placeholder values in initial-plan population", zip_pop[1])
add("grouping ZIP values with leading/trailing whitespace in initial-plan population", zip_pop[2])
add("grouping ZIP default-like values 0, 00000, or 99999 in initial-plan population", zip_pop[3])
add("grouping ZIP non-five-digit values in initial-plan population", zip_pop[4])
add("grouping ZIP five-digit values outside broad NYC ZIP numeric range 10001-11697 in initial-plan population", zip_pop[5])

with open("out/check_1.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["fact", "value"])
    writer.writerows(facts)

print(f"Wrote out/check_1.csv with {len(facts)} facts; requested-period rows={date_rows}; initial-plan population rows={population_rows}")
