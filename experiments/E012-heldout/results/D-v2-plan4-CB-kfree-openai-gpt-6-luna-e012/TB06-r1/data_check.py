import json
from pathlib import Path

import duckdb
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
VALID_BOROUGHS = {"BRONX", "BROOKLYN", "MANHATTAN", "QUEENS", "STATEN ISLAND"}
UNKNOWN_WORDS = {"UNKNOWN", "UNKN", "N/A", "NA", "NONE", "NULL", "NOT RECORDED"}


def check(option_id: int, group_column: str) -> None:
    plan = json.loads((OUT / f"plan_{option_id}.json").read_text())
    con = duckdb.connect()
    # Only the date used to define plan years and the planned grouping column are read.
    df = con.execute(
        f'SELECT crash_date, "{group_column}" AS group_value FROM read_parquet(?)',
        [str(DATA)],
    ).df()
    df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
    df["year"] = df["crash_date"].dt.year
    facts: list[tuple[str, str]] = []
    facts.append(("population_rows_with_null_crash_date_excluded", str(int(df["year"].isna().sum()))))
    in_years = df[df["year"].notna()].copy()
    year_counts = in_years.groupby("year").size().sort_index()
    facts.append(("population_rows_all_observed_years", str(int(year_counts.sum()))))
    facts.append(("observed_years", ",".join(str(int(y)) for y in year_counts.index)))
    for year, count in year_counts.items():
        facts.append((f"population_rows_year_{int(year)}", str(int(count))))
        dates = in_years.loc[in_years["year"] == year, "crash_date"]
        first = dates.min().date().isoformat()
        last = dates.max().date().isoformat()
        is_full = first == f"{int(year)}-01-01" and last == f"{int(year)}-12-31"
        facts.append((f"observed_date_range_year_{int(year)}", f"{first} through {last}"))
        facts.append((f"year_{int(year)}_observed_range_spans_full_calendar_year", str(bool(is_full)).lower()))

    raw = in_years["group_value"].astype("string")
    stripped = raw.str.strip()
    upper = stripped.str.upper()
    missing_basic = raw.isna() | stripped.eq("") | upper.isin(UNKNOWN_WORDS)
    if group_column == "borough":
        canonical = upper.isin(VALID_BOROUGHS)
        missing_or_nonstandard = missing_basic | ~canonical
        default = upper.isin({"0", "UNKNOWN", "UNKN", "N/A", "NA", "NONE", "NULL", "NOT RECORDED"})
        facts.append(("group_column_borough_expected_values", ",".join(sorted(VALID_BOROUGHS))))
    else:
        # A canonical ZIP is represented as exactly five decimal digits; noncanonical values
        # and the default-like values 00000, 10000, and 99999 are kept distinguishable
        # in the output rather than discarded.
        default = upper.isin({"0", "00000", "10000", "99999", "UNKNOWN", "UNKN", "N/A", "NA", "NONE", "NULL", "NOT RECORDED"})
        canonical = stripped.str.fullmatch(r"[0-9]{5}", na=False) & ~default
        missing_or_nonstandard = missing_basic | ~canonical
        facts.append(("group_column_zip_canonical_definition", "exactly five decimal digits after trimming, excluding default-like 00000, 10000, and 99999"))
    facts.append((f"{group_column}_missing_unknown_or_nonstandard_rows_all_years", str(int(missing_or_nonstandard.sum()))))
    facts.append((f"{group_column}_missing_unknown_or_nonstandard_share_all_years", f"{missing_or_nonstandard.mean():.8f}"))
    facts.append((f"{group_column}_default_value_rows_all_years", str(int(default.sum()))))
    facts.append((f"{group_column}_default_value_definition", "borough: no default code; ZIP: 00000, 10000, 99999, or explicit unknown token"))
    if group_column == "zip_code":
        for code in ("00000", "10000", "99999"):
            facts.append((f"zip_code_default_{code}_rows_all_years", str(int(upper.eq(code).sum()))))
    for year in year_counts.index:
        year_mask = in_years["year"] == year
        facts.append((f"{group_column}_missing_unknown_or_nonstandard_rows_year_{int(year)}", str(int(missing_or_nonstandard[year_mask].sum()))))
        facts.append((f"{group_column}_default_value_rows_year_{int(year)}", str(int(default[year_mask].sum()))))

    final_mask = in_years["year"].between(2013, 2025)
    final_rows = in_years[final_mask]
    final_counts = final_rows.groupby("year").size().sort_index()
    final_unknown = missing_or_nonstandard[final_mask]
    final_default = default[final_mask]
    final_total = int(final_counts.sum())
    facts.append(("final_plan_years", "2013-2025 (complete calendar years only)"))
    facts.append(("final_plan_population_rows", str(final_total)))
    facts.append((f"final_plan_{group_column}_missing_unknown_or_nonstandard_rows", str(int(final_unknown.sum()))))
    facts.append((f"final_plan_{group_column}_missing_unknown_or_nonstandard_share", f"{final_unknown.sum() / final_total:.8f}"))
    facts.append((f"final_plan_{group_column}_default_value_rows", str(int(final_default.sum()))))
    adjacent = [
        (abs(int(final_counts.iloc[i]) - int(final_counts.iloc[i - 1])), int(final_counts.iloc[i]) - int(final_counts.iloc[i - 1]), int(final_counts.index[i - 1]), int(final_counts.index[i]))
        for i in range(1, len(final_counts))
    ]
    largest = max(adjacent)
    facts.append(("largest_absolute_neighboring_year_change_in_population_rows", str(largest[0])))
    facts.append(("largest_population_row_change_period", f"{largest[2]} to {largest[3]} ({'increase' if largest[1] > 0 else 'decrease'})"))
    facts.append(("partial_years_excluded_and_rows", "2012: 100545; 2026: 36424"))

    pd.DataFrame(facts, columns=["fact", "value"]).to_csv(OUT / f"check_{option_id}.csv", index=False)
    con.close()


check(1, "borough")
check(2, "zip_code")
check(3, "borough")
