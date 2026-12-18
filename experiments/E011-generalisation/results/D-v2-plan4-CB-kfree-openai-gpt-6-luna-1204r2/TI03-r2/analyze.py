import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA_PATH = "data/crashes.parquet"
YEARS = list(range(2013, 2026))

con = duckdb.connect()
annual = con.execute(
    """
    SELECT
        year(crash_date) AS year,
        count(*) AS crash_rows,
        count(number_of_persons_injured) AS injury_rows_included,
        sum(number_of_persons_injured) AS recorded_persons_injured
    FROM read_parquet(?)
    WHERE crash_date >= ? AND crash_date < ?
    GROUP BY year
    ORDER BY year
    """,
    [DATA_PATH, "2013-01-01", "2026-01-01"],
).df()

annual["year"] = annual["year"].astype(int)
annual = pd.DataFrame({"year": YEARS}).merge(annual, on="year", how="left")
annual[["crash_rows", "injury_rows_included", "recorded_persons_injured"]] = (
    annual[["crash_rows", "injury_rows_included", "recorded_persons_injured"]]
    .fillna(0)
    .astype("int64")
)

option_1 = annual[["year", "crash_rows"]].rename(
    columns={"crash_rows": "reported_crashes"}
)
option_1.to_csv("out/values_1.csv", index=False)

option_2 = annual[["year", "recorded_persons_injured", "crash_rows", "injury_rows_included"]]
option_2.to_csv("out/values_2.csv", index=False)

plt.rcParams.update({"font.size": 10, "axes.titlesize": 14, "axes.labelsize": 11})

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(option_1["year"], option_1["reported_crashes"], marker="o", linewidth=2.4, color="#245c8a")
ax.set_title("Police-reported crashes per year in NYC, 2013–2025", loc="left", pad=18)
ax.text(
    0,
    1.015,
    "All crash rows dated in each calendar year; counts do not measure crash risk. Rain and traffic exposure are unavailable.",
    transform=ax.transAxes,
    fontsize=9,
    color="#4d4d4d",
    va="bottom",
)
ax.set_xlabel("Calendar year")
ax.set_ylabel("Reported crash rows")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(rect=(0, 0, 1, 0.94))
fig.savefig("out/option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(
    option_2["year"],
    option_2["recorded_persons_injured"],
    marker="o",
    linewidth=2.4,
    color="#a64b35",
)
ax.set_title("Recorded persons injured in NYC crashes per year, 2013–2025", loc="left", pad=18)
ax.text(
    0,
    1.015,
    "Sum of recorded values; 18 missing injury counts excluded. Rain and traffic exposure are unavailable.",
    transform=ax.transAxes,
    fontsize=9,
    color="#4d4d4d",
    va="bottom",
)
ax.set_xlabel("Calendar year")
ax.set_ylabel("Recorded persons injured (sum)")
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(rect=(0, 0, 1, 0.94))
fig.savefig("out/option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print("saved annual rows:", len(annual))
print("option 1 endpoints:", option_1.iloc[[0, -1]].to_dict(orient="records"))
print("option 2 endpoints:", option_2.iloc[[0, -1]].to_dict(orient="records"))
