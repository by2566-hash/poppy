import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]


def main():
    plans = [json.loads((OUT / f"plan_{i}.json").read_text())["final_plan"] for i in (1, 2)]
    years = (2013, 2025)
    alcohol_match = " OR ".join(
        f"lower(trim(coalesce(\"{column}\", ''))) = 'alcohol involvement'" for column in FACTORS
    )
    con = duckdb.connect()
    values = con.execute(
        f"""
        SELECT year(crash_date)::INTEGER AS year,
               count(*) FILTER (WHERE {alcohol_match})::BIGINT AS alcohol_match_crash_rows,
               count(*)::BIGINT AS all_crash_rows
        FROM read_parquet(?)
        WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
        GROUP BY year
        ORDER BY year
        """,
        [str(PARQUET)],
    ).fetchdf()
    if values["year"].tolist() != list(range(years[0], years[1] + 1)):
        raise ValueError("Expected one row for each complete calendar year 2013–2025")
    values["reported_alcohol_share_pct"] = (
        100 * values["alcohol_match_crash_rows"] / values["all_crash_rows"]
    )
    values.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
    values.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

    notes = (
        "Alcohol is identified only when a contributing-factor field says Alcohol Involvement; "
        "unknown factors may hide involvement. Factor_1 recording changed around 2016."
    )
    plots = [
        {
            "id": 1,
            "title": "Annual count of NYC police-reported crashes with alcohol listed as a contributing factor\n"
            "All crash rows, complete calendar years 2013–2025",
            "ylabel": "Crash rows with an alcohol factor recorded",
            "column": "alcohol_match_crash_rows",
            "format": lambda value: f"{int(value):,}",
        },
        {
            "id": 2,
            "title": "Annual share of NYC police-reported crashes with alcohol listed as a contributing factor\n"
            "All crash rows as denominator, complete calendar years 2013–2025",
            "ylabel": "Share of all crash rows (%)",
            "column": "reported_alcohol_share_pct",
            "format": lambda value: f"{value:.2f}%",
        },
    ]
    for spec in plots:
        fig, ax = plt.subplots(figsize=(10.5, 5.8))
        ax.plot(values["year"], values[spec["column"]], marker="o", linewidth=2.2, color="#176B87")
        ax.set_xticks(values["year"])
        ax.tick_params(axis="x", rotation=45)
        ax.set_ylabel(spec["ylabel"])
        ax.set_xlabel("Crash year")
        ax.set_title(spec["title"], loc="left", fontsize=13, pad=16)
        ax.grid(axis="y", alpha=0.28)
        ax.spines[["top", "right"]].set_visible(False)
        ax.margins(x=0.035)
        fig.text(0.01, 0.015, notes, ha="left", va="bottom", fontsize=8, color="#444444")
        fig.tight_layout(rect=(0, 0.06, 1, 1))
        fig.savefig(OUT / f"option_{spec['id']}.png", dpi=180, bbox_inches="tight")
        plt.close(fig)

    print(values.to_string(index=False))


if __name__ == "__main__":
    main()
