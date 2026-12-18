import csv
from pathlib import Path

import duckdb


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "crashes.parquet"
YEARS = range(2022, 2026)
ZONE = "borough is Manhattan and 40.4 <= latitude < 40.768"


def save_facts(path, facts):
    with path.open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["fact", "value"])
        writer.writerows(facts)


con = duckdb.connect()
date_facts = con.execute(
    """SELECT min(crash_date), max(crash_date), count(*) FILTER (WHERE crash_date IS NULL)
       FROM read_parquet(?)""",
    [str(DATA)],
).fetchone()

for option_id in (1, 2):
    outcome_column = ", number_of_persons_injured" if option_id == 2 else ""
    # These are the only columns used in either plan's filters, grouping, or measure.
    rows = con.execute(
        f"""SELECT crash_date, borough, latitude{outcome_column}
            FROM read_parquet(?)
            WHERE crash_date >= DATE '2022-01-01' AND crash_date < DATE '2026-01-01'""",
        [str(DATA)],
    ).fetchdf()
    rows["year"] = rows["crash_date"].dt.year
    facts = [
        ("file_first_crash_date", str(date_facts[0])),
        ("file_last_crash_date", str(date_facts[1])),
        ("rows_with_missing_crash_date_in_file", int(date_facts[2])),
    ]

    for year in YEARS:
        yr = rows[rows["year"] == year]
        facts.append((f"year_{year}_full_file_rows_with_dated_record", len(yr)))
        low = yr["crash_date"].min()
        high = yr["crash_date"].max()
        facts.append((f"year_{year}_first_crash_date", str(low.date()) if len(yr) else "none"))
        facts.append((f"year_{year}_last_crash_date", str(high.date()) if len(yr) else "none"))
        complete = bool(len(yr) and low.date().isoformat() == f"{year}-01-01" and high.date().isoformat() == f"{year}-12-31")
        facts.append((f"year_{year}_coverage_is_partial_or_unverified", "no (date endpoints span calendar year)" if complete else "yes/uncertain (date endpoints do not span calendar year)"))

        borough = yr["borough"]
        borough_text = borough.astype("string").str.strip()
        borough_unknown = borough_text.str.upper().isin(["UNKNOWN", "UNSPECIFIED", "N/A", "NA", "NAN", "NONE", "NULL", "UNDEFINED", "NOT KNOWN", "NOT SPECIFIED", "?"])
        facts.append((f"year_{year}_borough_missing_null_empty_or_unknown_before_filter", int((borough.isna() | borough_text.eq("") | borough_unknown).sum())))
        facts.append((f"year_{year}_borough_rows_at_default_value_before_filter", int(borough_text.str.upper().isin(["0", "UNKNOWN"]).sum())))

        lat = yr["latitude"]
        facts.append((f"year_{year}_latitude_missing_before_filter", int(lat.isna().sum())))
        facts.append((f"year_{year}_latitude_impossible_outside_minus90_to90_before_filter", int(((lat < -90) | (lat > 90)).sum())))
        facts.append((f"year_{year}_latitude_at_default_zero_before_filter", int((lat == 0).sum())) )

        manhattan = borough_text.str.upper().eq("MANHATTAN")
        facts.append((f"year_{year}_manhattan_rows_with_latitude_missing_before_coordinate_filter", int((manhattan & lat.isna()).sum())))
        facts.append((f"year_{year}_manhattan_rows_with_latitude_at_default_zero_before_coordinate_filter", int((manhattan & (lat == 0)).sum())))
        facts.append((f"year_{year}_manhattan_rows_outside_latitude_proxy_range_before_coordinate_filter", int((manhattan & lat.notna() & ((lat < 40.4) | (lat >= 40.768))).sum())))

        geo = yr[
            yr["borough"].astype("string").str.strip().str.upper().eq("MANHATTAN")
            & yr["latitude"].notna()
            & (yr["latitude"] >= 40.4)
            & (yr["latitude"] < 40.768)
        ]
        facts.append((f"year_{year}_rows_in_proxy_toll_zone_option_1_population", len(geo)))
        if option_id == 1:
            facts.append((f"year_{year}_option_1_population_rows", len(geo)))
        else:
            injured = geo["number_of_persons_injured"]
            facts.append((f"year_{year}_persons_injured_missing_in_proxy_zone_before_outcome_filter", int(injured.isna().sum())))
            facts.append((f"year_{year}_persons_injured_impossible_negative_in_proxy_zone_before_outcome_filter", int((injured < 0).sum())))
            known = geo[injured.notna() & (injured >= 0)]
            facts.append((f"year_{year}_option_2_known_outcome_denominator_rows", len(known)))

    save_facts(OUT / f"check_{option_id}.csv", facts)

con.close()
