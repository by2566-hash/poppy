from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


OUT = Path("out")
DATA = "data/crashes.parquet"
UNKNOWN_STREET_VALUES = (
    "UNKNOWN",
    "UNKNOWABLE",
    "UNSPECIFIED",
    "NOT SPECIFIED",
    "NOT REPORTED",
    "NOT PROVIDED",
    "N/A",
    "NA",
    "NONE",
    "NULL",
)
UNKNOWN_SQL = ", ".join("'" + value.replace("'", "''") + "'" for value in UNKNOWN_STREET_VALUES)

OPTIONS = {
    1: {
        "columns": [],
        "expression": "COUNT(*)",
        "metric": "Police-reported crashes",
        "title": "Most police-reported crashes on named Manhattan streets",
        "measure_label": "Crashes",
    },
    2: {
        "columns": ["number_of_persons_injured", "number_of_persons_killed"],
        "expression": "CAST(SUM(number_of_persons_injured + number_of_persons_killed) AS BIGINT)",
        "metric": "People injured plus people killed",
        "title": "People injured plus killed on named Manhattan streets",
        "measure_label": "People injured or killed",
    },
    3: {
        "columns": ["number_of_persons_killed"],
        "expression": "CAST(SUM(number_of_persons_killed) AS BIGINT)",
        "metric": "People killed",
        "title": "People killed on named Manhattan streets",
        "measure_label": "People killed",
    },
}

con = duckdb.connect()
for option_id, spec in OPTIONS.items():
    selected_columns = ["on_street_name", *spec["columns"]]
    select_sql = ", ".join(f'"{column}"' for column in selected_columns)
    not_null_predicates = "".join(f' AND "{column}" IS NOT NULL' for column in spec["columns"])
    sql = f"""
        WITH selected AS (
            SELECT {select_sql}
            FROM read_parquet(?)
            WHERE UPPER(TRIM(borough)) = 'MANHATTAN'
              AND crash_date >= DATE '2013-01-01'
              AND crash_date < DATE '2026-01-01'
              AND on_street_name IS NOT NULL
              AND TRIM(on_street_name) <> ''
              AND UPPER(TRIM(on_street_name)) NOT IN ({UNKNOWN_SQL})
              {not_null_predicates}
        )
        SELECT UPPER(TRIM(on_street_name)) AS street,
               {spec['expression']} AS value
        FROM selected
        GROUP BY UPPER(TRIM(on_street_name))
        ORDER BY value DESC, street ASC
    """
    ranked = con.execute(sql, [DATA]).fetchdf()
    top = ranked.head(15).copy()
    top.insert(0, "rank", range(1, len(top) + 1))
    top = top.rename(columns={"value": "value"})
    top.to_csv(OUT / f"values_{option_id}.csv", index=False)

    fig, ax = plt.subplots(figsize=(12, 8), constrained_layout=True)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("white")
    bars = ax.barh(top["street"], top["value"], color="#176B87", height=0.72)
    ax.invert_yaxis()
    ax.set_xlabel(spec["measure_label"], fontsize=11)
    ax.set_ylabel("")
    ax.xaxis.grid(True, color="#D9E1E5", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_visible(False)
    ax.spines["bottom"].set_color("#AEBBC2")
    ax.tick_params(axis="y", length=0, labelsize=10)
    ax.tick_params(axis="x", labelsize=9, colors="#41515A")
    value_max = float(top["value"].max()) if len(top) else 1.0
    ax.set_xlim(0, value_max * 1.14)
    for bar, value in zip(bars, top["value"]):
        ax.text(
            bar.get_width() + value_max * 0.012,
            bar.get_y() + bar.get_height() / 2,
            f"{value:,.0f}",
            va="center",
            ha="left",
            fontsize=9,
            color="#26343A",
        )
    fig.suptitle(f"{spec['title']} | 2013–2025", x=0.11, y=1.035, ha="left", fontsize=17, fontweight="bold")
    fig.text(
        0.11,
        0.99,
        "Top 15 by cumulative recorded count; named on-street crashes only. Not exposure-adjusted; 21.6% of complete-year Manhattan rows have no usable street name.",
        ha="left",
        va="top",
        fontsize=9,
        color="#53636B",
    )
    fig.text(
        0.11,
        -0.015,
        "Source: NYC police-reported motor vehicle crashes. Street labels are trimmed and uppercased; aliases are not merged.",
        ha="left",
        va="bottom",
        fontsize=8,
        color="#53636B",
    )
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight", facecolor="white")
    plt.close(fig)

con.close()
