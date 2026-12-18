import csv

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


PATH = "data/crashes.parquet"
VEHICLES = [f"vehicle_type_code{i}" for i in range(1, 6)]
PLACEHOLDERS = [
    "UNKNOWN", "UNK", "UNKNO", "UN/C", "N/A", "NA", "NONE",
    "NOT REPORTED", "NOT KNOWN", "UNSPECIFIED", "OTHER", "FDNY",
]
emergency_terms = "AMBUL|AMBU|FIRE|FDNY TRUCK"
emergency_expr = " OR ".join(
    f"regexp_matches(upper(trim(coalesce({col},''))), '{emergency_terms}')"
    for col in VEHICLES
)
usable_expr = " OR ".join(
    f"(trim(coalesce({col},''))<>'' AND upper(trim({col})) NOT IN "
    f"({','.join(repr(value) for value in PLACEHOLDERS)}))"
    for col in VEHICLES
)

con = duckdb.connect()
query = f"""
WITH classified AS (
    SELECT
        year(crash_date) AS year,
        number_of_persons_injured,
        CASE WHEN ({emergency_expr}) THEN 'Ambulance/fire-truck label'
             WHEN ({usable_expr}) THEN 'Other usable vehicle label'
             ELSE NULL END AS vehicle_group
    FROM read_parquet(?)
    WHERE year(crash_date) BETWEEN 2013 AND 2025
),
annual AS (
    SELECT year, vehicle_group,
           count(*) AS denominator,
           sum(CASE WHEN number_of_persons_injured > 0 THEN 1 ELSE 0 END) AS injury_crashes,
           sum(number_of_persons_injured) AS persons_injured
    FROM classified
    WHERE vehicle_group IS NOT NULL AND number_of_persons_injured IS NOT NULL
    GROUP BY year, vehicle_group
)
SELECT year, vehicle_group, denominator, injury_crashes, persons_injured
FROM annual ORDER BY year, vehicle_group
"""
annual = con.execute(query, [PATH]).df()

summaries = []
for group, g in annual.groupby("vehicle_group", sort=False):
    summaries.append({
        "year": "2013-2025 pooled",
        "vehicle_group": group,
        "denominator": int(g["denominator"].sum()),
        "injury_crashes": int(g["injury_crashes"].sum()),
        "persons_injured": int(g["persons_injured"].sum()),
    })
pooled = pd.DataFrame(summaries)

values1 = annual[["year", "vehicle_group", "injury_crashes", "denominator"]].copy()
values1["metric_value"] = 100 * values1["injury_crashes"] / values1["denominator"]
values1["metric"] = "Percent of crashes with at least one person injured"
pooled1 = pooled[["year", "vehicle_group", "injury_crashes", "denominator"]].copy()
pooled1["metric_value"] = 100 * pooled1["injury_crashes"] / pooled1["denominator"]
pooled1["metric"] = "Percent of crashes with at least one person injured"
pd.concat([values1, pooled1], ignore_index=True).to_csv("out/values_1.csv", index=False, float_format="%.6f")

values2 = annual[["year", "vehicle_group", "persons_injured", "denominator"]].copy()
values2 = values2.rename(columns={"persons_injured": "numerator"})
values2["metric_value"] = values2["numerator"] / values2["denominator"]
values2["metric"] = "Mean persons injured per crash"
pooled2 = pooled[["year", "vehicle_group", "persons_injured", "denominator"]].copy()
pooled2 = pooled2.rename(columns={"persons_injured": "numerator"})
pooled2["metric_value"] = pooled2["numerator"] / pooled2["denominator"]
pooled2["metric"] = "Mean persons injured per crash"
pd.concat([values2, pooled2], ignore_index=True).to_csv("out/values_2.csv", index=False, float_format="%.6f")

colors = {
    "Ambulance/fire-truck label": "#c44536",
    "Other usable vehicle label": "#35618f",
}
labels = {
    "Ambulance/fire-truck label": "Ambulance/fire-truck label",
    "Other usable vehicle label": "Other usable vehicle label",
}

for option, values, pooled_values, ylabel, title, footnote in [
    (
        1, values1, pooled1, "Crashes with injury (%)",
        "Police-reported NYC crashes: share with injury, emergency-labeled vs other types",
        "Vehicle type is free text; labels do not establish emergency response status or fault. Partial 2012 and 2026 are omitted.",
    ),
    (
        2, values2, pooled2, "Persons injured per crash",
        "Police-reported NYC crashes: mean injured persons, emergency-labeled vs other types",
        "Vehicle type is free text; labels do not establish emergency response status or fault. Partial 2012 and 2026 are omitted.",
    ),
]:
    fig, ax = plt.subplots(figsize=(10, 5.8))
    for group in ["Ambulance/fire-truck label", "Other usable vehicle label"]:
        g = values[values["vehicle_group"] == group].sort_values("year")
        pg = pooled_values[pooled_values["vehicle_group"] == group].iloc[0]
        ax.plot(g["year"], g["metric_value"], marker="o", linewidth=2,
                color=colors[group], label=labels[group])
        ax.axhline(pg["metric_value"], color=colors[group], linestyle="--",
                   alpha=0.65, linewidth=1.5,
                   label=f"{labels[group]} pooled 2013-2025")
    fig.suptitle(title, fontsize=14, y=0.985)
    fig.text(
        0.5, 0.925,
        "Population: police-reported NYC crashes with usable vehicle-type labels, 2013-2025",
        ha="center", va="center", fontsize=9,
    )
    ax.set_xlabel("Crash year")
    ax.set_ylabel(ylabel)
    ax.set_xticks(range(2013, 2026, 1))
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False, ncol=2, fontsize=8, loc="best")
    fig.text(0.5, 0.01, footnote, ha="center", fontsize=8, color="#444444")
    fig.tight_layout(rect=(0, 0.045, 1, 0.89))
    fig.savefig(f"out/option_{option}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

print("Pooled injury-crash shares (%):")
print(pooled1.assign(metric_value=100 * pooled1.injury_crashes / pooled1.denominator)[["vehicle_group", "injury_crashes", "denominator", "metric_value"]].to_string(index=False))
print("Pooled mean persons injured per crash:")
print(pooled2.assign(metric_value=pooled2.numerator / pooled2.denominator)[["vehicle_group", "numerator", "denominator", "metric_value"]].to_string(index=False))
