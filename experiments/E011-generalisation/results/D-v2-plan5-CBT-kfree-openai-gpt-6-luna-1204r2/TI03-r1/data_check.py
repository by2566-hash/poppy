import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
SELECTED = "Pavement Slippery"


def quote(value):
    return "'" + str(value).replace("'", "''") + "'"


def main():
    con = duckdb.connect()
    parquet = quote(str(ROOT / "data" / "crashes.parquet"))
    cols = ", ".join(["crash_date"] + FACTORS)
    con.execute(
        f"CREATE TEMP VIEW scoped AS SELECT {cols} FROM read_parquet({parquet}) "
        "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
    )

    yearly = con.execute(
        "SELECT year(crash_date) AS yr, count(*) AS rows, min(crash_date) AS first_date, "
        "max(crash_date) AS last_date FROM scoped GROUP BY yr ORDER BY yr"
    ).fetchall()
    overall = con.execute("SELECT count(*) FROM scoped").fetchone()[0]

    for option_id in (1, 2):
        facts = [("population_rows_2013_2025", overall)]
        present_years = {int(row[0]) for row in yearly}
        for year in range(2013, 2026):
            match = next((r for r in yearly if int(r[0]) == year), None)
            if match:
                yr, n, first_date, last_date = match
                facts.extend([
                    (f"population_rows_{year}", n),
                    (f"date_coverage_{year}", f"{first_date} to {last_date}"),
                ])
            else:
                facts.extend([(f"population_rows_{year}", 0), (f"date_coverage_{year}", "no rows")])

        for col in FACTORS:
            normalized = f"lower(trim(coalesce({col}, '')))"
            missing_expr = f"({col} IS NULL OR trim({col}) = '' OR {normalized} IN " \
                           "('unknown', 'unspecified', 'not specified', 'n/a', 'na', 'null') " \
                           f"OR regexp_matches(trim({col}), '^[0-9]+$'))"
            miss = con.execute(
                f"SELECT count(*) FILTER (WHERE {missing_expr}), count(*) FROM scoped"
            ).fetchone()
            facts.append((f"{col}_missing_rows_all_years", f"{miss[0]} of {miss[1]}"))
            by_year = con.execute(
                f"SELECT year(crash_date), count(*) FILTER (WHERE {missing_expr}), count(*) "
                f"FROM scoped GROUP BY 1 ORDER BY 1"
            ).fetchall()
            for yr, missing_count, total in by_year:
                facts.append((f"{col}_missing_share_{yr}", f"{missing_count}/{total} ({missing_count / total:.6%})"))
            invalid_numeric = con.execute(
                f"SELECT year(crash_date), count(*) FILTER (WHERE regexp_matches(trim({col}), '^[0-9]+$')) "
                f"FROM scoped GROUP BY 1 ORDER BY 1"
            ).fetchall()
            for yr, n in invalid_numeric:
                facts.append((f"{col}_impossible_numeric_values_{yr}", n))

            # Record the full observed categorical distribution to spot defaults,
            # malformed values, and year-to-year recording shifts.
            categories = con.execute(
                f"SELECT year(crash_date), coalesce({col}, '<NULL>') AS value, count(*) "
                f"FROM scoped GROUP BY 1, 2 ORDER BY 1, 3 DESC, 2"
            ).fetchall()
            for yr, value, n in categories:
                facts.append((f"{col}_value_{yr}_{value}", n))
            selected = con.execute(
                f"SELECT year(crash_date), count(*) FILTER (WHERE {col} = ?) "
                f"FROM scoped GROUP BY 1 ORDER BY 1",
                [SELECTED],
            ).fetchall()
            for yr, n in selected:
                facts.append((f"{col}_selected_value_{yr}_{SELECTED}", n))

        any_expr = " OR ".join(f"{c} = {quote(SELECTED)}" for c in FACTORS)
        any_counts = con.execute(
            f"SELECT year(crash_date), count(*) FILTER (WHERE {any_expr}), count(*) "
            f"FROM scoped GROUP BY 1 ORDER BY 1"
        ).fetchall()
        for yr, n, _total in any_counts:
            facts.append((f"any_selected_factor_rows_{yr}", n))

        # Empty/missing years are explicitly retained in the coverage facts.
        facts.append(("years_with_rows", ",".join(map(str, sorted(present_years))))
                     if present_years else ("years_with_rows", "none"))
        with (OUT / f"check_{option_id}.csv").open("w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["fact", "value"])
            writer.writerows(facts)


if __name__ == "__main__":
    main()
