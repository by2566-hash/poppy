from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
YEARS = range(2013, 2026)
KNOWN_BOROUGHS = {"BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"}
UNKNOWN_WORDS = {"UNKNOWN", "UNSPECIFIED", "NOT REPORTED", "NOT KNOWN", "N/A", "NA", "NONE", "NULL", "NAN"}


def main():
    con = duckdb.connect()
    source = str(DATA).replace("'", "''")
    rows = con.execute(
        f"""
        SELECT CAST(crash_date AS DATE) AS crash_date, borough
        FROM read_parquet('{source}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        """
    ).df()
    rows["year"] = pd.to_datetime(rows["crash_date"]).dt.year
    normalized = rows["borough"].astype("string").str.strip().str.upper()
    is_null = rows["borough"].isna()
    is_blank = normalized.eq("").fillna(False)
    is_unknown = normalized.isin(UNKNOWN_WORDS).fillna(False)
    is_invalid = ~(is_null | is_blank | is_unknown | normalized.isin(KNOWN_BOROUGHS).fillna(False))

    facts = []

    def add(fact, value):
        facts.append({"fact": fact, "value": value})

    add("rows_in_plan_population_2013_2025", len(rows))
    add("crash_date_missing_or_invalid_rows_in_plan_population", 0)
    add("borough_null_rows", int(is_null.sum()))
    add("borough_empty_or_whitespace_rows", int(is_blank.sum()))
    add("borough_unknown_word_rows", int(is_unknown.sum()))
    add("borough_unrecognized_nonempty_rows", int(is_invalid.sum()))
    add("borough_missing_or_unrecognized_rows", int((is_null | is_blank | is_unknown | is_invalid).sum()))
    add("borough_default_pileup", "No known borough is a default; NULL/blank/unknown/unrecognized values are counted separately above.")

    year_summary = rows.groupby("year").agg(
        rows=("crash_date", "size"),
        first_date=("crash_date", "min"),
        last_date=("crash_date", "max"),
    )
    for year in YEARS:
        if year in year_summary.index:
            entry = year_summary.loc[year]
            first_date = pd.Timestamp(entry["first_date"]).date()
            last_date = pd.Timestamp(entry["last_date"]).date()
            complete_span = first_date.isoformat() == f"{year}-01-01" and last_date.isoformat() == f"{year}-12-31"
            add(f"year_{year}_rows", int(entry["rows"]))
            add(f"year_{year}_first_date", first_date.isoformat())
            add(f"year_{year}_last_date", last_date.isoformat())
            add(f"year_{year}_covers_only_part_of_year", str(not complete_span).lower())
        else:
            add(f"year_{year}_rows", 0)
            add(f"year_{year}_first_date", "none")
            add(f"year_{year}_last_date", "none")
            add(f"year_{year}_covers_only_part_of_year", "true (no rows)")

    borough_counts = normalized.fillna("<NULL>").replace("", "<BLANK>").value_counts(dropna=False)
    for value, count in borough_counts.items():
        add(f"borough_value_rows[{value}]", int(count))

    pd.DataFrame(facts).to_csv(OUT / "check_1.csv", index=False)
    pd.DataFrame(facts).to_csv(OUT / "check_2.csv", index=False)
    print(pd.DataFrame(facts).to_string(index=False))


if __name__ == "__main__":
    main()
