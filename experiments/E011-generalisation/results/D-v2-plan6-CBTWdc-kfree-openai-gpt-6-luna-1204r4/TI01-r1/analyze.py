import duckdb
import matplotlib.pyplot as plt
import pandas as pd


TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
TAXI_LABELS = {"taxi"}
PRIVATE_LABELS = {
    "2 dr sedan",
    "4 dr sedan",
    "black suv",
    "car/suv",
    "convertible",
    "coupe",
    "passenger vehicle",
    "sedan",
    "sport utility / station wagon",
    "station wagon/sport utility vehicle",
    "suv",
    "suv /",
    "sw/suv",
}
YEARS = list(range(2013, 2026))

con = duckdb.connect()
columns = ", ".join(
    [
        "crash_date",
        *TYPE_COLS,
        "number_of_persons_injured",
        "number_of_persons_killed",
    ]
)
df = con.execute(
    f"SELECT {columns} FROM read_parquet('./data/crashes.parquet') "
    "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"
).fetchdf()
df["year"] = df["crash_date"].dt.year
types = pd.DataFrame(
    {col: df[col].fillna("").astype(str).str.strip().str.casefold() for col in TYPE_COLS}
)
groups = {
    "Taxi-labeled": types.isin(TAXI_LABELS).any(axis=1),
    "Private-passenger-car-labeled": types.isin(PRIVATE_LABELS).any(axis=1),
}
injured = pd.to_numeric(df["number_of_persons_injured"], errors="coerce")
killed = pd.to_numeric(df["number_of_persons_killed"], errors="coerce")


def annual_values(outcome_name, complete, outcome_mask):
    rows = []
    for group_name, group_mask in groups.items():
        for year in YEARS:
            eligible = group_mask & df["year"].eq(year) & complete
            denominator = int(eligible.sum())
            numerator = int((eligible & outcome_mask).sum())
            rows.append(
                {
                    "year": year,
                    "group": group_name,
                    "numerator_crash_records": numerator,
                    "denominator_crash_records": denominator,
                    "percentage": (100 * numerator / denominator) if denominator else float("nan"),
                }
            )
    values = pd.DataFrame(rows)
    values.to_csv(f"./out/values_{outcome_name}.csv", index=False, float_format="%.6f")
    return values


injury_or_fatal = annual_values(
    "1",
    injured.notna() & killed.notna(),
    injured.gt(0) | killed.gt(0),
)
fatal = annual_values("2", killed.notna(), killed.gt(0))


def chart(values, filename, title, subtitle, ylabel, y_limit=None):
    fig, ax = plt.subplots(figsize=(11.5, 6.2))
    for group_name, part in values.groupby("group", sort=False):
        ax.plot(
            part["year"],
            part["percentage"],
            marker="o",
            linewidth=2.2,
            markersize=4,
            label=group_name,
        )
    ax.set_title(title, fontsize=15, weight="bold", loc="left", pad=36)
    fig.text(0.125, 0.91, subtitle, ha="left", va="top", fontsize=9.2, color="#444444")
    ax.set_xlabel("Crash year")
    ax.set_ylabel(ylabel)
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False, loc="best")
    if y_limit is not None:
        ax.set_ylim(0, y_limit)
    fig.text(
        0.125,
        0.015,
        "Police-reported crash records only; this is not risk per trip. Outcomes cover everyone in each crash, not a specific vehicle.",
        ha="left",
        fontsize=8.5,
        color="#444444",
    )
    fig.tight_layout(rect=(0, 0.05, 1, 0.88))
    fig.savefig(filename, dpi=180, bbox_inches="tight")
    plt.close(fig)


chart(
    injury_or_fatal,
    "./out/option_1.png",
    "Crash records with injury or fatality (%) — taxi- and private-car-labeled groups, NYC, 2013–2025",
    "Denominator: matching crashes with both person-injured and person-killed fields recorded. Private-car group includes generic ‘passenger vehicle’ labels.",
    "Share of complete-outcome crash records (%)",
)
chart(
    fatal,
    "./out/option_2.png",
    "Crash records with a reported fatality (%) — taxi- and private-car-labeled groups, NYC, 2013–2025",
    "Denominator: matching crashes with the person-killed field recorded. Private-car group includes generic ‘passenger vehicle’ labels.",
    "Share of crash records (%)",
    y_limit=0.25,
)

for label, values in (("injury_or_fatal", injury_or_fatal), ("fatal", fatal)):
    print(f"{label}:")
    for year in (2013, 2019, 2020, 2025):
        part = values[values.year.eq(year)]
        print(part.to_string(index=False))
