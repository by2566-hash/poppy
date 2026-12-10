import csv
import duckdb


con = duckdb.connect()
source = "read_parquet('data/crashes.parquet')"
years = list(range(2013, 2026))
coverage = con.execute(
    f"SELECT year(crash_date) AS year, min(crash_date) AS first_date, "
    f"max(crash_date) AS last_date FROM {source} WHERE crash_date IS NOT NULL "
    "GROUP BY year ORDER BY year"
).fetchdf()
partial_edge_rows = con.execute(
    f"SELECT year(crash_date) AS year, count(*) AS rows, "
    "count(*) FILTER (WHERE upper(trim(coalesce(borough, ''))) = 'MANHATTAN') AS manhattan_rows "
    f"FROM {source} WHERE year(crash_date) IN (2012, 2026) GROUP BY year ORDER BY year"
).fetchdf()
null_date_rows = con.execute(
    f"SELECT count(*) FROM {source} WHERE crash_date IS NULL"
).fetchone()[0]

for plan_id, outcomes in {
    1: ["number_of_persons_injured", "number_of_persons_killed"],
    2: ["number_of_persons_killed"],
    3: ["number_of_persons_killed"],
}.items():
    cols = ["crash_date", "borough", "on_street_name"] + outcomes
    df = con.execute(
        f"SELECT {', '.join(cols)} FROM {source} "
        "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
    ).fetchdf()
    df["year"] = df["crash_date"].dt.year
    df["borough_text"] = df["borough"].fillna("").astype(str).str.strip()
    df["street_text"] = df["on_street_name"].fillna("").astype(str).str.strip()
    borough_norm = df["borough_text"].str.upper()
    street_norm = df["street_text"].str.upper()
    borough_unknown = borough_norm.isin(["", "UNKNOWN", "UNKN", "N/A", "NA", "NONE", "NULL", "NOT REPORTED", "UNSPECIFIED"])
    borough_valid = borough_norm.isin(["MANHATTAN", "BRONX", "BROOKLYN", "QUEENS", "STATEN ISLAND"])
    street_unknown = street_norm.isin(["", "UNKNOWN", "UNKN", "N/A", "NA", "NONE", "NULL", "NOT REPORTED", "UNSPECIFIED"])
    street_placeholder = street_norm.isin(["NO NAME", "NO STREET", "UNNAMED", "UNNAMED STREET", "UNKNOWN STREET", "NAN", "NIL", "-", "?"])
    street_numeric = df["street_text"].str.fullmatch(r"[+-]?\d+(?:\.\d+)?", na=False)
    street_unknown_group = street_unknown | street_placeholder | street_numeric | (street_norm == "0")
    records = []

    def add(fact, value):
        records.append((fact, value))

    add("analysis_years", "2013-2025 inclusive (complete calendar-year endpoints)")
    add("all_rows_with_nonnull_crash_date", len(df))
    add("rows_with_missing_crash_date_not_used", int(null_date_rows))
    for year in years:
        yearly = df[df["year"] == year]
        manhattan = yearly[borough_norm.loc[yearly.index] == "MANHATTAN"]
        add(f"year_{year}_rows_all_boroughs", len(yearly))
        add(f"year_{year}_rows_manhattan", len(manhattan))
        first = yearly["crash_date"].min()
        last = yearly["crash_date"].max()
        is_partial = first.month != 1 or first.day != 1 or last.month != 12 or last.day != 31
        add(f"year_{year}_coverage", f"{first.date()} to {last.date()}; {'partial' if is_partial else 'full-year endpoints'}")

    add("borough_missing_null", int(df["borough"].isna().sum()))
    add("borough_missing_blank_or_unknown_like", int(borough_unknown.sum()))
    add("borough_missing_blank_or_unknown_like_share_of_analysis_year_rows", f"{borough_unknown.sum() / max(len(df), 1):.6f}")
    add("borough_unrecognized_nonmissing", int((~borough_valid & ~borough_unknown).sum()))
    add("borough_manhattan_rows", int((borough_norm == "MANHATTAN").sum()))
    add("street_missing_null_manhattan_rows", int(df.loc[borough_norm == "MANHATTAN", "on_street_name"].isna().sum()))
    manhattan_mask = borough_norm == "MANHATTAN"
    add("street_missing_blank_or_unknown_like_manhattan_rows", int((street_unknown & manhattan_mask).sum()))
    add("street_missing_or_impossible_manhattan_rows", int((street_unknown_group & manhattan_mask).sum()))
    add("street_missing_or_impossible_share_of_manhattan_rows", f"{(street_unknown_group & manhattan_mask).sum() / max(int(manhattan_mask.sum()), 1):.6f}")
    add("street_default_zero_manhattan_rows", int(((street_norm == "0") & manhattan_mask).sum()))
    add("street_missing_placeholder_manhattan_rows", int((street_placeholder & manhattan_mask).sum()))
    add("street_impossible_numeric_only_manhattan_rows", int((street_numeric & manhattan_mask).sum()))
    add("street_missing_blank_or_unknown_like_share_of_manhattan_rows", f"{(street_unknown & manhattan_mask).sum() / max(int(manhattan_mask.sum()), 1):.6f}")
    add("street_default_zero_share_of_manhattan_rows", f"{((street_norm == '0') & manhattan_mask).sum() / max(int(manhattan_mask.sum()), 1):.6f}")
    for outcome in outcomes:
        add(f"{outcome}_missing_manhattan_rows", int(df.loc[manhattan_mask, outcome].isna().sum()))
        add(f"{outcome}_missing_manhattan_share", f"{df.loc[manhattan_mask, outcome].isna().mean():.6f}")

    if plan_id == 3:
        named_known = manhattan_mask & ~street_unknown_group & df["number_of_persons_killed"].notna()
        group_sizes = df.loc[named_known].groupby("street_text").size()
        add("named_street_groups_with_at_least_500_known_outcome_rows", int((group_sizes >= 500).sum()))
        add("named_street_groups_below_500_known_outcome_rows", int((group_sizes < 500).sum()))
        add("named_street_known_outcome_rows_excluded_below_500_threshold", int(group_sizes[group_sizes < 500].sum()))

    add("partial_edge_years_in_file", "; ".join(
        f"{int(r.year)}: {r.first_date.date()} to {r.last_date.date()}" for r in coverage.itertuples()
        if r.first_date.month != 1 or r.first_date.day != 1 or r.last_date.month != 12 or r.last_date.day != 31
    ))
    for r in partial_edge_rows.itertuples():
        add(f"partial_year_{int(r.year)}_rows_not_used", int(r.rows))
        add(f"partial_year_{int(r.year)}_manhattan_rows_not_used", int(r.manhattan_rows))

    with open(f"out/check_{plan_id}.csv", "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["fact", "value"])
        writer.writerows(records)
