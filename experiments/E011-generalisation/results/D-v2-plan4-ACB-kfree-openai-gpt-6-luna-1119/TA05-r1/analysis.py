import csv

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


PATH = "data/crashes.parquet"
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
TYPE_SUV = [f"(upper(coalesce({c}, '')) LIKE '%SUV%' OR upper(coalesce({c}, '')) LIKE '%SPORT UTILITY%')" for c in TYPE_COLS]
TYPE_CAR = [f"((upper(coalesce({c}, '')) LIKE '%SEDAN%' OR upper(trim(coalesce({c}, ''))) IN ('CAR', 'PASSENGER VEHICLE', 'AUTOMOBILE')) AND NOT (upper(coalesce({c}, '')) LIKE '%SUV%' OR upper(coalesce({c}, '')) LIKE '%SPORT UTILITY%'))" for c in TYPE_COLS]
SUV = "(" + " OR ".join(TYPE_SUV) + ")"
CAR = "(" + " OR ".join(TYPE_CAR) + ")"

db = duckdb.connect()
select_cols = ", ".join(TYPE_COLS)
db.execute(f"CREATE TEMP VIEW raw AS SELECT crash_date, number_of_persons_injured, number_of_persons_killed, {select_cols} FROM read_parquet('{PATH}')")
db.execute(f"CREATE TEMP VIEW classified AS SELECT *, {SUV} AS suv, {CAR} AS regular_car FROM raw WHERE year(crash_date) BETWEEN 2013 AND 2025")

specs = [
    {
        "id": 1,
        "condition": "suv AND NOT regular_car",
        "group": "SUV-only crash",
        "eligible": "number_of_persons_injured IS NOT NULL",
        "numerator": "count(*) FILTER (WHERE number_of_persons_injured > 0)",
        "denominator": "count(*) FILTER (WHERE number_of_persons_injured IS NOT NULL)",
        "metric": "injury-involved crash share",
        "axis": "Crash rows with ≥1 person injured (%)",
        "title": "Injury-involved crash share by recorded vehicle class",
        "subtitle": "NYC SUV-only vs regular-car-only crashes, 2013–2025; excludes mixed-class crashes",
        "footnote": "Crash-level outcome; not vehicle-specific risk or exposure-adjusted.",
    },
    {
        "id": 2,
        "condition": "regular_car AND NOT suv",
        "group": "Regular-car-only crash",
        "eligible": "number_of_persons_injured IS NOT NULL AND number_of_persons_killed IS NOT NULL",
        "numerator": "sum(number_of_persons_injured + number_of_persons_killed) FILTER (WHERE number_of_persons_injured IS NOT NULL AND number_of_persons_killed IS NOT NULL)",
        "denominator": "count(*) FILTER (WHERE number_of_persons_injured IS NOT NULL AND number_of_persons_killed IS NOT NULL)",
        "metric": "mean injured or killed people per crash",
        "axis": "Mean people injured or killed per crash",
        "title": "Mean casualty burden per crash by recorded vehicle class",
        "subtitle": "NYC SUV-only vs regular-car-only crashes, 2013–2025; excludes mixed-class crashes",
        "footnote": "Crash-level casualty burden; not vehicle-specific risk or exposure-adjusted.",
    },
]

for spec in specs:
    records = []
    for year in range(2013, 2026):
        for label, condition in [("SUV-only crash", "suv AND NOT regular_car"), ("Regular-car-only crash", "regular_car AND NOT suv")]:
            row = db.execute(
                f"SELECT {spec['numerator']} AS numerator, {spec['denominator']} AS denominator "
                f"FROM classified WHERE year(crash_date) = {year} AND ({condition})"
            ).fetchone()
            numerator, denominator = row
            records.append({
                "year": year,
                "group": label,
                "numerator": numerator,
                "denominator": denominator,
                "value": numerator / denominator if denominator else None,
            })

    df = pd.DataFrame(records)
    df.to_csv(f"out/values_{spec['id']}.csv", index=False, float_format="%.8f")

    fig, ax = plt.subplots(figsize=(10.8, 6.2))
    colors = {"SUV-only crash": "#c44e52", "Regular-car-only crash": "#4c72b0"}
    for group in ["SUV-only crash", "Regular-car-only crash"]:
        sub = df[df["group"] == group]
        values = sub["value"] * 100 if spec["id"] == 1 else sub["value"]
        ax.plot(sub["year"], values, marker="o", linewidth=2.2, markersize=4.5, label=group, color=colors[group])
    ax.set_title(spec["title"], fontsize=15, weight="bold", pad=26)
    ax.text(0.5, 1.015, spec["subtitle"], transform=ax.transAxes, ha="center", va="bottom", fontsize=9.5, color="#444444")
    ax.set_xlabel("Crash year")
    ax.set_ylabel(spec["axis"])
    ax.set_ylim(0, 50 if spec["id"] == 1 else 0.65)
    ax.set_xticks(range(2013, 2026, 1))
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.28)
    ax.legend(frameon=False, loc="best")
    fig.text(0.5, 0.015, spec["footnote"], ha="center", fontsize=9, color="#555555")
    fig.tight_layout(rect=(0, 0.045, 1, 0.96))
    fig.savefig(f"out/option_{spec['id']}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
