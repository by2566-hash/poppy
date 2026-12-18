import json
from pathlib import Path
import re

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
UNKNOWN = {"", "unspecified", "unknown", "not known", "not reported", "not stated", "n/a", "na", "null", "none"}


def main():
    con = duckdb.connect()
    source = "read_parquet(?)"
    dates = con.execute(
        f"SELECT min(crash_date), max(crash_date), count(*), "
        f"count(*) FILTER (WHERE crash_date IS NULL) FROM {source}",
        [str(PARQUET)],
    ).fetchone()
    start, end, total_rows, missing_dates = dates
    year_rows = con.execute(
        f"SELECT year(crash_date) AS year, count(*) AS rows, min(crash_date) AS first_date, max(crash_date) AS last_date "
        f"FROM {source} GROUP BY year ORDER BY year",
        [str(PARQUET)],
    ).fetchdf()

    result = []
    result.append(("file_min_crash_date", str(start)))
    result.append(("file_max_crash_date", str(end)))
    result.append(("rows_all_years", int(total_rows)))
    result.append(("crash_date_missing_rows", int(missing_dates)))
    for row in year_rows.itertuples(index=False):
        result.append((f"rows_year_{row.year}", int(row.rows)))
        result.append((f"coverage_year_{row.year}", f"{row.first_date} through {row.last_date}"))

    final_population_rows = int(
        year_rows.loc[year_rows["year"].between(2013, 2025), "rows"].sum()
    )
    result.append(("rows_final_population_2013_2025", final_population_rows))

    year_list = [int(x) for x in year_rows["year"].tolist()]
    per_year: dict[int, dict] = {y: {} for y in year_list}
    for col in FACTORS:
        quoted = '"' + col + '"'
        stats = con.execute(
            f"SELECT year(crash_date) AS year, {quoted} AS value, count(*) AS n "
            f"FROM {source} GROUP BY year, {quoted}",
            [str(PARQUET)],
        ).fetchdf()
        for row in stats.itertuples(index=False):
            year = int(row.year)
            value = row.value
            n = int(row.n)
            normalized = "" if pd.isna(value) else str(value).strip().casefold()
            is_unknown = pd.isna(value) or normalized in UNKNOWN or re.fullmatch(r"\d+", normalized) is not None
            is_alcohol = normalized == "alcohol involvement"
            per_year[year].setdefault(col, {"missing": 0, "alcohol": 0, "unspecified": 0, "values": []})
            rec = per_year[year][col]
            rec["values"].append(("<NULL>" if pd.isna(value) else str(value), n))
            if is_unknown:
                rec["missing"] += n
            if normalized == "unspecified":
                rec["unspecified"] += n
            if is_alcohol:
                rec["alcohol"] += n

    for year in year_list:
        total = int(year_rows.loc[year_rows.year == year, "rows"].iloc[0])
        result.append((f"factor_status_rows_year_{year}", total))
        for col in FACTORS:
            rec = per_year[year].get(col, {"missing": 0, "alcohol": 0, "unspecified": 0, "values": []})
            missing = rec["missing"]
            result.append((f"{col}_missing_rows_year_{year}", missing))
            result.append((f"{col}_missing_share_year_{year}", round(missing / total, 6) if total else None))
            result.append((f"{col}_alcohol_match_rows_year_{year}", rec["alcohol"]))
            result.append((f"{col}_unspecified_rows_year_{year}", rec["unspecified"]))
            # The full category inventory establishes whether any additional factor labels
            # stand for missingness and makes selected-value counts auditable.
            for label, n in sorted(rec["values"], key=lambda pair: pair[0].casefold()):
                result.append((f"{col}_value_{label}_rows_year_{year}", n))

    checks = pd.DataFrame(result, columns=["fact", "value"])
    checks.to_csv(OUT / "check_1.csv", index=False)
    checks.to_csv(OUT / "check_2.csv", index=False)
    print(json.dumps({"start": str(start), "end": str(end), "years": year_rows.to_dict("records")}, default=str))


if __name__ == "__main__":
    main()
