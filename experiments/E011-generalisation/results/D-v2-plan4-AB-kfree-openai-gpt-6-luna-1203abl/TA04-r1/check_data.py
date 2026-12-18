from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = (
    "", "unknown", "not known", "unspecified", "not specified", "not reported",
    "not available", "not applicable", "n/a", "na", "null", "none",
)


def run_check(plan_id: int) -> None:
    con = duckdb.connect()
    parquet_path = str(DATA).replace("'", "''")
    con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{parquet_path}')")
    facts: list[tuple[str, str]] = []

    def add(fact: str, value: object) -> None:
        facts.append((fact, str(value)))

    dated = "crash_date IS NOT NULL"
    add("rows_with_null_crash_date_excluded_from_yearly_population", con.execute(
        "SELECT count(*) FROM crashes WHERE crash_date IS NULL"
    ).fetchone()[0])
    total = con.execute(f"SELECT count(*) FROM crashes WHERE {dated}").fetchone()[0]
    add("population_rows_all_years_nonnull_crash_date", total)
    years = con.execute(
        "SELECT year(crash_date) AS yr, count(*) AS n, min(crash_date) AS first_date, "
        "max(crash_date) AS last_date FROM crashes WHERE crash_date IS NOT NULL "
        "GROUP BY yr ORDER BY yr"
    ).fetchall()
    for yr, n, first_date, last_date in years:
        add(f"population_rows_year_{yr}", n)
        add(f"date_extent_year_{yr}", f"{first_date} through {last_date}")
        first_partial = first_date.month != 1 or first_date.day != 1
        last_partial = last_date.month != 12 or last_date.day != 31
        if first_partial or last_partial:
            sides = ",".join(x for x, yes in (("start", first_partial), ("end", last_partial)) if yes)
            add(f"partial_coverage_year_{yr}", f"yes; observed date extent does not reach calendar {sides}")
        else:
            add(f"partial_coverage_year_{yr}", "no indication from observed date extent")

    for col in ["crash_date", *FACTORS]:
        if col == "crash_date":
            continue
        # Slots may legitimately be empty when fewer factors are recorded. Keep
        # their missing/default counts visible; the all-slots check below shows
        # the crash rows with no informative contributing-factor entry at all.
        qcol = f'"{col}"'
        missing_expr = (
            f"{qcol} IS NULL OR lower(trim(CAST({qcol} AS VARCHAR))) IN "
            f"({', '.join(repr(v) for v in UNKNOWN)})"
        )
        missing = con.execute(
            f"SELECT count(*) FROM crashes WHERE {dated} AND ({missing_expr})"
        ).fetchone()[0]
        unspecified = con.execute(
            f"SELECT count(*) FROM crashes WHERE {dated} "
            f"AND lower(trim(CAST({qcol} AS VARCHAR))) = 'unspecified'"
        ).fetchone()[0]
        add(f"missing_or_unknown_{col}_rows", missing)
        add(f"default_unspecified_{col}_rows", unspecified)
        add(
            f"impossible_label_audit_{col}",
            "not assessable: the supplied schema has no allowed factor-value codebook; "
            "no factor label is treated as impossible or excluded on that basis",
        )

    all_factor_missing = " AND ".join(
        f'("{col}" IS NULL OR lower(trim(CAST("{col}" AS VARCHAR))) IN '
        f"({', '.join(repr(v) for v in UNKNOWN)}))"
        for col in FACTORS
    )
    add("rows_with_no_informative_contributing_factor_slot_all_years", con.execute(
        f"SELECT count(*) FROM crashes WHERE {dated} AND ({all_factor_missing})"
    ).fetchone()[0])
    for yr, _, _, _ in years:
        n = con.execute(
            f"SELECT count(*) FROM crashes WHERE year(crash_date) = {int(yr)} AND ({all_factor_missing})"
        ).fetchone()[0]
        add(f"rows_with_no_informative_contributing_factor_slot_year_{yr}", n)

    pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / f"check_{plan_id}.csv", index=False)
    con.close()


if __name__ == "__main__":
    run_check(1)
    run_check(2)
