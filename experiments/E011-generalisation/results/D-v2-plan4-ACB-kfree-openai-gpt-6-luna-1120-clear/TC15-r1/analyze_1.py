from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import StrMethodFormatter


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
target_checks = " OR ".join(
    f"lower(regexp_replace(cast({column} AS VARCHAR), '^[[:space:]]+|[[:space:]]+$', '', 'g')) = 'alcohol involvement'"
    for column in FACTORS
)

con = duckdb.connect()
query = f"""
    WITH annual AS (
        SELECT year(crash_date) AS year,
               count(*) FILTER (WHERE {target_checks}) AS crashes
        FROM read_parquet('{(ROOT / 'data' / 'crashes.parquet').as_posix()}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        GROUP BY year
    ), years AS (
        SELECT range AS year FROM range(2013, 2026)
    )
    SELECT years.year, coalesce(annual.crashes, 0)::BIGINT AS crashes
    FROM years LEFT JOIN annual USING (year)
    ORDER BY years.year
"""
values = con.execute(query).df()
values.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(11, 6.2), constrained_layout=True)
bars = ax.bar(values["year"].astype(str), values["crashes"], color="#3b78a5", width=0.72)
ax.set_title(
    "Number of NYC Police-Reported Crashes Listing Alcohol Involvement\n2013–2025",
    fontsize=14,
    loc="left",
    pad=20,
)
fig.text(
    0.12,
    0.917,
    "Any of five contributing-factor fields, trimmed and case-insensitive; each crash counted once.\n"
    "Recorded labels only; missing/Unspecified fields are not matches.",
    ha="left",
    va="top",
    fontsize=9,
    color="#444444",
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Number of crashes")
ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
ax.grid(axis="y", color="#d9dfe5", linewidth=0.8)
ax.set_axisbelow(True)
ax.spines[["top", "right"]].set_visible(False)
ax.bar_label(bars, labels=[f"{n:,}" for n in values["crashes"]], padding=3, fontsize=8)
ax.margins(y=0.14)
fig.savefig(OUT / "option_1.png", dpi=180, facecolor="white")
plt.close(fig)

print(values.to_string(index=False))
