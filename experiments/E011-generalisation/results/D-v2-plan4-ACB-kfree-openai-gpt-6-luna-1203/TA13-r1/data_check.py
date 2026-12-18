import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"


def zip_status(value):
    if value is None:
        return "missing"
    text = str(value).strip().upper()
    if not text or text in {"UNKNOWN", "UNK", "N/A", "NA", "NULL", "NONE", "MISSING"}:
        return "missing"
    if text in {"0", "00000", "99999"}:
        return "default"
    if len(text) != 5 or not text.isdigit() or not 10001 <= int(text) <= 11697:
        return "impossible"
    return "valid"


def save(framing_id, facts):
    path = OUT / f"check_{framing_id}.csv"
    with path.open("w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


con = duckdb.connect()
for framing_id in (1, 2):
    extra = ", number_of_persons_injured, number_of_persons_killed" if framing_id == 2 else ""
    data = con.execute(
        f"""
        SELECT CAST(crash_date AS DATE) AS crash_date,
               CAST(zip_code AS VARCHAR) AS zip_code{extra}
        FROM read_parquet(?)
        """,
        [str(PARQUET)],
    ).fetchdf()
    data["year"] = data["crash_date"].dt.year
    dated = data[data["crash_date"].notna()].copy()
    represented_years = sorted(int(y) for y in dated["year"].unique())
    first_date = dated["crash_date"].min()
    last_date = dated["crash_date"].max()
    partial_years = set()
    for year in represented_years:
        year_dates = dated.loc[dated["year"] == year, "crash_date"]
        year_start = year_dates.min().date()
        year_end = year_dates.max().date()
        if year_start.isoformat() != f"{year}-01-01" or year_end.isoformat() != f"{year}-12-31":
            partial_years.add(year)
    years = [year for year in represented_years if year not in partial_years]
    plan_rows = dated[dated["year"].isin(years)].copy()
    complete = None
    if framing_id == 2:
        complete = plan_rows[
            plan_rows["number_of_persons_injured"].notna()
            & plan_rows["number_of_persons_killed"].notna()
        ].copy()

    facts = []
    facts.append(("calendar years represented", ", ".join(map(str, represented_years))))
    facts.append(("rows with missing crash_date (not assignable to a plan year)", int(data["crash_date"].isna().sum())))
    facts.append(("observed date span", f"{first_date.date()} through {last_date.date()}"))
    facts.append(("final plan years (complete calendar years between partial boundaries)", ", ".join(map(str, years))))
    for year in represented_years:
        year_rows = dated[dated["year"] == year]
        year_start = year_rows["crash_date"].min().date()
        year_end = year_rows["crash_date"].max().date()
        facts.append((f"year {year}: observed date span", f"{year_start} through {year_end}"))
        facts.append((f"year {year}: dated crash rows before outcome filter", len(year_rows)))
        if year in years and framing_id == 2:
            year_complete = complete[complete["year"] == year]
            facts.append((f"year {year}: rows in final complete-outcome population", len(year_complete)))
            facts.append((f"year {year}: rows excluded for either outcome field missing", len(plan_rows[plan_rows["year"] == year]) - len(year_complete)))
        elif year in years:
            facts.append((f"year {year}: rows in final population", len(year_rows)))

    facts.append(("years covered only in part based on per-year observed start/end dates", ", ".join(map(str, sorted(partial_years))) if partial_years else "none evident from per-year boundaries"))
    facts.append(("rows in partial years excluded from final plan", int(dated[dated["year"].isin(partial_years)].shape[0])))

    zip_population = plan_rows if framing_id == 1 else complete
    statuses = zip_population["zip_code"].map(zip_status)
    n = len(zip_population)
    for category in ("missing", "default", "impossible"):
        count = int((statuses == category).sum())
        facts.append((f"ZIP grouping value {category}: rows in final population", count))
        facts.append((f"ZIP grouping value {category}: share of final population", f"{count / n:.6%}" if n else "not applicable"))
    facts.append(("ZIP grouping value valid: rows in final population", int((statuses == "valid").sum())))

    if framing_id == 2:
        for column in ("number_of_persons_injured", "number_of_persons_killed"):
            count = int(plan_rows[column].isna().sum())
            facts.append((f"{column}: missing rows before filter across plan years", count))
            facts.append((f"{column}: share missing before filter across plan years", f"{count / len(plan_rows):.6%}" if len(plan_rows) else "not applicable"))
        any_missing = plan_rows[["number_of_persons_injured", "number_of_persons_killed"]].isna().any(axis=1)
        count = int(any_missing.sum())
        facts.append(("rows excluded because either summed outcome field is missing", count))
        facts.append(("share excluded because either summed outcome field is missing", f"{count / len(plan_rows):.6%}" if len(plan_rows) else "not applicable"))

    save(framing_id, facts)

con.close()
