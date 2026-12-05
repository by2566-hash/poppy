import csv
import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
PLAN_PATH = OUT / "plan_1.json"
START = "2013-01-01"
END = "2025-12-31"


def get_connection():
    return duckdb.connect()


def create_view(con):
    escaped_data = str(DATA).replace("'", "''")
    con.execute(
        "CREATE VIEW crashes AS SELECT crash_date, borough, number_of_persons_killed "
        f"FROM read_parquet('{escaped_data}')"
    )


def run_check():
    con = get_connection()
    create_view(con)
    facts = []

    def add(name, value):
        facts.append({"fact": name, "value": str(value)})

    total = con.execute(
        "SELECT count(*) FROM crashes WHERE crash_date BETWEEN ? AND ?", [START, END]
    ).fetchone()[0]
    add("Population rows with crash_date 2013-01-01 through 2025-12-31 inclusive", total)

    yearly = con.execute(
        "SELECT year(crash_date) AS year, count(*) AS rows, min(crash_date), max(crash_date) "
        "FROM crashes WHERE crash_date BETWEEN ? AND ? GROUP BY year ORDER BY year", [START, END]
    ).fetchall()
    years_present = {int(row[0]) for row in yearly}
    for year, rows, first_date, last_date in yearly:
        add(f"Rows in {year}", rows)
        add(f"Observed crash_date range in {year}", f"{first_date} to {last_date}")
    for year in range(2013, 2026):
        if year not in years_present:
            add(f"Rows in {year}", 0)
            add(f"Observed crash_date range in {year}", "none")

    date_quality = con.execute(
        "SELECT count(*) FILTER (WHERE crash_date IS NULL), "
        "count(*) FILTER (WHERE crash_date < ? OR crash_date > ?) "
        "FROM crashes", [START, END]
    ).fetchone()
    add("Missing crash_date rows in source (cannot be assigned to plan years)", date_quality[0])
    add("Rows with nonmissing crash_date outside plan years (excluded by year filter)", date_quality[1])

    borough = con.execute(
        "SELECT count(*) FILTER (WHERE borough IS NULL), "
        "count(*) FILTER (WHERE borough IS NOT NULL AND trim(borough) = ''), "
        "count(*) FILTER (WHERE borough IS NOT NULL AND upper(trim(borough)) IN "
        "('UNKNOWN', 'UNK', 'N/A', 'NA', 'NONE', 'NULL', 'UNSPECIFIED')), "
        "count(*) FILTER (WHERE borough IS NOT NULL AND trim(borough) <> '' AND "
        "upper(trim(borough)) NOT IN ('BRONX', 'BROOKLYN', 'MANHATTAN', 'QUEENS', 'STATEN ISLAND', "
        "'UNKNOWN', 'UNK', 'N/A', 'NA', 'NONE', 'NULL', 'UNSPECIFIED')) "
        "FROM crashes WHERE crash_date BETWEEN ? AND ?", [START, END]
    ).fetchone()
    add("In-population borough NULL rows (shown as Unknown)", borough[0])
    add("In-population borough blank/whitespace rows (shown as Unknown)", borough[1])
    add("In-population borough recognized unknown-token rows (shown as Unknown)", borough[2])
    add("In-population borough values outside the five NYC boroughs and unknown tokens", borough[3])

    killed_missing = con.execute(
        "SELECT count(*) FILTER (WHERE number_of_persons_killed IS NULL) "
        "FROM crashes WHERE crash_date BETWEEN ? AND ?", [START, END]
    ).fetchone()[0]
    add("In-population number_of_persons_killed missing rows", killed_missing)

    with (OUT / "check_1.csv").open("w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["fact", "value"])
        writer.writeheader()
        writer.writerows(facts)
    con.close()


def run_final_analysis():
    plan = json.loads(PLAN_PATH.read_text())
    con = get_connection()
    create_view(con)
    values = con.execute(
        "WITH population AS ("
        " SELECT CASE WHEN borough IS NULL OR trim(borough) = '' OR "
        " upper(trim(borough)) IN ('UNKNOWN', 'UNK', 'N/A', 'NA', 'NONE', 'NULL', 'UNSPECIFIED') "
        " THEN 'Unknown' "
        " WHEN upper(trim(borough)) = 'BRONX' THEN 'Bronx' "
        " WHEN upper(trim(borough)) = 'BROOKLYN' THEN 'Brooklyn' "
        " WHEN upper(trim(borough)) = 'MANHATTAN' THEN 'Manhattan' "
        " WHEN upper(trim(borough)) = 'QUEENS' THEN 'Queens' "
        " WHEN upper(trim(borough)) = 'STATEN ISLAND' THEN 'Staten Island' "
        " ELSE 'Unknown' END AS borough_group, number_of_persons_killed "
        " FROM crashes WHERE crash_date BETWEEN ? AND ?"
        ") SELECT borough_group AS borough, count(*) AS crashes, "
        " count(*) FILTER (WHERE number_of_persons_killed > 0) AS crashes_with_killed_person, "
        " count(*) FILTER (WHERE number_of_persons_killed IS NULL) AS missing_killed_rows, "
        " 100.0 * count(*) FILTER (WHERE number_of_persons_killed > 0) / count(*) AS percent "
        " FROM population GROUP BY borough_group ORDER BY CASE borough_group "
        " WHEN 'Bronx' THEN 1 WHEN 'Brooklyn' THEN 2 WHEN 'Manhattan' THEN 3 "
        " WHEN 'Queens' THEN 4 WHEN 'Staten Island' THEN 5 ELSE 6 END",
        [START, END],
    ).df()
    values.to_csv(OUT / "values_1.csv", index=False, float_format="%.8f")

    fig, ax = plt.subplots(figsize=(9, 5.5))
    bars = ax.bar(values["borough"], values["percent"], color="#4472C4")
    ax.set_ylabel("Crashes involving at least one person killed (%)")
    ax.set_xlabel("Borough (missing/blank/unknown grouped as Unknown)")
    ax.set_title("Share of police-reported crashes involving at least one person killed\nNYC crashes, 2013–2025")
    ax.text(
        0.5, -0.22,
        "Denominator: all crash rows in each borough group. Missing killed counts remain in denominator and are not marked fatal.",
        transform=ax.transAxes, ha="center", va="top", fontsize=9,
    )
    ax.bar_label(bars, fmt="%.2f%%", padding=3)
    ax.set_ylim(0, max(values["percent"]) * 1.18)
    ax.grid(axis="y", alpha=0.25)
    fig.tight_layout()
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    con.close()


if __name__ == "__main__":
    run_check()
    print("Data check saved")
