from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


OUT = Path("out")
YEARS = range(2013, 2026)
CODES = [f"vehicle_type_code{i}" for i in range(1, 6)]
quoted_codes = ", ".join(f'"{name}"' for name in CODES)
data = duckdb.connect().execute(
    "SELECT crash_date, number_of_persons_killed, "
    f"{quoted_codes} FROM read_parquet('data/crashes.parquet') "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
).fetchdf()
data["year"] = pd.to_datetime(data["crash_date"]).dt.year
data["killed"] = pd.to_numeric(data["number_of_persons_killed"], errors="coerce")
data = data[data["year"].between(2013, 2025) & data["killed"].ge(1)].copy()


def normalized(series):
    return series.astype("string").str.strip().str.upper()


def is_unknown(series):
    value = normalized(series)
    return (
        value.isna()
        | value.eq("")
        | value.str.startswith("UNK", na=False)
        | value.isin(["UNSPECIFIED", "NOT KNOWN", "NOT STATED", "N/A", "NA"])
    )


truck_by_code = pd.concat(
    [normalized(data[name]).str.contains("TRUCK", regex=False, na=False) for name in CODES],
    axis=1,
)
data["truck_listed"] = truck_by_code.any(axis=1)
classifiable_by_code = pd.concat([~is_unknown(data[name]) for name in CODES], axis=1)
data["classifiable"] = classifiable_by_code.any(axis=1)

annual = pd.DataFrame({"year": list(YEARS)})
count_rows = []
share_rows = []
for year in YEARS:
    group = data[data["year"] == year]
    truck_count = int(group["truck_listed"].sum())
    count_rows.append({"year": year, "truck_listed_fatal_crash_rows": truck_count})

    classifiable = group[group["classifiable"]]
    numerator = int(classifiable["truck_listed"].sum())
    denominator = len(classifiable)
    share_rows.append(
        {
            "year": year,
            "truck_listed_fatal_crash_rows": numerator,
            "classifiable_fatal_crash_rows": denominator,
            "truck_listed_share": numerator / denominator if denominator else None,
            "truck_listed_share_percent": 100 * numerator / denominator if denominator else None,
            "no_truck_listed_fatal_crash_rows": denominator - numerator,
        }
    )

values_1 = pd.DataFrame(count_rows)
values_2 = pd.DataFrame(share_rows)
values_1.to_csv(OUT / "values_1.csv", index=False)
values_2.to_csv(OUT / "values_2.csv", index=False)

plt.figure(figsize=(10, 5.8))
plt.plot(values_1["year"], values_1["truck_listed_fatal_crash_rows"], marker="o", linewidth=2)
plt.xticks(list(YEARS), rotation=45)
plt.ylabel("Fatal crash rows")
plt.xlabel("Crash year")
plt.title("Fatal crash records listing a truck (2013–2025)", loc="left", fontsize=14, weight="bold")
plt.suptitle(
    "Police-reported crashes with ≥1 person killed and TRUCK in any of five vehicle-type fields. "
    "Listing does not establish cause; partial years 2012 and 2026 are excluded.",
    x=0.125,
    y=0.91,
    ha="left",
    fontsize=9,
)
plt.grid(axis="y", alpha=0.25)
plt.tight_layout(rect=(0, 0, 1, 0.86))
plt.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close()

plt.figure(figsize=(10, 5.8))
plt.plot(values_2["year"], values_2["truck_listed_share_percent"], marker="o", linewidth=2, color="#b24c2f")
plt.xticks(list(YEARS), rotation=45)
plt.ylabel("Share of classifiable fatal crash rows (%)")
plt.xlabel("Crash year")
plt.title("Share of classifiable fatal crash records listing a truck (2013–2025)", loc="left", fontsize=14, weight="bold")
plt.suptitle(
    "Among fatal crash rows with ≥1 known vehicle type; TRUCK listed in any of five fields. "
    "Presence is not causation; partial years 2012 and 2026 are excluded.",
    x=0.125,
    y=0.91,
    ha="left",
    fontsize=9,
)
plt.grid(axis="y", alpha=0.25)
plt.tight_layout(rect=(0, 0, 1, 0.86))
plt.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close()
