import duckdb
import matplotlib.pyplot as plt
import pandas as pd


YEARS = list(range(2013, 2026))
vehicle_match = " OR ".join(
    f"contains(upper(coalesce(vehicle_type_code{i}, '')), 'TRUCK')"
    for i in range(1, 6)
)
con = duckdb.connect()
annual = con.execute(
    f"""SELECT year(crash_date)::INTEGER AS year,
              count(*) FILTER (WHERE ({vehicle_match})
                               AND number_of_persons_killed IS NOT NULL) AS truck_crashes_known_killed,
              count(*) FILTER (WHERE ({vehicle_match})
                               AND number_of_persons_killed > 0) AS fatal_truck_crashes,
              sum(number_of_persons_killed) FILTER (WHERE ({vehicle_match})
                               AND number_of_persons_killed IS NOT NULL) AS persons_killed
       FROM read_parquet('data/crashes.parquet')
       WHERE year(crash_date) BETWEEN 2013 AND 2025
       GROUP BY year ORDER BY year"""
).fetchdf()
annual = annual.set_index("year").reindex(YEARS).fillna(0).reset_index()
annual["year"] = annual["year"].astype(int)
annual["truck_crashes_known_killed"] = annual["truck_crashes_known_killed"].astype(int)
annual["fatal_truck_crashes"] = annual["fatal_truck_crashes"].astype(int)
annual["persons_killed"] = annual["persons_killed"].astype(int)
annual["fatal_crash_share"] = annual["fatal_truck_crashes"] / annual["truck_crashes_known_killed"]

out1 = annual[["year", "fatal_truck_crashes"]]
out1.to_csv("out/values_1.csv", index=False)
out2 = annual[["year", "fatal_truck_crashes", "truck_crashes_known_killed", "fatal_crash_share"]]
out2.to_csv("out/values_2.csv", index=False)
out3 = annual[["year", "persons_killed", "truck_crashes_known_killed"]]
out3.to_csv("out/values_3.csv", index=False)

plt.style.use("seaborn-v0_8-whitegrid")

def setup(title, limitation):
    fig, ax = plt.subplots(figsize=(10, 5.8))
    fig.suptitle(title, fontsize=14, fontweight="bold", y=0.98)
    ax.set_title(limitation, fontsize=9, color="#555555", pad=12)
    ax.set_xlabel("Crash year")
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.spines[["top", "right"]].set_visible(False)
    return fig, ax


fig, ax = setup(
    "Annual fatal truck-coded crash count in NYC police-reported crashes",
    "TRUCK substring includes pickups and fire/tow trucks; vehicle labels change across years.",
)
ax.plot(annual["year"], annual["fatal_truck_crashes"], marker="o", color="#a33b20", linewidth=2)
ax.set_ylabel("Crashes with ≥1 person killed")
ax.set_ylim(bottom=0)
fig.tight_layout(rect=(0, 0, 1, 0.92))
fig.savefig("out/option_1.png", dpi=170)
plt.close(fig)

fig, ax = setup(
    "Fatal-crash share among truck-coded NYC crashes",
    "Denominator is truck-coded crashes with known deaths; classification changes may affect both counts.",
)
ax.plot(annual["year"], annual["fatal_crash_share"] * 100, marker="o", color="#315f91", linewidth=2)
ax.set_ylabel("Truck-coded crashes with ≥1 death (%)")
ax.set_ylim(bottom=0)
fig.tight_layout(rect=(0, 0, 1, 0.92))
fig.savefig("out/option_2.png", dpi=170)
plt.close(fig)

fig, ax = setup(
    "Annual persons killed in NYC crashes involving a truck-coded vehicle",
    "Deaths are counted for all people in qualifying crashes; truck involvement does not establish cause.",
)
ax.plot(annual["year"], annual["persons_killed"], marker="o", color="#557d32", linewidth=2)
ax.set_ylabel("Persons killed")
ax.set_ylim(bottom=0)
fig.tight_layout(rect=(0, 0, 1, 0.92))
fig.savefig("out/option_3.png", dpi=170)
plt.close(fig)

print(annual.to_string(index=False))
