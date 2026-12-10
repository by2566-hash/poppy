from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
UNKNOWN_TOKENS = [
    "", "UNKNOWN", "UNKN", "UNSPECIFIED", "NOT REPORTED", "NOT PROVIDED",
    "N/A", "NA", "NONE", "NULL", ".", "..",
]
VEHICLE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]


def sql_string(value):
    return "'" + value.replace("'", "''") + "'"


def main():
    con = duckdb.connect()
    con.execute("SET threads=4")
    vehicle_usable = []
    vehicle_emergency = []
    for col in VEHICLE_COLUMNS:
        cast = f"upper(trim(cast({col} AS VARCHAR)))"
        vehicle_usable.append(
            f"({col} IS NOT NULL AND {cast} NOT IN ({', '.join(map(sql_string, UNKNOWN_TOKENS))}))"
        )
        vehicle_emergency.append(
            f"regexp_matches(upper(coalesce(cast({col} AS VARCHAR), '')), 'AMB|FIRE|FDNY')"
        )
    any_usable = " OR ".join(vehicle_usable)
    any_emergency = " OR ".join(vehicle_emergency)
    query = f"""
        WITH classified AS (
            SELECT
                CASE WHEN ({any_emergency}) THEN 'Ambulance/fire-department code involved'
                     ELSE 'Other classified crashes' END AS group_name,
                number_of_persons_injured
            FROM read_parquet(?)
            WHERE CAST(crash_date AS DATE) BETWEEN DATE '2013-01-01' AND DATE '2025-12-31'
              AND ({any_emergency} OR ({any_usable}))
        )
        SELECT group_name,
               count(*) AS classified_crashes,
               count(*) FILTER (WHERE number_of_persons_injured IS NULL) AS missing_outcome_rows,
               count(number_of_persons_injured) AS eligible_crashes,
               count(*) FILTER (WHERE number_of_persons_injured > 0) AS crashes_with_injury,
               sum(number_of_persons_injured) AS injured_persons,
               100.0 * count(*) FILTER (WHERE number_of_persons_injured > 0)
                   / nullif(count(number_of_persons_injured), 0) AS injury_crash_percent,
               sum(number_of_persons_injured) * 1.0
                   / nullif(count(number_of_persons_injured), 0) AS mean_injured_per_crash
        FROM classified
        GROUP BY group_name
        ORDER BY CASE group_name WHEN 'Ambulance/fire-department code involved' THEN 1 ELSE 2 END
    """
    df = con.execute(query, [str(DATA)]).fetchdf()
    expected = {"Ambulance/fire-department code involved", "Other classified crashes"}
    if set(df["group_name"]) != expected:
        raise RuntimeError(f"Unexpected comparison groups: {df['group_name'].tolist()}")

    option1 = df[[
        "group_name", "classified_crashes", "missing_outcome_rows", "eligible_crashes",
        "crashes_with_injury", "injury_crash_percent",
    ]].copy()
    option1.to_csv(OUT / "values_1.csv", index=False, float_format="%.6f")
    option2 = df[[
        "group_name", "classified_crashes", "missing_outcome_rows", "eligible_crashes",
        "injured_persons", "mean_injured_per_crash",
    ]].copy()
    option2.to_csv(OUT / "values_2.csv", index=False, float_format="%.6f")

    labels = ["Ambulance/fire-department code involved", "Other classified crashes"]
    colors = ["#d1495b", "#457b9d"]

    fig, ax = plt.subplots(figsize=(9, 5.5))
    vals = [float(df.loc[df.group_name == label, "injury_crash_percent"].iloc[0]) for label in labels]
    bars = ax.bar(["Ambulance/fire-department\ncode involved", "Other classified\ncrashes"], vals, color=colors, width=0.58)
    ax.set_ylabel("Crashes with ≥1 injured person (%)")
    ax.set_title("Percentage of classified NYC crashes with ≥1 injured person\nby ambulance/fire-department vehicle-code involvement, 2013–2025")
    ax.bar_label(bars, labels=[f"{x:.2f}%" for x in vals], padding=4, fontsize=11)
    ax.set_ylim(0, max(vals) * 1.2)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, 0.01, "Limitation: involvement is inferred from vehicle-code text; association does not establish causation or identify who was injured.", fontsize=8.5)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=(9, 5.5))
    vals = [float(df.loc[df.group_name == label, "mean_injured_per_crash"].iloc[0]) for label in labels]
    bars = ax.bar(["Ambulance/fire-department\ncode involved", "Other classified\ncrashes"], vals, color=colors, width=0.58)
    ax.set_ylabel("Mean persons injured per crash")
    ax.set_title("Mean recorded persons injured per classified NYC crash\nby ambulance/fire-department vehicle-code involvement, 2013–2025")
    ax.bar_label(bars, labels=[f"{x:.3f}" for x in vals], padding=4, fontsize=11)
    ax.set_ylim(0, max(vals) * 1.2)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(0.01, 0.01, "Limitation: involvement is inferred from vehicle-code text; association does not establish causation or identify who was injured.", fontsize=8.5)
    fig.tight_layout(rect=(0, 0.06, 1, 1))
    fig.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
