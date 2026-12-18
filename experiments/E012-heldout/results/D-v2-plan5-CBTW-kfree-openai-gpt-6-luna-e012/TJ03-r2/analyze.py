import duckdb
import matplotlib.pyplot as plt
import pandas as pd


con = duckdb.connect()
annual = con.execute("""
    SELECT year(crash_date)::INTEGER AS year,
           count(*)::BIGINT AS crash_rows,
           count(*) FILTER (WHERE number_of_persons_killed IS NULL)::BIGINT AS missing_killed_rows,
           sum(number_of_persons_killed)::BIGINT AS recorded_persons_killed
    FROM 'data/crashes.parquet'
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY year ORDER BY year
""").df()
annual["persons_killed_per_1000_crash_rows"] = (
    annual["recorded_persons_killed"] / annual["crash_rows"] * 1000
)

# Framing 1: annual count of recorded persons killed.
values1 = annual[["year", "crash_rows", "missing_killed_rows", "recorded_persons_killed"]].copy()
values1.to_csv("out/values_1.csv", index=False)
fig, ax = plt.subplots(figsize=(11, 6))
ax.bar(values1["year"], values1["recorded_persons_killed"], color="#b23a48", width=0.72)
ax.set_title("Recorded persons killed in NYC police-reported motor vehicle crashes\n2013–2025, all crash rows with a valid crash date")
ax.set_xlabel("Calendar year of crash")
ax.set_ylabel("Recorded persons killed (annual total)")
ax.set_xticks(values1["year"])
ax.grid(axis="y", alpha=0.25)
fig.text(0.5, 0.015, "NYC-only; 36 crash rows have unknown persons-killed values (not imputed). All years have full calendar-date coverage.", ha="center", fontsize=9)
fig.tight_layout(rect=(0, 0.055, 1, 1))
fig.savefig("out/option_1.png", dpi=180)
plt.close(fig)

# Framing 2: recorded deaths per 1,000 crash rows in the same year.
values2 = annual[["year", "crash_rows", "missing_killed_rows", "recorded_persons_killed", "persons_killed_per_1000_crash_rows"]].copy()
values2.to_csv("out/values_2.csv", index=False, float_format="%.6f")
fig, ax = plt.subplots(figsize=(11, 6))
ax.plot(values2["year"], values2["persons_killed_per_1000_crash_rows"], marker="o", linewidth=2.3, color="#2b6f8a")
ax.set_title("Recorded persons killed per 1,000 NYC police-reported crash rows\n2013–2025, all crash rows with a valid crash date")
ax.set_xlabel("Calendar year of crash")
ax.set_ylabel("Recorded persons killed per 1,000 crash rows")
ax.set_xticks(values2["year"])
ax.grid(alpha=0.25)
fig.text(0.5, 0.015, "NYC-only; 36 unknown death counts remain in the crash-row denominator and are not imputed. Annual crash-row volumes vary.", ha="center", fontsize=9)
fig.tight_layout(rect=(0, 0.055, 1, 1))
fig.savefig("out/option_2.png", dpi=180)
plt.close(fig)
