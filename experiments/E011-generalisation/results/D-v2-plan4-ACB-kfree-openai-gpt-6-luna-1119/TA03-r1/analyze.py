import duckdb
import matplotlib.pyplot as plt
import pandas as pd

DATA = "data/crashes.parquet"
FACTORS = ", ".join(f"contributing_factor_vehicle_{i}" for i in range(1, 6))
is_unsafe_speed = " OR ".join(
    f"{column} = 'Unsafe Speed'" for column in FACTORS.split(", ")
)

con = duckdb.connect()
query = f"""
    SELECT YEAR(crash_date) AS year,
           COUNT(*) FILTER (WHERE {is_unsafe_speed}) AS unsafe_speed_crashes,
           COUNT(*) AS all_crashes
    FROM read_parquet('{DATA}')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY YEAR(crash_date)
    ORDER BY year
"""
values = con.execute(query).df()
values["unsafe_speed_share"] = values["unsafe_speed_crashes"] / values["all_crashes"]
con.close()

values[["year", "unsafe_speed_crashes"]].to_csv("out/values_1.csv", index=False)
values[["year", "unsafe_speed_crashes", "all_crashes", "unsafe_speed_share"]].to_csv(
    "out/values_2.csv", index=False
)

plt.rcParams.update({"font.size": 10, "axes.titlesize": 15, "axes.labelsize": 11})

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(values["year"], values["unsafe_speed_crashes"], marker="o", linewidth=2.5, color="#ad3b32")
ax.set_title("Crashes citing ‘Unsafe Speed’ each year\nNYC police-reported crashes, full years 2013–2025", loc="left", weight="bold")
ax.set_xlabel("Calendar year")
ax.set_ylabel("Crash rows citing Unsafe Speed")
ax.set_xticks(values["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#dddddd", linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.12, 0.015, "Limitation: contributing-factor coding is incomplete; this counts explicit report codes, not all speeding.", color="#555555", fontsize=9)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig("out/option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(values["year"], values["unsafe_speed_share"] * 100, marker="o", linewidth=2.5, color="#236b83")
ax.set_title("Share of crash rows citing ‘Unsafe Speed’\nNYC police-reported crashes, full years 2013–2025", loc="left", weight="bold")
ax.set_xlabel("Calendar year")
ax.set_ylabel("Crash rows citing Unsafe Speed (%)")
ax.set_xticks(values["year"])
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#dddddd", linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)
fig.text(0.12, 0.015, "Denominator: all crash rows, including unavailable factor codes. Limitation: report coding, not speeding exposure.", color="#555555", fontsize=9)
fig.tight_layout(rect=(0, 0.05, 1, 1))
fig.savefig("out/option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
