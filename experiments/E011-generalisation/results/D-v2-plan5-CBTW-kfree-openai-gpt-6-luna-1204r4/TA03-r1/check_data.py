import csv
import json
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
YEARS = range(2013, 2026)
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
MISSING = {
    "", "unknown", "unspecified", "not specified", "not reported", "missing",
    "n/a", "na", "none", "null", "not applicable", "no data",
}


def main():
    con = duckdb.connect()
    path = str(DATA).replace("'", "''")
    where = "year(crash_date) between 2013 and 2025"
    facts_by_plan = {1: [], 2: []}

    def add(fact, value, plan_ids=(1, 2)):
        for plan_id in plan_ids:
            facts_by_plan[plan_id].append({"fact": fact, "value": value})

    counts = con.execute(
        f"""select year(crash_date) as yr, count(*) as n,
                   min(crash_date) as first_date, max(crash_date) as last_date
            from read_parquet('{path}') where {where}
            group by yr order by yr"""
    ).fetchall()
    for yr, n, first, last in counts:
        add(f"population_rows_year_{yr}", n)
        add(f"year_{yr}_coverage_dates", f"{first} through {last}")

    # Identify partial years at either file edge; date coverage only, no outcome data.
    edge_rows = con.execute(
        f"""select year(crash_date) as yr, min(crash_date), max(crash_date)
            from read_parquet('{path}') where crash_date is not null
            group by yr order by yr"""
    ).fetchall()
    for yr, first, last in edge_rows:
        if first.month != 1 or first.day != 1 or last.month != 12 or last.day != 31:
            add(f"partial_file_year_{yr}", f"partial coverage: {first} through {last}")

    for factor in FACTORS:
        grouped = con.execute(
            f"""select year(crash_date) as yr, {factor} as val, count(*) as n
                from read_parquet('{path}') where {where}
                group by yr, val order by yr, val"""
        ).fetchall()
        by_year = {yr: [] for yr in YEARS}
        for yr, val, n in grouped:
            label = "<NULL>" if val is None else str(val)
            by_year[yr].append((val, label, n))
            # Full per-value counts reveal selected values and any piled-up defaults.
            add(f"{factor}_year_{yr}_value_{label}", n)
        for yr in YEARS:
            n_rows = next((n for y, n, _, _ in counts if y == yr), 0)
            missing_n = 0
            selected_n = 0
            for val, label, n in by_year[yr]:
                normalized = "" if val is None else str(val).strip().lower()
                if normalized in MISSING:
                    missing_n += n
                if normalized == "unsafe speed":
                    selected_n += n
            share = missing_n / n_rows if n_rows else None
            add(f"{factor}_year_{yr}_missing_count", missing_n)
            add(f"{factor}_year_{yr}_missing_share", f"{share:.8f}" if share is not None else "n/a")
            add(f"{factor}_year_{yr}_Unsafe Speed_rows", selected_n)

    known_expr = " or ".join(
        f"(lower(trim(coalesce({factor}, ''))) not in ({','.join(repr(x) for x in sorted(MISSING))}))"
        for factor in FACTORS
    )
    known_by_year = con.execute(
        f"""select year(crash_date) as yr,
                   count(*) filter (where {known_expr}) as at_least_one_known_factor
            from read_parquet('{path}') where {where}
            group by yr order by yr"""
    ).fetchall()
    for yr, n in known_by_year:
        total = next((row_count for y, row_count, _, _ in counts if y == yr), 0)
        add(f"rows_year_{yr}_with_any_known_factor", n)
        add(f"rows_year_{yr}_with_no_known_factor", total - n)
        add(f"rows_year_{yr}_share_with_no_known_factor", f"{(total - n) / total:.8f}" if total else "n/a")
        add(f"plan_2_year_{yr}_denominator_rows_with_any_known_factor", n, (2,))
        add(f"plan_2_year_{yr}_rows_excluded_no_known_factor", total - n, (2,))

    # Plan 2's filter is also assessed before applying it, per the requested protocol.
    # These per-year selected-value rows and missing shares are already recorded above.
    for plan_id, facts in facts_by_plan.items():
        with (OUT / f"check_{plan_id}.csv").open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=["fact", "value"])
            writer.writeheader()
            writer.writerows(facts)


if __name__ == "__main__":
    main()
