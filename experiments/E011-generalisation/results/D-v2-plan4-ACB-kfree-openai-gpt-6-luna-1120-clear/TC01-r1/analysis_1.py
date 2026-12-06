import duckdb
import matplotlib.pyplot as plt
import pandas as pd

con = duckdb.connect()
values = con.execute(
    "SELECT month(crash_date) AS month_number, strftime(crash_date, '%B') AS month, "
    "COUNT(*) AS crash_records "
    "FROM read_parquet('data/crashes.parquet') "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' "
    "GROUP BY month_number, month ORDER BY month_number"
).df()
values.to_csv("out/values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(11, 6.5))
ax.bar(values["month"], values["crash_records"], color="#3979a8", width=0.72)
ax.set_title(
    "Crash records by calendar month\n"
    "NYC police-reported crashes dated 2013–2025 (all 13 years pooled)",
    fontsize=15,
    pad=20,
)
ax.set_ylabel("Number of crash records")
ax.set_xlabel("Calendar month")
ax.tick_params(axis="x", rotation=35)
ax.grid(axis="y", alpha=0.25)
ax.set_axisbelow(True)
fig.text(
    0.5,
    0.015,
    "Limitation: raw record counts do not adjust for traffic exposure or year-to-year changes in record volume.",
    ha="center",
    fontsize=9,
)
fig.tight_layout(rect=(0, 0.045, 1, 1))
fig.savefig("out/option_1.png", dpi=180, bbox_inches="tight")
