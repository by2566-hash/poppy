import calendar
from pathlib import Path

import duckdb
import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import pandas as pd


OUT = Path("out")
con = duckdb.connect()
monthly = con.execute(
    """SELECT date_trunc('month', crash_date)::DATE AS month,
              count(*)::BIGINT AS crash_rows
       FROM read_parquet('./data/crashes.parquet')
       WHERE crash_date >= DATE '2024-01-01'
         AND crash_date < DATE '2026-01-01'
         AND upper(trim(borough)) = 'MANHATTAN'
       GROUP BY 1
       ORDER BY 1"""
).df()
con.close()

all_months = pd.DataFrame({"month": pd.date_range("2024-01-01", "2025-12-01", freq="MS")})
monthly["month"] = pd.to_datetime(monthly["month"])
values = all_months.merge(monthly, on="month", how="left").fillna({"crash_rows": 0})
values["crash_rows"] = values["crash_rows"].astype("int64")
values["calendar_days"] = values["month"].map(lambda d: calendar.monthrange(d.year, d.month)[1])
values["crashes_per_calendar_day"] = values["crash_rows"] / values["calendar_days"]

for plan_id, metric_column, metric_name, ylabel, filename in (
    (1, "crash_rows", "Police-reported crash rows per calendar month", "Crash rows", "option_1.png"),
    (2, "crashes_per_calendar_day", "Police-reported crash rows per calendar day", "Crash rows per calendar day", "option_2.png"),
):
    export_columns = ["month", "crash_rows", "calendar_days"]
    if metric_column != "crash_rows":
        export_columns.append(metric_column)
    export = values[export_columns].copy()
    export.to_csv(OUT / f"values_{plan_id}.csv", index=False, float_format="%.6f")

    fig, ax = plt.subplots(figsize=(12, 5.8))
    ax.plot(values["month"], values[metric_column], marker="o", linewidth=1.8, markersize=4, color="#315a8a")
    ax.axvline(pd.Timestamp("2025-01-01"), color="#bd4b3a", linestyle="--", linewidth=1.4, label="Pricing began (Jan 2025)")
    ax.set_title(f"{metric_name}\nManhattan-borough crash records, 2024–2025", fontsize=13, loc="left", pad=12)
    ax.set_xlabel("Month")
    ax.set_ylabel(ylabel)
    ax.xaxis.set_major_locator(mdates.MonthLocator(interval=2))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%b %Y"))
    ax.grid(axis="y", alpha=0.25)
    ax.legend(loc="upper left", frameon=False)
    fig.autofmt_xdate(rotation=35, ha="right")
    fig.text(
        0.01,
        0.01,
        "Limitation: Manhattan borough is only a proxy for the toll zone; no vehicle-exposure denominator is available. Missing/unknown borough excluded.",
        fontsize=8.5,
    )
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / filename, dpi=180, bbox_inches="tight")
    plt.close(fig)
