from pathlib import Path

import duckdb
import pandas as pd


DATA = "data/crashes.parquet"
OUT = Path("out")
KNOWN_BOROUGHS = {"BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"}
UNKNOWN_BOROUGHS = {"UNKNOWN", "UNKN", "N/A", "NA", "NONE", "UNSPECIFIED", "NOT REPORTED"}


def run_check(option_id: int) -> None:
    # These are the only columns used by either initial plan's row checks.
    rows = duckdb.sql(
        f"""
        SELECT crash_date, borough, number_of_motorist_injured
        FROM read_parquet('{DATA}')
        """
    ).df()
    facts: list[tuple[str, str]] = []

    date_missing = int(rows["crash_date"].isna().sum())
    facts.append(("rows with missing crash_date (cannot assign a plan year)", str(date_missing)))
    dated = rows.loc[rows["crash_date"].notna()].copy()
    dated["year"] = pd.to_datetime(dated["crash_date"]).dt.year
    if dated.empty:
        raise ValueError("No non-null crash_date values; the planned annual analysis has no rows.")

    min_date = pd.to_datetime(dated["crash_date"]).min().date()
    max_date = pd.to_datetime(dated["crash_date"]).max().date()
    years = sorted(dated["year"].unique().tolist())
    facts.append(("first non-null crash_date in file", str(min_date)))
    facts.append(("last non-null crash_date in file", str(max_date)))
    for year in years:
        year_start = pd.Timestamp(year=int(year), month=1, day=1).date()
        year_end = pd.Timestamp(year=int(year), month=12, day=31).date()
        dates = pd.to_datetime(dated.loc[dated["year"] == year, "crash_date"])
        start = dates.min().date()
        end = dates.max().date()
        partial = start > year_start or end < year_end
        facts.append((f"year {year}: date coverage", f"{start} through {end}; {'partial' if partial else 'full calendar year'}"))

        year_rows = dated.loc[dated["year"] == year]
        facts.append((f"year {year}: all dated crash rows", str(len(year_rows))))
        borough_text = year_rows["borough"].astype("string").str.strip()
        null_or_blank = int((year_rows["borough"].isna() | borough_text.eq("").fillna(False)).sum())
        upper = borough_text.str.upper()
        unknown = int(upper.isin(UNKNOWN_BOROUGHS).sum())
        invalid = int((borough_text.notna() & borough_text.ne("") & ~upper.isin(KNOWN_BOROUGHS | UNKNOWN_BOROUGHS)).sum())
        facts.append((f"year {year}: borough missing/blank rows before borough filter", str(null_or_blank)))
        facts.append((f"year {year}: borough unknown/default rows before borough filter", str(unknown)))
        facts.append((f"year {year}: borough impossible/non-NYC value rows before borough filter", str(invalid)))

        for borough in ("Bronx", "Manhattan"):
            selected = year_rows.loc[upper.eq(borough.upper()).fillna(False)]
            motorist = selected["number_of_motorist_injured"]
            bad_outcome = int((motorist.isna() | motorist.lt(0).fillna(False)).sum())
            usable = len(selected) - bad_outcome
            facts.append((f"year {year}, {borough}: rows matching borough before outcome-missing filter", str(len(selected))))
            facts.append((f"year {year}, {borough}: number_of_motorist_injured missing/impossible rows", str(bad_outcome)))
            facts.append((f"year {year}, {borough}: rows in planned population after missing/impossible outcome filter", str(usable)))

    selected_year_rows = dated.loc[dated["year"].between(2013, 2025)]
    selected_borough = selected_year_rows["borough"].astype("string").str.strip()
    missing_borough = int((selected_year_rows["borough"].isna() | selected_borough.eq("").fillna(False)).sum())
    facts.append(("years 2013-2025: all dated crash rows", str(len(selected_year_rows))))
    facts.append(("years 2013-2025: borough missing/blank rows before borough filter", str(missing_borough)))
    facts.append(("years 2013-2025: share of dated crash rows with borough missing/blank", f"{missing_borough / len(selected_year_rows):.6f}"))

    OUT.joinpath(f"check_{option_id}.csv").write_text(
        pd.DataFrame(facts, columns=["fact", "value"]).to_csv(index=False),
        encoding="utf-8",
    )


for option in (1, 2):
    run_check(option)
