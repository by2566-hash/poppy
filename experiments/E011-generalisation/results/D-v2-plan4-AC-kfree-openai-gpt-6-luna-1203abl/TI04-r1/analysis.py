from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
PATH_SQL = str(DATA).replace("'", "''")

con = duckdb.connect()
con.execute(
    "CREATE VIEW crashes AS SELECT crash_date, number_of_persons_killed "
    f"FROM read_parquet('{PATH_SQL}')"
)

queries = {
    1: """
        SELECT YEAR(crash_date) AS year,
               COUNT(*) AS eligible_crash_rows,
               SUM(number_of_persons_killed) AS persons_killed
        FROM crashes
        WHERE crash_date >= DATE '2014-01-01'
          AND crash_date < DATE '2026-01-01'
          AND number_of_persons_killed IS NOT NULL
        GROUP BY YEAR(crash_date)
        ORDER BY year
    """,
    2: """
        SELECT YEAR(crash_date) AS year,
               COUNT(*) AS eligible_crash_rows,
               COUNT(*) FILTER (WHERE number_of_persons_killed > 0) AS fatal_crash_rows
        FROM crashes
        WHERE crash_date >= DATE '2014-01-01'
          AND crash_date < DATE '2026-01-01'
          AND number_of_persons_killed IS NOT NULL
        GROUP BY YEAR(crash_date)
        ORDER BY year
    """,
}

specs = {
    1: {
        "column": "persons_killed",
        "ylabel": "Persons killed (count)",
        "title": "Annual persons killed in NYC police-reported motor vehicle crashes\n(known outcomes, 2014–2025)",
        "footnote": "Descriptive crash counts, not a Vision Zero effect estimate; 36 unknown-outcome rows excluded.",
        "chart": "line chart",
    },
    2: {
        "column": "fatal_crash_rows",
        "ylabel": "Fatal crash rows (count)",
        "title": "Annual fatal crash rows in NYC police-reported motor vehicle crashes\n(known outcomes, 2014–2025)",
        "footnote": "Fatal means at least one person killed; descriptive counts, not a Vision Zero effect estimate; 36 unknown-outcome rows excluded.",
        "chart": "bar chart",
    },
}

for option_id, query in queries.items():
    values = con.execute(query).df()
    expected_years = list(range(2014, 2026))
    if values["year"].tolist() != expected_years:
        raise ValueError(f"Option {option_id} does not contain all planned years")

    values.to_csv(OUT / f"values_{option_id}.csv", index=False)
    spec = specs[option_id]
    fig, ax = plt.subplots(figsize=(10, 5.5))
    if spec["chart"] == "line chart":
        ax.plot(values["year"], values[spec["column"]], marker="o", linewidth=2)
    else:
        ax.bar(values["year"], values[spec["column"]], width=0.72)
    ax.set_title(spec["title"], fontsize=13, pad=18)
    ax.set_xlabel("Calendar year of crash")
    ax.set_ylabel(spec["ylabel"])
    ax.set_ylim(bottom=0)
    ax.set_xticks(values["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    fig.text(0.5, 0.015, spec["footnote"], ha="center", va="bottom", fontsize=9)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

con.close()
