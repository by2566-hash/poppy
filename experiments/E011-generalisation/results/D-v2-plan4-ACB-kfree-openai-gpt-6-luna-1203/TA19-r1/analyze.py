from pathlib import Path
import duckdb
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
parquet_path = str(ROOT / "data/crashes.parquet").replace("'", "''")
con = duckdb.connect()

df = con.execute(f"""
    SELECT year(crash_date)::INTEGER AS year,
           contributing_factor_vehicle_1 AS factor,
           number_of_pedestrians_injured AS injured,
           number_of_pedestrians_killed AS killed
    FROM read_parquet('{parquet_path}')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
""").df()

UNKNOWN_LABELS = {
    "unknown", "unspecified", "not specified", "not reported", "missing",
    "n/a", "na", "null"
}

def factor_group(value):
    if pd.isna(value):
        return "Not reported"
    label = str(value).strip()
    if not label or label.lower() in UNKNOWN_LABELS:
        return "Not reported"
    return label

df["factor_group"] = df["factor"].map(factor_group)
df["casualties"] = df["injured"] + df["killed"]
df["is_named"] = df["factor_group"] != "Not reported"

# Option 1: injury-plus-death burden by primary reported factor.
casualty_totals = df.groupby("factor_group", as_index=False).agg(
    pedestrian_injuries=("injured", "sum"),
    pedestrian_deaths=("killed", "sum"),
    crash_records=("factor_group", "size"),
)
casualty_totals["pedestrian_casualties"] = casualty_totals["pedestrian_injuries"] + casualty_totals["pedestrian_deaths"]
named_totals = casualty_totals[casualty_totals["factor_group"] != "Not reported"].sort_values(
    ["pedestrian_casualties", "factor_group"], ascending=[False, True]
)
selected_named = named_totals.head(10)["factor_group"].tolist()
failure_labels = [label for label in named_totals["factor_group"] if "failure to yield" in label.lower()]
for label in failure_labels:
    if label not in selected_named:
        selected_named.append(label)

def reduce_factors(frame, keep):
    result = frame.copy()
    result["plotted_group"] = result["factor_group"].where(
        result["factor_group"].isin(keep) | (result["factor_group"] == "Not reported"),
        "Other reported factors",
    )
    return result

df1 = reduce_factors(df, selected_named)
values1 = df1.groupby("plotted_group", as_index=False).agg(
    pedestrian_injuries=("injured", "sum"),
    pedestrian_deaths=("killed", "sum"),
    crash_records=("plotted_group", "size"),
)
values1["pedestrian_casualties"] = values1["pedestrian_injuries"] + values1["pedestrian_deaths"]
values1 = values1.rename(columns={"plotted_group": "primary_factor_group"}).sort_values("pedestrian_casualties", ascending=True)
values1.to_csv(OUT / "values_1.csv", index=False)

fig, ax = plt.subplots(figsize=(12, max(6, 0.42 * len(values1))))
colors = ["#c44e52" if "failure to yield" in label.lower() else "#4c72b0" for label in values1["primary_factor_group"]]
ax.barh(values1["primary_factor_group"], values1["pedestrian_casualties"], color=colors)
ax.set_xlabel("Reported pedestrian injuries + deaths (persons)")
ax.set_title("Reported Pedestrian Casualties by Primary Contributing Factor\nNYC police-reported crash records, complete years 2013–2025")
fig.text(0.01, 0.01, "Limitation: vehicle 1's primary reported factor is not verified causal attribution; no pedestrian-exposure denominator.", fontsize=9)
fig.tight_layout(rect=(0, 0.04, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180)
plt.close(fig)

# Option 2: annual distribution of pedestrian-fatal crash records.
fatal = df[df["killed"] > 0].copy()
fatal_named = fatal[fatal["factor_group"] != "Not reported"].groupby("factor_group").size().sort_values(ascending=False)
selected_fatal = fatal_named.head(6).index.tolist()
failure_fatal_labels = [label for label in fatal_named.index if "failure to yield" in label.lower()]
for label in failure_fatal_labels:
    if label not in selected_fatal:
        selected_fatal.append(label)
fatal = reduce_factors(fatal, selected_fatal)

annual = fatal.groupby(["year", "plotted_group"], as_index=False).size().rename(columns={"size": "fatal_crash_rows"})
denominators = fatal.groupby("year").size().rename("denominator_fatal_crashes")
annual = annual.join(denominators, on="year")
annual["share_percent"] = 100 * annual["fatal_crash_rows"] / annual["denominator_fatal_crashes"]
annual["year"] = annual["year"].astype(str)
pooled = fatal.groupby("plotted_group", as_index=False).size().rename(columns={"size": "fatal_crash_rows"})
pooled["year"] = "2013–2025 pooled"
pooled["denominator_fatal_crashes"] = len(fatal)
pooled["share_percent"] = 100 * pooled["fatal_crash_rows"] / pooled["denominator_fatal_crashes"]
values2 = pd.concat([annual, pooled], ignore_index=True)
values2 = values2.rename(columns={"year": "period", "plotted_group": "primary_factor_group"})
values2 = values2[["period", "primary_factor_group", "fatal_crash_rows", "denominator_fatal_crashes", "share_percent"]]
values2.to_csv(OUT / "values_2.csv", index=False)

period_order = [str(year) for year in range(2013, 2026)] + ["2013–2025 pooled"]
plot_data = values2.pivot(index="period", columns="primary_factor_group", values="share_percent").fillna(0).reindex(period_order)
group_order = plot_data.loc["2013–2025 pooled"].sort_values(ascending=False).index.tolist()
plot_data = plot_data[group_order]
palette = {}
standard = plt.get_cmap("tab20")
for i, label in enumerate(group_order):
    palette[label] = "#c44e52" if "failure to yield" in label.lower() else standard(i % 20)

fig, ax = plt.subplots(figsize=(14, 8))
positions = list(range(len(plot_data.index)))
bottom = [0.0] * len(plot_data.index)
for label in group_order:
    vals = plot_data[label].to_numpy()
    ax.bar(positions, vals, bottom=bottom, label=label, color=palette[label], width=0.78)
    bottom = [base + value for base, value in zip(bottom, vals)]
ax.set_ylim(0, 100)
ax.set_ylabel("Share of pedestrian-fatal crash records (%)")
ax.set_xlabel("Crash year (pooled period shown at right)")
ax.set_title("Primary Reported Factors Among Crashes with a Pedestrian Death\nAnnual share of eligible NYC crash records, 2013–2025")
ax.set_xticks(positions, plot_data.index, rotation=35, ha="right")
ax.legend(title="Primary factor", bbox_to_anchor=(1.02, 1), loc="upper left", frameon=False)
fig.text(0.01, 0.01, "Limitation: vehicle 1's primary factor is not verified causal attribution; shares use annual fatal-crash record counts, not pedestrian exposure.", fontsize=9)
fig.tight_layout(rect=(0, 0.04, 0.82, 1))
fig.savefig(OUT / "option_2.png", dpi=180)
plt.close(fig)
