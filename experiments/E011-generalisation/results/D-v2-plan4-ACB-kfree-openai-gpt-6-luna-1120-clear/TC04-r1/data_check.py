import csv
import json
from pathlib import Path

import duckdb


con = duckdb.connect()
con.execute(
    "CREATE VIEW crashes AS SELECT crash_date, number_of_persons_injured "
    "FROM read_parquet('data/crashes.parquet')"
)
period = "crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
total = con.execute(f"SELECT COUNT(*) FROM crashes WHERE {period}").fetchone()[0]
yearly = con.execute(
    f"SELECT year(crash_date), COUNT(*) FROM crashes WHERE {period} "
    "GROUP BY 1 ORDER BY 1"
).fetchall()
eligible = con.execute(
    f"SELECT COUNT(*) FROM crashes WHERE {period} "
    "AND number_of_persons_injured IS NOT NULL "
    "AND number_of_persons_injured >= 0"
).fetchone()[0]
eligible_yearly = con.execute(
    f"SELECT year(crash_date), COUNT(*) FROM crashes WHERE {period} "
    "AND number_of_persons_injured IS NOT NULL "
    "AND number_of_persons_injured >= 0 GROUP BY 1 ORDER BY 1"
).fetchall()
quality = con.execute(
    f"SELECT COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL), "
    f"COUNT(*) FILTER (WHERE number_of_persons_injured < 0) FROM crashes WHERE {period}"
).fetchone()
population_quality = con.execute(
    f"SELECT COUNT(*) FILTER (WHERE number_of_persons_injured IS NULL), "
    f"COUNT(*) FILTER (WHERE number_of_persons_injured < 0) FROM crashes WHERE {period} "
    "AND number_of_persons_injured IS NOT NULL "
    "AND number_of_persons_injured >= 0"
).fetchone()
bounds = con.execute(
    f"SELECT year(crash_date), MIN(crash_date), MAX(crash_date) FROM crashes "
    f"WHERE {period} GROUP BY 1 ORDER BY 1"
).fetchall()
partial = [
    (year, str(first), str(last))
    for year, first, last in bounds
    if str(first) > f"{year}-01-01" or str(last) < f"{year}-12-31"
]
facts = [
    ("date-range crash rows before injury-count filters", total),
    ("final eligible crash rows with nonmissing, nonnegative injury count", eligible),
    *[
        (
            f"crash rows dated {year}",
            next((count for found_year, count in yearly if found_year == year), 0),
        )
        for year in range(2013, 2026)
    ],
    *[
        (
            f"eligible crash rows dated {year}",
            next((count for found_year, count in eligible_yearly if found_year == year), 0),
        )
        for year in range(2013, 2026)
    ],
    ("missing number_of_persons_injured in date range before filter", quality[0]),
    ("negative number_of_persons_injured in date range before filter", quality[1]),
    ("rows with missing injury count excluded by final plan", quality[0]),
    ("rows with impossible negative injury count excluded by final plan", quality[1]),
    ("grouping-field missing values within final population", population_quality[0]),
    ("grouping-field impossible negative values within final population", population_quality[1]),
    (
        "default-value assessment",
        "0 is a requested, meaningful bucket and is not treated as a missing/default marker; the integer field has no separate encoded default marker",
    ),
    (
        "year date bounds",
        json.dumps(
            [
                {"year": year, "first_date": str(first), "last_date": str(last)}
                for year, first, last in bounds
            ]
        ),
    ),
    ("years covered only in part by date bounds", json.dumps(partial)),
]
Path("out").mkdir(exist_ok=True)
for option_id in (1, 2):
    with open(f"out/check_{option_id}.csv", "w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)
print(json.dumps({"total": total, "eligible": eligible, "yearly": yearly, "eligible_yearly": eligible_yearly, "quality": quality, "bounds": bounds, "partial": partial}, default=str))
