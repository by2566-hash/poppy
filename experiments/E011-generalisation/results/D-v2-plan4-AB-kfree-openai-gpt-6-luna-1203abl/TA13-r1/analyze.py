from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
TOP_N = 15

ZIP_FILTER = """
    zip_code IS NOT NULL
    AND regexp_full_match(trim(CAST(zip_code AS VARCHAR)), '[0-9]{5}')
    AND trim(CAST(zip_code AS VARCHAR)) NOT IN ('00000', '99999')
"""
DATE_FILTER = "crash_date IS NOT NULL AND year(crash_date) BETWEEN 2012 AND 2026"


def write_chart(values, id_, metric, x_label, limitation):
    plotted = values.head(TOP_N).sort_values("value", ascending=True).copy()
    plotted.to_csv(OUT / f"values_{id_}.csv", index=False)
    fig_height = max(6.0, 0.36 * len(plotted) + 2.2)
    fig, ax = plt.subplots(figsize=(11, fig_height))
    ax.barh(plotted["zip_code"], plotted["value"], color="#276FBF")
    ax.set_xlabel(x_label)
    ax.set_ylabel("Reported ZIP code")
    ax.set_title(metric, loc="left", fontsize=14, fontweight="bold", pad=24)
    ax.text(0, 1.015, f"Top {TOP_N} ZIP codes | {limitation}", transform=ax.transAxes,
            fontsize=9, color="#555555", va="bottom")
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)
    for y, value in enumerate(plotted["value"]):
        ax.text(value, y, f" {value:,.0f}", va="center", fontsize=8)
    fig.tight_layout()
    fig.savefig(OUT / f"option_{id_}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    OUT.mkdir(exist_ok=True)
    con = duckdb.connect()
    count_sql = f"""
        SELECT trim(CAST(zip_code AS VARCHAR)) AS zip_code,
               count(*)::BIGINT AS value
        FROM read_parquet(?)
        WHERE {DATE_FILTER} AND {ZIP_FILTER}
        GROUP BY 1
        ORDER BY value DESC, zip_code
        LIMIT {TOP_N}
    """
    count_values = con.execute(count_sql, [str(DATA)]).df()
    count_values.insert(0, "rank", range(1, len(count_values) + 1))
    write_chart(
        count_values,
        1,
        "Police-reported crash rows with usable ZIP, by ZIP code, 2012–2026 observed file period",
        "Crash records (rows)",
        "Partial 2012 and 2026; counts are not exposure-adjusted",
    )

    casualty_sql = f"""
        SELECT trim(CAST(zip_code AS VARCHAR)) AS zip_code,
               sum(number_of_persons_injured + number_of_persons_killed)::BIGINT AS value
        FROM read_parquet(?)
        WHERE {DATE_FILTER} AND {ZIP_FILTER}
          AND number_of_persons_injured IS NOT NULL
          AND number_of_persons_killed IS NOT NULL
        GROUP BY 1
        ORDER BY value DESC, zip_code
        LIMIT {TOP_N}
    """
    casualty_values = con.execute(casualty_sql, [str(DATA)]).df()
    casualty_values.insert(0, "rank", range(1, len(casualty_values) + 1))
    write_chart(
        casualty_values,
        2,
        "Injuries plus deaths in complete-outcome crashes with usable ZIP, by ZIP, 2012–2026",
        "Reported persons injured + persons killed",
        "Partial 2012 and 2026; totals are not exposure-adjusted",
    )
    con.close()


if __name__ == "__main__":
    main()
