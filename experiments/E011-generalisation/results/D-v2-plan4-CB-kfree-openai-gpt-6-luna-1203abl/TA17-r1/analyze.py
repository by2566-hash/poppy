from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
SOURCE = ROOT / "data" / "crashes.parquet"
YEARS = list(range(2013, 2026))
HOLIDAY_LABEL = "Year-end holiday dates"
OTHER_LABEL = "Other dates"
source_sql = str(SOURCE).replace("'", "''")
con = duckdb.connect()
con.execute(f"""
    CREATE VIEW crash_base AS
    SELECT crash_date, number_of_persons_injured, number_of_persons_killed
    FROM read_parquet('{source_sql}')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date <= DATE '2025-12-31'
""")


def holiday_flag(frame):
    return ((frame["date"].dt.month == 12) & (frame["date"].dt.day >= 24)) | (
        (frame["date"].dt.month == 1) & (frame["date"].dt.day == 1)
    )


def save_chart(option_id, data, title_metric, y_label, subtitle, file_metric):
    data.to_csv(OUT / f"values_{option_id}.csv", index=False)
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    styles = {
        HOLIDAY_LABEL: {"color": "#b03a2e", "marker": "o"},
        OTHER_LABEL: {"color": "#2874a6", "marker": "o"},
    }
    for label in (HOLIDAY_LABEL, OTHER_LABEL):
        series = data[data["period"] == label]
        style = styles[label]
        ax.plot(series["year"], series["metric_value"], linewidth=2, markersize=5,
                label=label, color=style["color"], marker=style["marker"])
    ax.set_title(f"{title_metric}\nNYC police-reported crashes, complete years 2013–2025", fontsize=14, pad=13)
    ax.text(0.5, 1.015, subtitle, transform=ax.transAxes, ha="center", va="bottom", fontsize=9, color="#444444")
    ax.set_xlabel("Calendar year")
    ax.set_ylabel(y_label)
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", color="#dddddd", linewidth=0.8)
    ax.legend(frameon=False, loc="best")
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


# Option 1: include every calendar date in the denominator, even when no crash
# row appears on a date. The calendar-day population is built explicitly.
daily = con.execute("""
    SELECT crash_date AS date, COUNT(*) AS crashes
    FROM crash_base
    GROUP BY crash_date
""").fetchdf()
daily["date"] = pd.to_datetime(daily["date"])
calendar = pd.DataFrame({"date": pd.date_range("2013-01-01", "2025-12-31", freq="D")})
calendar = calendar.merge(daily, on="date", how="left")
calendar["crashes"] = calendar["crashes"].fillna(0).astype("int64")
calendar["year"] = calendar["date"].dt.year
calendar["period"] = holiday_flag(calendar).map({True: HOLIDAY_LABEL, False: OTHER_LABEL})
counts = calendar.groupby(["year", "period"], as_index=False).agg(
    numerator=("crashes", "sum"), denominator=("date", "count")
)
counts["metric_value"] = counts["numerator"] / counts["denominator"]
counts["metric"] = "reported crashes per calendar day"
counts = counts[["year", "period", "metric", "numerator", "denominator", "metric_value"]]
save_chart(
    1, counts,
    "Reported motor-vehicle crashes per calendar day",
    "Reported crashes per calendar day",
    "Year-end holiday dates = Dec 24–31 and Jan 1; reported crash frequency is not exposure-adjusted risk.",
    "reported crashes per calendar day",
)

# One row per plotted year/period after excluding the 42 rows whose injury or
# death count is unknown. Casualty status is at least one person injured OR killed.
known = con.execute("""
    SELECT crash_date AS date,
           number_of_persons_injured AS injured,
           number_of_persons_killed AS killed
    FROM crash_base
    WHERE number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
""").fetchdf()
known["date"] = pd.to_datetime(known["date"])
known["year"] = known["date"].dt.year
known["period"] = holiday_flag(known).map({True: HOLIDAY_LABEL, False: OTHER_LABEL})
known["casualties"] = known["injured"] + known["killed"]

share = known.assign(casualty_crash=(known["casualties"] > 0).astype("int64")).groupby(
    ["year", "period"], as_index=False
).agg(numerator=("casualty_crash", "sum"), denominator=("date", "size"))
share["metric_value"] = share["numerator"] / share["denominator"]
share["metric"] = "share of crashes with at least one person injured or killed"
share = share[["year", "period", "metric", "numerator", "denominator", "metric_value"]]
save_chart(
    2, share,
    "Share of crashes with at least one person injured or killed",
    "Share of crashes",
    "Year-end holiday dates = Dec 24–31 and Jan 1; no trip/mileage exposure; excludes crashes with missing outcome counts.",
    "casualty-involving crash share",
)

mean_casualties = known.groupby(["year", "period"], as_index=False).agg(
    numerator=("casualties", "sum"), denominator=("date", "size")
)
mean_casualties["metric_value"] = mean_casualties["numerator"] / mean_casualties["denominator"]
mean_casualties["metric"] = "mean number of people injured or killed per crash"
mean_casualties = mean_casualties[["year", "period", "metric", "numerator", "denominator", "metric_value"]]
save_chart(
    3, mean_casualties,
    "Mean people injured or killed per reported crash",
    "People injured or killed per crash",
    "Year-end holiday dates = Dec 24–31 and Jan 1; no trip/mileage exposure; excludes crashes with missing outcome counts.",
    "mean casualties per crash",
)
