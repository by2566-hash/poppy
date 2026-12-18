from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


OUT = Path("out")
DATA = "data/crashes.parquet"
PLACEHOLDERS = (
    "unknown",
    "unk",
    "unspecified",
    "not known",
    "n/a",
    "na",
    "none",
    "null",
    "missing",
    "no street name",
)
PLACEHOLDER_SQL = ", ".join("'" + token.replace("'", "''") + "'" for token in PLACEHOLDERS)
GROUP_SQL = f"""
    CASE
      WHEN on_street_name IS NULL OR trim(on_street_name) = ''
        OR lower(trim(on_street_name)) IN ({PLACEHOLDER_SQL})
      THEN 'Street not recorded'
      ELSE trim(on_street_name)
    END
"""


def prepare_data(metric_sql: str, metric_label: str) -> pd.DataFrame:
    con = duckdb.connect()
    con.execute(
        f"""
        CREATE VIEW grouped AS
        SELECT {GROUP_SQL} AS street_group,
               {metric_sql} AS metric_value
        FROM read_parquet('{DATA}')
        WHERE upper(trim(borough)) = 'MANHATTAN'
          AND crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
        GROUP BY street_group
        """
    )
    data = con.execute(
        """
        SELECT street_group, metric_value
        FROM grouped
        WHERE street_group <> 'Street not recorded'
        ORDER BY metric_value DESC, street_group
        LIMIT 10
        """
    ).df()
    unknown = con.execute(
        """
        SELECT street_group, metric_value
        FROM grouped
        WHERE street_group = 'Street not recorded'
        """
    ).df()
    con.close()
    data.insert(0, "rank", range(1, len(data) + 1))
    data["group_type"] = "Named street"
    if not unknown.empty:
        unknown.insert(0, "rank", pd.NA)
        unknown["group_type"] = "Street not recorded"
    data = pd.concat([data, unknown], ignore_index=True)
    data = data[["rank", "street_group", "group_type", "metric_value"]]
    data["metric_value"] = data["metric_value"].astype("int64")
    data.to_csv(OUT / f"values_{metric_label}.csv", index=False)
    return data


def draw(data: pd.DataFrame, ident: int, title: str, subtitle: str, xlabel: str):
    # Known streets rank among named streets; the unrecorded group is retained at the bottom.
    fig_height = max(6.2, 0.42 * len(data) + 2.2)
    fig, ax = plt.subplots(figsize=(11.5, fig_height))
    colors = ["#9babbc" if t == "Street not recorded" else "#1479a8" for t in data["group_type"]]
    y = list(range(len(data)))
    bars = ax.barh(y, data["metric_value"], color=colors, height=0.68)
    ax.set_yticks(y, labels=data["street_group"])
    ax.invert_yaxis()
    ax.set_xlabel(xlabel, fontsize=11, labelpad=10)
    ax.set_title(title, loc="left", fontsize=17, fontweight="bold", pad=44)
    ax.text(0, 1.035, subtitle, transform=ax.transAxes, ha="left", va="bottom", fontsize=9.5, color="#4c5965")
    ax.grid(axis="x", color="#d9e0e5", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color("#b7c1c9")
    ax.tick_params(axis="y", length=0, labelsize=9.5, pad=8)
    ax.tick_params(axis="x", colors="#53616d", labelsize=9)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda value, _: f"{value:,.0f}"))
    maximum = int(data["metric_value"].max())
    ax.set_xlim(0, maximum * 1.13 if maximum else 1)
    for bar, value in zip(bars, data["metric_value"]):
        ax.text(value + maximum * 0.012, bar.get_y() + bar.get_height() / 2, f"{value:,.0f}", va="center", ha="left", fontsize=9, color="#263642")
    fig.text(0.12, 0.025, "Source: NYC police-reported motor vehicle crash records · 2013–2025", fontsize=8, color="#65717b")
    fig.tight_layout(rect=(0.10, 0.055, 0.98, 0.96))
    fig.savefig(OUT / f"option_{ident}.png", dpi=220, facecolor="white", bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    crashes = prepare_data("count(*)", "1")
    draw(
        crashes,
        1,
        "Manhattan | Police-reported crashes by street, 2013–2025",
        "Cumulative counts, not exposure-adjusted risk; partial 2012 and 2026 are excluded. Missing street names are shown separately.",
        "Police-reported crashes",
    )

    deaths = prepare_data("sum(number_of_persons_killed)", "2")
    draw(
        deaths,
        2,
        "Manhattan | Reported persons killed by street, 2013–2025",
        "Known death counts, not exposure-adjusted risk; six NULL death values are omitted. Partial 2012 and 2026 are excluded.",
        "Reported persons killed",
    )
