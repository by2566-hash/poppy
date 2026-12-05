from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = Path(__file__).resolve().parent
PARQUET = ROOT / "data" / "crashes.parquet"
START_YEAR, END_YEAR = 2013, 2025
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]

con = duckdb.connect()
con.execute("SET threads=2")
con.execute(
    f"""CREATE VIEW crashes AS SELECT crash_date, number_of_persons_killed,
        {', '.join(TYPE_COLUMNS)} FROM read_parquet('{PARQUET.as_posix()}')"""
)
truck_condition = " OR ".join(
    f"lower(trim(coalesce(CAST({col} AS VARCHAR), ''))) LIKE '%truck%'"
    for col in TYPE_COLUMNS
)

option1 = con.execute(
    f"""SELECT year(crash_date) AS year, count(*) AS fatal_truck_code_crashes
        FROM crashes
        WHERE year(crash_date) BETWEEN {START_YEAR} AND {END_YEAR}
          AND number_of_persons_killed >= 1
          AND ({truck_condition})
        GROUP BY year ORDER BY year"""
).df()
year_frame = pd.DataFrame({"year": list(range(START_YEAR, END_YEAR + 1))})
option1 = year_frame.merge(option1, on="year", how="left")
option1["fatal_truck_code_crashes"] = option1["fatal_truck_code_crashes"].fillna(0).astype(int)
option1.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(10, 5.6))
ax.plot(option1["year"], option1["fatal_truck_code_crashes"], marker="o", linewidth=2, color="#2166ac")
ax.set_title(
    "Annual count of fatal crashes with a truck code\n"
    "NYC police-reported crash rows, complete years 2013–2025",
    loc="left",
    fontsize=14,
    weight="bold",
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash rows")
ax.set_xticks(option1["year"])
ax.tick_params(axis="x", labelrotation=45)
ax.grid(axis="y", alpha=0.25)
ax.spines[["top", "right"]].set_visible(False)
fig.text(
    0.01,
    0.01,
    "Fatal = number_of_persons_killed ≥ 1; truck code = any of five vehicle type fields contains 'truck'. "
    "Only positive code matches count; unknown/absent codes may hide truck involvement. 2012 and 2026 are partial and excluded.",
    fontsize=8.5,
    color="#444444",
)
fig.tight_layout(rect=[0, 0.07, 1, 1])
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

option2 = con.execute(
    f"""SELECT year(crash_date) AS year,
            count(*) AS fatal_crash_rows,
            count(*) FILTER (WHERE ({truck_condition})) AS truck_code_rows
        FROM crashes
        WHERE year(crash_date) BETWEEN {START_YEAR} AND {END_YEAR}
          AND number_of_persons_killed >= 1
        GROUP BY year ORDER BY year"""
).df()
option2 = year_frame.merge(option2, on="year", how="left").fillna(0)
option2["fatal_crash_rows"] = option2["fatal_crash_rows"].astype(int)
option2["truck_code_rows"] = option2["truck_code_rows"].astype(int)
option2["no_truck_code_rows"] = option2["fatal_crash_rows"] - option2["truck_code_rows"]
option2["truck_code_share_pct"] = option2["truck_code_rows"] / option2["fatal_crash_rows"] * 100
option2["no_truck_code_share_pct"] = option2["no_truck_code_rows"] / option2["fatal_crash_rows"] * 100
option2.to_csv(OUT / "values_2.csv", index=False, float_format="%.4f")

fig, ax = plt.subplots(figsize=(10, 5.6))
ax.bar(
    option2["year"],
    option2["truck_code_share_pct"],
    label="Truck code recorded",
    color="#2166ac",
)
ax.bar(
    option2["year"],
    option2["no_truck_code_share_pct"],
    bottom=option2["truck_code_share_pct"],
    label="No truck code recorded",
    color="#d9e7f2",
)
ax.set_title(
    "Share of fatal crash rows with a truck code\n"
    "NYC police-reported crashes with ≥1 person killed, complete years 2013–2025",
    loc="left",
    fontsize=14,
    weight="bold",
)
ax.set_xlabel("Crash year")
ax.set_ylabel("Share of fatal crash rows")
ax.set_ylim(0, 100)
ax.set_yticks(range(0, 101, 20), labels=[f"{v}%" for v in range(0, 101, 20)])
ax.set_xticks(option2["year"])
ax.tick_params(axis="x", labelrotation=45)
ax.legend(frameon=False, loc="upper left", ncol=2)
ax.spines[["top", "right"]].set_visible(False)
fig.text(
    0.01,
    0.01,
    "Each bar uses all fatal crash rows as denominator. 'No truck code recorded' includes unknown/absent codes and is not proof of no truck. "
    "Fatal = number_of_persons_killed ≥ 1; partial 2012 and 2026 excluded.",
    fontsize=8.5,
    color="#444444",
)
fig.tight_layout(rect=[0, 0.07, 1, 1])
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)
