import duckdb
import matplotlib.pyplot as plt
import pandas as pd

con = duckdb.connect()
vehicle_cols = [f"vehicle_type_code{i}" for i in range(1, 6)]
columns = ["crash_date", "number_of_persons_injured", "number_of_persons_killed", *vehicle_cols]
select = ", ".join(f'"{column}"' for column in columns)
df = con.execute(
    f"SELECT {select} FROM read_parquet('data/crashes.parquet') "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
).df()
df["year"] = pd.to_datetime(df["crash_date"]).dt.year
types = {
    column: df[column].astype("string").str.strip().str.upper()
    for column in vehicle_cols
}
taxi = pd.concat([types[c].eq("TAXI").fillna(False) for c in vehicle_cols], axis=1).any(axis=1)
car_codes = {
    "PASSENGER VEHICLE",
    "SEDAN",
    "STATION WAGON/SPORT UTILITY VEHICLE",
    "CONVERTIBLE",
}
passenger_car = pd.concat([types[c].isin(car_codes).fillna(False) for c in vehicle_cols], axis=1).any(axis=1)
groups = [("Taxi-involved", taxi), ("Passenger-car-type-involved", passenger_car)]
injuries = pd.to_numeric(df["number_of_persons_injured"], errors="coerce")
known = injuries.notna()
killed = pd.to_numeric(df["number_of_persons_killed"], errors="coerce")
killed_known = killed.notna()

rows_1 = []
rows_2 = []
rows_3 = []
for year in range(2013, 2026):
    for group_name, membership in groups:
        selected = (df["year"].eq(year) & membership & known)
        group_injuries = injuries.loc[selected]
        row_count = int(selected.sum())
        injured_crashes = int(group_injuries.gt(0).sum())
        injured_persons = int(group_injuries.sum())
        rows_1.append({
            "year": year,
            "group": group_name,
            "injury_crash_rows": injured_crashes,
            "eligible_crash_rows": row_count,
            "injury_crash_share_percent": 100 * injured_crashes / row_count if row_count else None,
        })
        rows_2.append({
            "year": year,
            "group": group_name,
            "reported_persons_injured": injured_persons,
            "eligible_crash_rows": row_count,
            "injured_persons_per_100_crash_rows": 100 * injured_persons / row_count if row_count else None,
        })
        fatal_selected = df["year"].eq(year) & membership & killed_known
        fatal_rows = int(fatal_selected.sum())
        fatal_crashes = int(killed.loc[fatal_selected].gt(0).sum())
        rows_3.append({
            "year": year,
            "group": group_name,
            "fatal_crash_rows": fatal_crashes,
            "eligible_crash_rows": fatal_rows,
            "fatal_crash_share_percent": 100 * fatal_crashes / fatal_rows if fatal_rows else None,
        })

values_1 = pd.DataFrame(rows_1)
values_2 = pd.DataFrame(rows_2)
values_3 = pd.DataFrame(rows_3)
values_1.to_csv("out/values_1.csv", index=False, float_format="%.6f")
values_2.to_csv("out/values_2.csv", index=False, float_format="%.6f")
values_3.to_csv("out/values_3.csv", index=False, float_format="%.6f")

colors = {"Taxi-involved": "#0072B2", "Passenger-car-type-involved": "#D55E00"}
labels = {"Taxi-involved": "Taxi-involved", "Passenger-car-type-involved": "Passenger-car-type-involved"}

fig, ax = plt.subplots(figsize=(10.5, 5.8), constrained_layout=True)
for group_name, subset in values_1.groupby("group", sort=False):
    ax.plot(subset["year"], subset["injury_crash_share_percent"], marker="o", linewidth=2,
            color=colors[group_name], label=labels[group_name])
ax.set_title("Injury-crash share among taxi- and passenger-car-type crash records, NYC (2013–2025)", pad=31)
ax.text(0.5, 1.015, "Crash records are not trips; the data lack trip exposure and verified private-ownership status.",
        transform=ax.transAxes, ha="center", va="bottom", fontsize=9)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash records with ≥1 person injured (%)")
ax.set_xticks(range(2013, 2026, 1))
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.legend(frameon=False)
fig.savefig("out/option_1.png", dpi=180)
plt.close(fig)

fig, ax = plt.subplots(figsize=(10.5, 5.8), constrained_layout=True)
for group_name, subset in values_2.groupby("group", sort=False):
    ax.plot(subset["year"], subset["injured_persons_per_100_crash_rows"], marker="o", linewidth=2,
            color=colors[group_name], label=labels[group_name])
ax.set_title("Reported injury burden per 100 taxi- and passenger-car-type crash records, NYC (2013–2025)", pad=31)
ax.text(0.5, 1.015, "Crash records are not trips; injuries are not attributed to a particular vehicle.",
        transform=ax.transAxes, ha="center", va="bottom", fontsize=9)
ax.set_xlabel("Crash year")
ax.set_ylabel("Reported persons injured per 100 crash records")
ax.set_xticks(range(2013, 2026, 1))
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.legend(frameon=False)
fig.savefig("out/option_2.png", dpi=180)
plt.close(fig)

fig, ax = plt.subplots(figsize=(10.5, 5.8), constrained_layout=True)
for group_name, subset in values_3.groupby("group", sort=False):
    ax.plot(subset["year"], subset["fatal_crash_share_percent"], marker="o", linewidth=2,
            color=colors[group_name], label=labels[group_name])
ax.set_title("Fatal-crash share among taxi- and passenger-car-type crash records, NYC (2013–2025)", pad=31)
ax.text(0.5, 1.015, "Crash records are not trips; the data lack trip exposure and verified private-ownership status.",
        transform=ax.transAxes, ha="center", va="bottom", fontsize=9)
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash records with ≥1 person killed (%)")
ax.set_xticks(range(2013, 2026, 1))
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
ax.legend(frameon=False)
fig.savefig("out/option_3.png", dpi=180)
plt.close(fig)
