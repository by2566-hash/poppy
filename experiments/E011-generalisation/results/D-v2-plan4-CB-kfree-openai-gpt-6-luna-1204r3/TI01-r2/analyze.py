from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


OUT = Path("out")
con = duckdb.connect()
con.execute(
    "CREATE VIEW crashes AS SELECT * FROM read_parquet('data/crashes.parquet')"
)
slots = [f"vehicle_type_code{i}" for i in range(1, 6)]
car_codes = [
    "PASSENGER VEHICLE",
    "SEDAN",
    "2 DR SEDAN",
    "4 DR SEDAN",
    "CONVERTIBLE",
    "SPORT UTILITY / STATION WAGON",
    "STATION WAGON/SPORT UTILITY VEHICLE",
]
car_literals = ", ".join("'" + value + "'" for value in car_codes)
groups = {
    "Taxi-code involvement": " OR ".join(
        f"upper(trim(coalesce({column}, ''))) = 'TAXI'" for column in slots
    ),
    "Passenger-car body-type proxy": " OR ".join(
        f"upper(trim(coalesce({column}, ''))) IN ({car_literals})"
        for column in slots
    ),
}
frames = []
for group_name, expression in groups.items():
    result = con.execute(
        "SELECT year(crash_date) AS year, count(*) AS crash_rows, "
        "sum(CASE WHEN number_of_persons_injured > 0 "
        "OR number_of_persons_killed > 0 THEN 1 ELSE 0 END) AS injury_or_fatal_crashes, "
        "sum(number_of_persons_injured) AS persons_injured, "
        "sum(number_of_persons_killed) AS persons_killed "
        f"FROM crashes WHERE crash_date >= DATE '2013-01-01' "
        f"AND crash_date < DATE '2026-01-01' AND ({expression}) "
        "AND number_of_persons_injured IS NOT NULL "
        "AND number_of_persons_killed IS NOT NULL "
        "GROUP BY 1 ORDER BY 1"
    ).df()
    result["vehicle_group"] = group_name
    frames.append(result)

data = pd.concat(frames, ignore_index=True)
for column in ("crash_rows", "injury_or_fatal_crashes", "persons_injured", "persons_killed"):
    data[column] = data[column].astype("int64")
data["injury_or_fatal_share_pct"] = (
    100 * data["injury_or_fatal_crashes"] / data["crash_rows"]
)
data["casualties_sum"] = data["persons_injured"] + data["persons_killed"]
data["casualties_per_crash"] = data["casualties_sum"] / data["crash_rows"]

values_1 = data[
    ["year", "vehicle_group", "crash_rows", "injury_or_fatal_crashes", "injury_or_fatal_share_pct"]
].copy()
values_1.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")

values_2 = data[
    [
        "year",
        "vehicle_group",
        "crash_rows",
        "persons_injured",
        "persons_killed",
        "casualties_sum",
        "casualties_per_crash",
    ]
].copy()
values_2.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

colors = {
    "Taxi-code involvement": "#0072B2",
    "Passenger-car body-type proxy": "#D55E00",
}
limitation = (
    "Crash involvement is not trip exposure; car codes proxy body type, groups can overlap, "
    "and outcomes are crash-wide."
)

fig, ax = plt.subplots(figsize=(11, 6.2))
for group_name in groups:
    subset = values_1[values_1["vehicle_group"] == group_name]
    ax.plot(
        subset["year"],
        subset["injury_or_fatal_share_pct"],
        marker="o",
        linewidth=2.1,
        label=group_name,
        color=colors[group_name],
    )
fig.suptitle(
    "Annual share of crashes with reported injury or death\n"
    "NYC police-reported crashes involving taxi or passenger-car codes, 2013–2025",
    x=0.08,
    y=0.97,
    ha="left",
    fontsize=14,
    weight="bold",
)
fig.text(0.08, 0.87, limitation, fontsize=9, color="#444444", va="bottom")
ax.set_xlabel("Crash year")
ax.set_ylabel("Crashes with ≥1 reported injury or death (%)")
ax.set_xticks(range(2013, 2026))
ax.grid(axis="y", alpha=0.25)
ax.legend(frameon=False)
fig.tight_layout(rect=(0, 0, 1, 0.82))
fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(11, 6.2))
for group_name in groups:
    subset = values_2[values_2["vehicle_group"] == group_name]
    ax.plot(
        subset["year"],
        subset["casualties_per_crash"],
        marker="o",
        linewidth=2.1,
        label=group_name,
        color=colors[group_name],
    )
fig.suptitle(
    "Annual reported injured plus killed persons per crash\n"
    "NYC police-reported crashes involving taxi or passenger-car codes, 2013–2025",
    x=0.08,
    y=0.97,
    ha="left",
    fontsize=14,
    weight="bold",
)
fig.text(0.08, 0.87, limitation, fontsize=9, color="#444444", va="bottom")
ax.set_xlabel("Crash year")
ax.set_ylabel("Reported persons injured + killed per crash")
ax.set_xticks(range(2013, 2026))
ax.grid(axis="y", alpha=0.25)
ax.legend(frameon=False)
fig.tight_layout(rect=(0, 0, 1, 0.82))
fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(f"Wrote values for {len(data)} group-year observations and two charts.")
