from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
YEARS = range(2013, 2026)
TYPE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
DATA_COLUMNS = [
    "crash_date",
    *TYPE_COLUMNS,
    "number_of_persons_injured",
    "number_of_persons_killed",
]
parquet = (ROOT / "data" / "crashes.parquet").as_posix().replace("'", "''")
selected = ", ".join(f'"{name}"' for name in DATA_COLUMNS)
df = duckdb.connect().execute(
    f"SELECT {selected} FROM read_parquet('{parquet}')"
).fetchdf()
df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
df["year"] = df["crash_date"].dt.year
df = df[df["year"].between(min(YEARS), max(YEARS))].copy()

type_text = df[TYPE_COLUMNS].fillna("").astype(str).apply(lambda column: column.str.strip().str.upper())
suv_match = type_text.apply(
    lambda column: column.str.contains(r"SUV|SPORT\s+UTILITY", regex=True, na=False)
).any(axis=1)
car_match = type_text.apply(
    lambda column: column.str.contains(r"SEDAN|PASSENGER\s+(?:CAR|VEHICLE)", regex=True, na=False)
).any(axis=1)

df["number_of_persons_injured"] = pd.to_numeric(
    df["number_of_persons_injured"], errors="coerce"
)
df["number_of_persons_killed"] = pd.to_numeric(
    df["number_of_persons_killed"], errors="coerce"
)

groups = {
    "SUV": suv_match,
    "Regular car code": car_match,
}
option_specs = {
    1: {
        "title": "Crashes with injury or death",
        "metric": "share of eligible crashes with one or more people injured or killed",
        "required": ["number_of_persons_injured", "number_of_persons_killed"],
        "numerator": lambda x: (x["number_of_persons_injured"] > 0)
        | (x["number_of_persons_killed"] > 0),
        "numerator_column": "injury_or_fatal_crashes",
        "value_column": "share_pct",
        "ylabel": "Crashes with ≥1 person injured or killed (%)",
    },
    2: {
        "title": "Fatal-crash share",
        "metric": "share of eligible crashes with one or more people killed",
        "required": ["number_of_persons_killed"],
        "numerator": lambda x: x["number_of_persons_killed"] > 0,
        "numerator_column": "fatal_crashes",
        "value_column": "fatal_share_pct",
        "ylabel": "Crashes with ≥1 person killed (%)",
    },
    3: {
        "title": "People injured or killed per crash",
        "metric": "mean reported persons injured plus persons killed per eligible crash",
        "required": ["number_of_persons_injured", "number_of_persons_killed"],
        "numerator": lambda x: x["number_of_persons_injured"]
        + x["number_of_persons_killed"],
        "numerator_column": "persons_injured_plus_killed",
        "value_column": "mean_people_injured_or_killed_per_crash",
        "ylabel": "Mean people injured or killed per crash",
    },
}

for option_id, spec in option_specs.items():
    records = []
    for group_name, group_flag in groups.items():
        group_rows = df[group_flag].copy()
        # A crash can be present in both groups; each group is analyzed separately.
        complete = group_rows[spec["required"]].notna().all(axis=1)
        group_rows = group_rows[complete]
        for year in YEARS:
            annual = group_rows[group_rows["year"].eq(year)]
            numerator = spec["numerator"](annual)
            count = int(annual.shape[0])
            if option_id == 1 or option_id == 2:
                numerator_value = int(numerator.sum())
                value = numerator_value / count * 100 if count else float("nan")
            else:
                numerator_value = float(numerator.sum())
                value = numerator_value / count if count else float("nan")
            records.append(
                {
                    "year": year,
                    "vehicle_group": group_name,
                    spec["numerator_column"]: numerator_value,
                    "eligible_crashes": count,
                    spec["value_column"]: value,
                }
            )

    values = pd.DataFrame(records)
    values_path = OUT / f"values_{option_id}.csv"
    values.to_csv(values_path, index=False, float_format="%.8f")

    fig, ax = plt.subplots(figsize=(10.8, 6.4))
    for group_name, color, marker in [
        ("SUV", "#c44e52", "o"),
        ("Regular car code", "#4c72b0", "s"),
    ]:
        series = values[values["vehicle_group"].eq(group_name)]
        ax.plot(
            series["year"],
            series[spec["value_column"]],
            color=color,
            marker=marker,
            linewidth=2.2,
            markersize=5,
            label=group_name,
        )
    ax.set_title(
        f"NYC {spec['title']} by SUV vs regular-car-coded crash involvement\n2013–2025",
        fontsize=13,
        pad=18,
    )
    ax.set_xlabel("Crash year")
    ax.set_ylabel(spec["ylabel"])
    ax.set_xticks(list(YEARS))
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False)
    fig.text(
        0.5,
        0.025,
        "Partial 2012 and 2026 excluded. Passenger-vehicle code is a broad car proxy; mixed crashes count in both groups, and crash-level outcomes cannot be assigned to a specific vehicle.",
        ha="center",
        fontsize=8.2,
        wrap=True,
    )
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
