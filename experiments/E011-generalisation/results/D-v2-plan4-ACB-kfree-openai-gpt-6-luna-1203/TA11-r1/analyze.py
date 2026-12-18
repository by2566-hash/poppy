from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
YEARS = (2013, 2025)
UNKNOWN_GROUP = "Unknown borough"

con = duckdb.connect()
source = "read_parquet(?)"
borough_expr = """CASE
    WHEN borough IS NULL OR trim(borough) = '' THEN 'Unknown borough'
    WHEN upper(trim(borough)) = 'BRONX' THEN 'Bronx'
    WHEN upper(trim(borough)) = 'BROOKLYN' THEN 'Brooklyn'
    WHEN upper(trim(borough)) = 'MANHATTAN' THEN 'Manhattan'
    WHEN upper(trim(borough)) = 'QUEENS' THEN 'Queens'
    WHEN upper(trim(borough)) = 'STATEN ISLAND' THEN 'Staten Island'
    ELSE trim(borough)
END"""
palette = {
    "Bronx": "#d95f02",
    "Brooklyn": "#1b9e77",
    "Manhattan": "#7570b3",
    "Queens": "#e6ab02",
    "Staten Island": "#1f78b4",
    UNKNOWN_GROUP: "#777777",
}


def get_frame(sql):
    return con.execute(sql, [str(PARQUET)]).fetchdf()


def save_chart(frame, option_id, title, subtitle, y_label, value_column):
    fig, ax = plt.subplots(figsize=(12, 6.5))
    for borough in ["Bronx", "Brooklyn", "Manhattan", "Queens", "Staten Island", UNKNOWN_GROUP]:
        subset = frame[frame.borough == borough]
        if subset.empty:
            continue
        ax.plot(
            subset.year,
            subset[value_column],
            marker="o",
            markersize=3.5,
            linewidth=1.8,
            label=borough,
            color=palette[borough],
        )
    ax.set_title(title, loc="left", fontsize=15, weight="bold", pad=34)
    fig.text(0.125, 0.905, subtitle, ha="left", va="top", fontsize=9, color="#444444")
    ax.set_xlabel("Calendar year")
    ax.set_ylabel(y_label)
    ax.set_xticks(list(range(YEARS[0], YEARS[1] + 1, 2)))
    ax.grid(axis="y", alpha=0.25)
    ax.legend(title="Borough", ncol=3, frameon=False, loc="upper right")
    fig.tight_layout(rect=(0, 0, 1, 0.88))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


# Option 1: raw crash-row count, no outcome filters.
sql1 = f"""SELECT year(crash_date) AS year, {borough_expr} AS borough,
                   count(*)::BIGINT AS crash_rows
            FROM {source}
            WHERE year(crash_date) BETWEEN {YEARS[0]} AND {YEARS[1]}
            GROUP BY year, borough ORDER BY year, borough"""
v1 = get_frame(sql1)
v1.to_csv(OUT / "values_1.csv", index=False)
save_chart(
    v1,
    1,
    "Police-reported crash records by borough and year",
    "Population: all crash rows in complete years 2013–2025; NULL borough shown as Unknown. Counts are not exposure-adjusted safety rates.",
    "Crash rows",
    "crash_rows",
)

# Option 2: crash rows with any reported injury or death per 100 eligible rows.
sql2 = f"""SELECT year(crash_date) AS year, {borough_expr} AS borough,
                   count(*) FILTER (
                       WHERE number_of_persons_injured > 0 OR number_of_persons_killed > 0
                   )::BIGINT AS injury_or_death_crash_rows,
                   count(*)::BIGINT AS eligible_crash_rows,
                   100.0 * count(*) FILTER (
                       WHERE number_of_persons_injured > 0 OR number_of_persons_killed > 0
                   ) / count(*) AS crashes_with_injury_or_death_per_100
            FROM {source}
            WHERE year(crash_date) BETWEEN {YEARS[0]} AND {YEARS[1]}
              AND number_of_persons_injured IS NOT NULL
              AND number_of_persons_killed IS NOT NULL
              AND number_of_persons_injured >= 0
              AND number_of_persons_killed >= 0
            GROUP BY year, borough ORDER BY year, borough"""
v2 = get_frame(sql2)
v2.to_csv(OUT / "values_2.csv", index=False)
save_chart(
    v2,
    2,
    "Crashes involving injury or death per 100 eligible crash records",
    "Population: complete years 2013–2025; both person-outcome fields observed; NULL borough shown as Unknown. Not exposure-adjusted safety.",
    "Crash records with injury or death per 100 eligible records",
    "crashes_with_injury_or_death_per_100",
)

# Option 3: crash rows with at least one reported death per 100 eligible rows.
sql3 = f"""SELECT year(crash_date) AS year, {borough_expr} AS borough,
                   count(*) FILTER (WHERE number_of_persons_killed > 0)::BIGINT
                       AS fatal_crash_rows,
                   count(*)::BIGINT AS eligible_crash_rows,
                   100.0 * count(*) FILTER (WHERE number_of_persons_killed > 0)
                       / count(*) AS fatal_crashes_per_100
            FROM {source}
            WHERE year(crash_date) BETWEEN {YEARS[0]} AND {YEARS[1]}
              AND number_of_persons_killed IS NOT NULL
              AND number_of_persons_killed >= 0
            GROUP BY year, borough ORDER BY year, borough"""
v3 = get_frame(sql3)
v3.to_csv(OUT / "values_3.csv", index=False)
save_chart(
    v3,
    3,
    "Crashes involving a death per 100 eligible crash records",
    "Population: complete years 2013–2025; fatality-count field observed; NULL borough shown as Unknown. Not exposure-adjusted safety.",
    "Fatal crash records per 100 eligible records",
    "fatal_crashes_per_100",
)

for option_id, frame, metric_col in [
    (1, v1, "crash_rows"),
    (2, v2, "crashes_with_injury_or_death_per_100"),
    (3, v3, "fatal_crashes_per_100"),
]:
    latest = frame[(frame.year == YEARS[1]) & (frame.borough != UNKNOWN_GROUP)]
    low = latest.loc[latest[metric_col].idxmin()]
    si = latest[latest.borough == "Staten Island"].iloc[0]
    print(
        f"option {option_id}: latest year {YEARS[1]}, Staten Island={si[metric_col]:.4f}; "
        f"lowest named borough={low.borough} ({low[metric_col]:.4f})"
    )
