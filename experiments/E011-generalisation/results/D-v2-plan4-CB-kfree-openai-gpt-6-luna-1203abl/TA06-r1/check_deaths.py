from pathlib import Path

import duckdb
import pandas as pd


rows = duckdb.sql(
    """
    SELECT crash_date, borough, number_of_motorist_killed
    FROM read_parquet('data/crashes.parquet')
    """
).df()
facts: list[tuple[str, str]] = []
facts.append(("rows with missing crash_date (cannot assign a plan year)", str(int(rows.crash_date.isna().sum()))))
dated = rows.loc[rows.crash_date.notna()].copy()
dated["year"] = pd.to_datetime(dated.crash_date).dt.year
facts.append(("first non-null crash_date in file", str(pd.to_datetime(dated.crash_date).min().date())))
facts.append(("last non-null crash_date in file", str(pd.to_datetime(dated.crash_date).max().date())))
known = {"BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"}
unknown = {"UNKNOWN", "UNKN", "N/A", "NA", "NONE", "UNSPECIFIED", "NOT REPORTED"}
for year, year_rows in dated.groupby("year", sort=True):
    dates = pd.to_datetime(year_rows.crash_date)
    start, end = dates.min().date(), dates.max().date()
    full = start == pd.Timestamp(year=int(year), month=1, day=1).date() and end == pd.Timestamp(year=int(year), month=12, day=31).date()
    facts.append((f"year {year}: date coverage", f"{start} through {end}; {'full calendar year' if full else 'partial'}"))
    facts.append((f"year {year}: all dated crash rows", str(len(year_rows))))
    text = year_rows.borough.astype("string").str.strip()
    upper = text.str.upper()
    facts.append((f"year {year}: borough missing/blank rows before borough filter", str(int((year_rows.borough.isna() | text.eq("").fillna(False)).sum()))))
    facts.append((f"year {year}: borough unknown/default rows before borough filter", str(int(upper.isin(unknown).sum()))))
    facts.append((f"year {year}: borough impossible/non-NYC value rows before borough filter", str(int((text.notna() & text.ne("") & ~upper.isin(known | unknown)).sum()))))
    for borough in ("Bronx", "Manhattan"):
        selected = year_rows.loc[upper.eq(borough.upper()).fillna(False)]
        deaths = selected.number_of_motorist_killed
        bad = int((deaths.isna() | deaths.lt(0).fillna(False)).sum())
        facts.append((f"year {year}, {borough}: rows matching borough before outcome-missing filter", str(len(selected))))
        facts.append((f"year {year}, {borough}: number_of_motorist_killed missing/impossible rows", str(bad)))
        facts.append((f"year {year}, {borough}: rows in planned population after missing/impossible outcome filter", str(len(selected) - bad)))

selected_year_rows = dated.loc[dated["year"].between(2013, 2025)]
selected_borough = selected_year_rows.borough.astype("string").str.strip()
missing_borough = int((selected_year_rows.borough.isna() | selected_borough.eq("").fillna(False)).sum())
facts.append(("years 2013-2025: all dated crash rows", str(len(selected_year_rows))))
facts.append(("years 2013-2025: borough missing/blank rows before borough filter", str(missing_borough)))
facts.append(("years 2013-2025: share of dated crash rows with borough missing/blank", f"{missing_borough / len(selected_year_rows):.6f}"))

Path("out/check_3.csv").write_text(pd.DataFrame(facts, columns=["fact", "value"]).to_csv(index=False), encoding="utf-8")
