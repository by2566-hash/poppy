from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
ZIP = "trim(CAST(zip_code AS VARCHAR))"
VALID_ZIP = f"({ZIP} ~ '^[0-9]{{5}}$' AND {ZIP} NOT IN ('00000', '99999'))"
SPECS = [
    {
        "id": 1,
        "metric": "Police-reported crash rows",
        "expression": "count(*)",
        "outcome_filter": "",
        "title": "Police-reported crash count by ZIP code",
        "population": "Valid five-digit ZIP-coded crash rows, 2012-2026",
        "limitation": "ZIP-missing/malformed rows excluded; 2012 and 2026 are partial; counts are not exposure-adjusted.",
        "axis": "Crash rows",
    },
    {
        "id": 2,
        "metric": "Recorded people injured (sum of number_of_persons_injured)",
        "expression": "sum(number_of_persons_injured)",
        "outcome_filter": "AND number_of_persons_injured IS NOT NULL",
        "title": "Recorded injured people by ZIP code",
        "population": "Valid five-digit ZIP-coded crashes with recorded injury values, 2012-2026",
        "limitation": "ZIP-missing/malformed and 11 missing-injury rows excluded; 2012 and 2026 are partial; totals are not exposure-adjusted.",
        "axis": "Recorded people injured",
    },
    {
        "id": 3,
        "metric": "Recorded people killed (sum of number_of_persons_killed)",
        "expression": "sum(number_of_persons_killed)",
        "outcome_filter": "AND number_of_persons_killed IS NOT NULL",
        "title": "Recorded people killed by ZIP code",
        "population": "Valid five-digit ZIP-coded crashes with recorded death values, 2012-2026",
        "limitation": "ZIP-missing/malformed and missing-death rows excluded (6,729 in partial 2026); 2012 and 2026 are partial; totals are not exposure-adjusted.",
        "axis": "Recorded people killed",
    },
]


def main():
    con = duckdb.connect()
    for spec in SPECS:
        query = f"""
            SELECT {ZIP} AS zip_code, {spec['expression']} AS value
            FROM read_parquet('{DATA}')
            WHERE {VALID_ZIP}
              AND crash_date >= DATE '2012-07-01'
              AND crash_date <= DATE '2026-06-11'
              {spec['outcome_filter']}
            GROUP BY 1
            ORDER BY value DESC, zip_code
            LIMIT 15
        """
        frame = con.execute(query).fetchdf()
        frame.insert(0, "rank", range(1, len(frame) + 1))
        frame.insert(2, "metric", spec["metric"])
        frame.to_csv(OUT / f"values_{spec['id']}.csv", index=False)

        plot_frame = frame.sort_values("value", ascending=True)
        fig, ax = plt.subplots(figsize=(11, 8))
        bars = ax.barh(plot_frame["zip_code"], plot_frame["value"], color="#277da1")
        ax.bar_label(bars, labels=[f"{v:,.0f}" for v in plot_frame["value"]], padding=4, fontsize=9)
        ax.set_xlabel(spec["axis"])
        ax.set_ylabel("ZIP code")
        ax.set_title(f"{spec['title']}\n{spec['population']}", loc="left", fontsize=15, pad=15)
        fig.text(0.12, 0.025, f"Top 15 ZIP codes. Limitation: {spec['limitation']}", fontsize=9, wrap=True)
        ax.spines[["top", "right"]].set_visible(False)
        ax.grid(axis="x", alpha=0.22)
        ax.set_axisbelow(True)
        fig.tight_layout(rect=(0, 0.07, 1, 1))
        fig.savefig(OUT / f"option_{spec['id']}.png", dpi=180, bbox_inches="tight")
        plt.close(fig)
        print(spec["id"], frame.iloc[0]["zip_code"], int(frame.iloc[0]["value"]))
    con.close()


if __name__ == "__main__":
    main()
