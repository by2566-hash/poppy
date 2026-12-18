import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data" / "crashes.parquet"
OUT = Path(__file__).resolve().parent
UNKNOWN = ["unknown", "unspecified", "not known", "not reported", "n/a", "na", "null", "none"]
VEHICLE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]


def q(value):
    return "'" + value.replace("'", "''") + "'"


def main():
    con = duckdb.connect()
    path = str(DATA).replace("'", "''")
    con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{path}')")
    unknown_sql = ", ".join(q(value) for value in UNKNOWN)
    valid_terms = [
        f'("{column}" IS NOT NULL AND trim("{column}") <> \'\' AND lower(trim("{column}")) NOT IN ({unknown_sql}))'
        for column in VEHICLE_COLS
    ]
    code_count = " + ".join(f"CASE WHEN {term} THEN 1 ELSE 0 END" for term in valid_terms)
    eligible = f"({code_count}) >= 1"
    multi = f"({code_count}) >= 2"
    rows = con.execute(
        f"SELECT year(crash_date) AS year, count(*) AS all_crashes, "
        f"count(*) FILTER (WHERE {eligible}) AS coded_crashes, "
        f"count(*) FILTER (WHERE {multi}) AS multi_coded_crashes "
        f"FROM crashes WHERE crash_date IS NOT NULL AND year(crash_date) BETWEEN 2013 AND 2025 "
        f"GROUP BY year ORDER BY year"
    ).fetchall()
    con.close()

    for option_id in (1, 2):
        data = []
        for year, all_crashes, coded_crashes, multi_coded_crashes in rows:
            denominator = all_crashes if option_id == 1 else coded_crashes
            value = multi_coded_crashes if option_id == 1 else round(100 * multi_coded_crashes / denominator, 2)
            data.append({
                "year": year,
                "numerator_multi_coded_crash_rows": multi_coded_crashes,
                "denominator_crash_rows": denominator,
                "metric_value": value,
            })
        values_path = OUT / f"values_{option_id}.csv"
        with values_path.open("w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=list(data[0].keys()))
            writer.writeheader()
            writer.writerows(data)

        fig, ax = plt.subplots(figsize=(10, 5.8))
        years = [row["year"] for row in data]
        metric_values = [row["metric_value"] for row in data]
        ax.plot(years, metric_values, marker="o", linewidth=2, color="#245b8f")
        ax.set_xticks(years)
        ax.tick_params(axis="x", rotation=45)
        ax.grid(axis="y", alpha=0.25)
        if option_id == 1:
            title = "Annual count of crashes with ≥2 recognized reported vehicle-type codes"
            population = "All police-reported crash rows with dates in full calendar years 2013–2025"
            subtitle = "Proxy only: vehicle-type codes are not an authoritative vehicle count; unknown codes do not qualify."
            ax.set_ylabel("Crash rows")
            ax.set_ylim(0, max(metric_values) * 1.08)
        else:
            title = "Annual share of coded crashes with ≥2 recognized reported vehicle-type codes"
            population = "Crashes with ≥1 recognized vehicle-type code, full calendar years 2013–2025"
            subtitle = "Proxy only; excludes crashes with no recognized code, and vehicle-type codes are not an authoritative vehicle count."
            ax.set_ylabel("Share of denominator (%)")
            ax.set_ylim(0, 100)
        ax.set_title(f"{title}\n{population}", fontsize=12, pad=18)
        fig.text(0.5, 0.925, subtitle, ha="center", va="top", fontsize=9, color="#555555")
        ax.set_xlabel("Crash year")
        fig.tight_layout(rect=(0, 0, 1, 0.88))
        fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
        plt.close(fig)


if __name__ == "__main__":
    main()
