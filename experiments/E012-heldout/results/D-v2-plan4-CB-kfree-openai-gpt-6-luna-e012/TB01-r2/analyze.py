import duckdb
import matplotlib.pyplot as plt
import pandas as pd


DATA = "./data/crashes.parquet"
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
UNKNOWN = "('UNKNOWN', 'UNKN', 'UNSPECIFIED', 'N/A', 'NA', 'NONE', 'NULL', 'NOT PROVIDED', 'NOT KNOWN')"
bus_condition = " OR ".join(
    f"contains(upper(trim(coalesce({column}, ''))), 'BUS')" for column in VEHICLE_COLUMNS
)
informative_condition = " OR ".join(
    f"({column} IS NOT NULL AND trim({column}) <> '' "
    f"AND upper(trim({column})) NOT IN {UNKNOWN} "
    f"AND regexp_matches(trim({column}), '[A-Za-z]'))"
    for column in VEHICLE_COLUMNS
)

con = duckdb.connect()
df = con.execute(
    f"""SELECT year(crash_date) AS year,
               count(*) AS all_crash_rows,
               count(*) FILTER (WHERE {informative_condition}) AS classifiable_crash_rows,
               count(*) FILTER (WHERE {bus_condition}) AS bus_identified_crashes
        FROM read_parquet('{DATA}')
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
        GROUP BY year(crash_date)
        ORDER BY year(crash_date)"""
).df()
con.close()
df["all_crash_bus_share_pct"] = 100 * df["bus_identified_crashes"] / df["all_crash_rows"]
df["classifiable_bus_share_pct"] = 100 * df["bus_identified_crashes"] / df["classifiable_crash_rows"]

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
years = df["year"]

plot_specs = [
    {
        "id": 1,
        "column": "bus_identified_crashes",
        "ylabel": "Crash reports",
        "title": "Annual count of NYC crash reports listing a bus (2013–2025)",
        "subtitle": "Bus = BUS in any of five vehicle-type fields; full calendar years only. All-uninformative vehicle coding may conceal buses.",
        "color": "#176B87",
        "value_columns": ["year", "bus_identified_crashes"],
    },
    {
        "id": 2,
        "column": "all_crash_bus_share_pct",
        "ylabel": "Share of crash reports (%)",
        "title": "Annual share of all NYC crash reports listing a bus (2013–2025)",
        "subtitle": "All dated crash reports are the denominator, including unknown vehicle types; this is not exposure-adjusted.",
        "color": "#A34A28",
        "value_columns": ["year", "bus_identified_crashes", "all_crash_rows", "all_crash_bus_share_pct"],
    },
    {
        "id": 3,
        "column": "classifiable_bus_share_pct",
        "ylabel": "Share of classifiable crash reports (%)",
        "title": "Annual bus share among classifiable NYC crash reports (2013–2025)",
        "subtitle": "Denominator requires ≥1 informative vehicle code; all-uninformative rows are excluded. Not exposure-adjusted.",
        "color": "#6A5795",
        "value_columns": ["year", "bus_identified_crashes", "classifiable_crash_rows", "classifiable_bus_share_pct"],
    },
]

for spec in plot_specs:
    fig, ax = plt.subplots(figsize=(10.5, 5.5))
    ax.plot(years, df[spec["column"]], color=spec["color"], linewidth=2.6, marker="o", markersize=5.2)
    ax.set_title(spec["title"], loc="left", fontsize=14, weight="bold", pad=24)
    ax.text(0, 1.015, spec["subtitle"], transform=ax.transAxes, ha="left", va="bottom", fontsize=8.8, color="#4d5962")
    ax.set_xlabel("Calendar year of crash")
    ax.set_ylabel(spec["ylabel"])
    ax.set_xticks(years)
    ax.tick_params(axis="x", rotation=35)
    ax.grid(axis="y", color="#d8dee3", linewidth=0.8, alpha=0.8)
    ax.set_axisbelow(True)
    if spec["id"] == 1:
        ax.set_ylim(bottom=0)
        ax.annotate(f"{int(df.iloc[0][spec['column']]):,}", (years.iloc[0], df.iloc[0][spec["column"]]), xytext=(0, 10), textcoords="offset points", ha="center", fontsize=8)
        ax.annotate(f"{int(df.iloc[-1][spec['column']]):,}", (years.iloc[-1], df.iloc[-1][spec["column"]]), xytext=(0, 10), textcoords="offset points", ha="center", fontsize=8)
    else:
        ax.yaxis.set_major_formatter(lambda x, pos: f"{x:.1f}%")
        ax.set_ylim(bottom=0)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(f"./out/option_{spec['id']}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
    df[spec["value_columns"]].to_csv(f"./out/values_{spec['id']}.csv", index=False)
