from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = (ROOT / "data" / "crashes.parquet").as_posix().replace("'", "''")

con = duckdb.connect()
con.execute(
    f"""
    CREATE VIEW crashes AS
    SELECT crash_date, number_of_persons_killed
    FROM read_parquet('{PARQUET}')
    """
)
data = con.execute(
    """
    SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
           number_of_persons_killed AS killed
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND EXTRACT(MONTH FROM crash_date) <= 6
    """
).fetchdf()

years = list(range(2013, 2026))
rows = []
for year in years:
    year_data = data[data["year"] == year]
    known = year_data[year_data["killed"].notna()]
    deaths = int(known["killed"].sum())
    eligible_crashes = int(len(known))
    fatal_crashes = int((known["killed"] > 0).sum())
    missing = int(year_data["killed"].isna().sum())
    rows.append(
        {
            "year": year,
            "people_killed": deaths,
            "eligible_crash_records": eligible_crashes,
            "fatal_crash_records": fatal_crashes,
            "missing_killed_records_excluded": missing,
            "zero_death_crash_records": int((known["killed"] == 0).sum()),
            "deaths_per_1000_crash_records": deaths / eligible_crashes * 1000,
        }
    )
values = pd.DataFrame(rows)


def save_chart(option, column, title, subtitle, y_label, color, integer=True):
    fig, ax = plt.subplots(figsize=(12, 6.6), layout="constrained")
    ax.bar(values["year"].astype(str), values[column], color=color, width=0.72)
    ax.set_title(title, loc="left", fontsize=17, fontweight="bold", pad=30)
    ax.text(
        0,
        1.025,
        subtitle,
        transform=ax.transAxes,
        ha="left",
        va="bottom",
        fontsize=10,
        color="#4B5563",
    )
    ax.set_ylabel(y_label, fontsize=11)
    ax.set_xlabel("Crash year", fontsize=11)
    ax.grid(axis="y", color="#D9DEE7", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#9CA3AF")
    ax.tick_params(axis="both", length=0, labelsize=10)
    ax.margins(x=0.025, y=0.16)
    for i, value in enumerate(values[column]):
        label = f"{int(value):,}" if integer else f"{value:.2f}"
        ax.annotate(
            label,
            (i, value),
            xytext=(0, 4),
            textcoords="offset points",
            ha="center",
            va="bottom",
            fontsize=8,
            color="#172033",
        )
    fig.savefig(OUT / f"option_{option}.png", dpi=180, facecolor="white")
    plt.close(fig)


values[["year", "people_killed", "eligible_crash_records", "missing_killed_records_excluded"]].to_csv(
    OUT / "values_1.csv", index=False
)
values[["year", "fatal_crash_records", "eligible_crash_records", "missing_killed_records_excluded", "zero_death_crash_records"]].to_csv(
    OUT / "values_2.csv", index=False
)
values[["year", "people_killed", "eligible_crash_records", "deaths_per_1000_crash_records", "missing_killed_records_excluded"]].to_csv(
    OUT / "values_3.csv", index=False, float_format="%.4f"
)

save_chart(
    1,
    "people_killed",
    "People killed in police-reported NYC crashes, January–June",
    "Complete first-half periods, 2013–2025; records with a missing killed count excluded.",
    "People recorded killed",
    "#C2413B",
)
save_chart(
    2,
    "fatal_crash_records",
    "Fatal police-reported crash records in NYC, January–June",
    "Fatal crash = at least one person recorded killed; complete first-half periods, 2013–2025; 21 missing-count records excluded.",
    "Crash records with ≥1 recorded death",
    "#315A8A",
)
save_chart(
    3,
    "deaths_per_1000_crash_records",
    "Recorded deaths per 1,000 police-reported NYC crashes, January–June",
    "Complete first-half periods, 2013–2025; excludes 21 records with missing death counts; not exposure-adjusted.",
    "People recorded killed per 1,000 crash records",
    "#287A68",
    integer=False,
)

print(values.to_string(index=False))
