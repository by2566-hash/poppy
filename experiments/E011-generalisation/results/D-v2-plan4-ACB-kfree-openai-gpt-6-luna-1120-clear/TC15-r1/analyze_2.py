from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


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
               count(*) AS total_crashes,
               count(*) FILTER (WHERE {target_checks}) AS alcohol_label_crashes
        FROM read_parquet('{(ROOT / 'data' / 'crashes.parquet').as_posix()}')
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        GROUP BY year
    ), years AS (
        SELECT range AS year FROM range(2013, 2026)
    )
    SELECT years.year,
           coalesce(annual.alcohol_label_crashes, 0)::BIGINT AS alcohol_label_crashes,
           coalesce(annual.total_crashes, 0)::BIGINT AS total_crashes,
           CASE WHEN coalesce(annual.total_crashes, 0) = 0 THEN 0.0
                ELSE 100.0 * annual.alcohol_label_crashes / annual.total_crashes
           END AS share_percent
    FROM years LEFT JOIN annual USING (year)
    ORDER BY years.year
"""
values = con.execute(query).df()
values.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

fig, ax = plt.subplots(figsize=(11, 6.2), constrained_layout=True)
ax.plot(
    values["year"],
    values["share_percent"],
    color="#ad5a38",
    marker="o",
    linewidth=2.5,
    markersize=6,
)
ax.set_title(
    "Share of NYC Police-Reported Crashes Listing Alcohol Involvement\n"
    "Among all reported crashes, 2013–2025",
    fontsize=14,
    loc="left",
    pad=20,
)
fig.text(
    0.12,
    0.917,
    "Any of five contributing-factor fields, trimmed and case-insensitive; each crash counted once.\n"
    "This is a share, not the absolute number; missing/Unspecified fields are not matches.",
    ha="left",
    va="top",
    fontsize=9,
    color="#444444",
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Qualifying crashes as a share of all crashes (%)")
ax.set_xticks(values["year"])
ax.set_xticklabels(values["year"].astype(str))
ax.set_ylim(bottom=0)
ax.grid(axis="y", color="#d9dfe5", linewidth=0.8)
ax.set_axisbelow(True)
ax.spines[["top", "right"]].set_visible(False)
for year, share in zip(values["year"], values["share_percent"]):
    ax.annotate(f"{share:.2f}%", (year, share), xytext=(0, 8), textcoords="offset points", ha="center", fontsize=8)
ax.margins(x=0.04, y=0.15)
fig.savefig(OUT / "option_2.png", dpi=180, facecolor="white")
plt.close(fig)

print(values.to_string(index=False, formatters={"share_percent": lambda x: f"{x:.6f}"}))
