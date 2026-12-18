from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
con = duckdb.connect()
data_path = str(DATA).replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{data_path}')")

specs = [
    (1, "Crash rows", None, "recorded crash rows"),
    (2, "Reported injured persons", "number_of_persons_injured", "reported injured persons"),
    (3, "Reported deaths", "number_of_persons_killed", "reported deaths"),
]

for option_id, title_metric, outcome, unit in specs:
    metric_sql = "COUNT(*)" if outcome is None else f"SUM({outcome})"
    outcome_filter = "" if outcome is None else f"AND {outcome} IS NOT NULL"
    df = con.execute(
        f"""
        SELECT TRIM(CAST(zip_code AS VARCHAR)) AS zip_code,
               {metric_sql} AS value
        FROM crashes
        WHERE crash_date >= DATE '2013-01-01'
          AND crash_date < DATE '2026-01-01'
          AND REGEXP_MATCHES(TRIM(COALESCE(CAST(zip_code AS VARCHAR), '')), '^[0-9]{{5}}$')
          {outcome_filter}
        GROUP BY 1
        ORDER BY value DESC, zip_code ASC
        LIMIT 10
        """
    ).df()
    df["value"] = df["value"].astype("int64")
    df.to_csv(OUT / f"values_{option_id}.csv", index=False)

    fig, ax = plt.subplots(figsize=(10, 6.5))
    bars = ax.barh(df["zip_code"].astype(str), df["value"], color="#2463a5")
    ax.invert_yaxis()
    ax.set_xlabel(unit.capitalize() + " (2013–2025 total)")
    ax.set_ylabel("Five-digit ZIP code")
    ax.set_title(f"NYC ZIP codes with the most {title_metric.lower()}\n2013–2025, five-digit ZIPs")
    ax.grid(axis="x", alpha=0.25)
    ax.set_axisbelow(True)
    ax.bar_label(bars, labels=[f"{int(v):,}" for v in df["value"]], padding=4, fontsize=9)
    note = "Burden counts, not exposure-adjusted risk; 31.0% of dated rows have unassignable ZIPs and are excluded."
    if outcome is not None:
        note += f" Missing {outcome.replace('number_of_persons_', '').replace('_', ' ')} values are excluded."
    note += " Partial 2012 and 2026 are excluded."
    fig.text(0.01, 0.01, note, ha="left", va="bottom", fontsize=8, wrap=True)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

con.close()
