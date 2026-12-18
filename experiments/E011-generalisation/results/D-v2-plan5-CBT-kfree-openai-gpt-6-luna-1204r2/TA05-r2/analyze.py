from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
PARQUET = ROOT / "data" / "crashes.parquet"
OUT = ROOT / "out"
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
SUV_RE = r"(?i)(SUV|SPORT\s*UTILITY)"
CAR_RE = r"(?i)SEDAN"
TYPE_ANY = " OR ".join(
    f"regexp_matches(coalesce(trim(cast({col} AS VARCHAR)), ''), '{SUV_RE}')"
    for col in TYPE_COLS
)
CAR_ANY = " OR ".join(
    f"regexp_matches(coalesce(trim(cast({col} AS VARCHAR)), ''), '{CAR_RE}')"
    for col in TYPE_COLS
)

con = duckdb.connect()
con.execute(f"CREATE VIEW crashes AS SELECT * FROM read_parquet('{PARQUET.as_posix()}')")
base = f"""
WITH classified AS (
    SELECT *, ({TYPE_ANY}) AS has_suv_proxy, ({CAR_ANY}) AS has_sedan
    FROM crashes
    WHERE crash_date >= DATE '2017-01-01' AND crash_date < DATE '2026-01-01'
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_killed IS NOT NULL
), eligible AS (
    SELECT *, CASE
        WHEN has_suv_proxy AND NOT has_sedan THEN 'SUV / station-wagon proxy'
        WHEN has_sedan AND NOT has_suv_proxy THEN 'Sedan proxy'
    END AS vehicle_group
    FROM classified
    WHERE has_suv_proxy <> has_sedan
)
"""

# Option 1: the crash-level share with at least one injured or killed person.
rows1 = con.execute(
    base + """
    SELECT vehicle_group,
           count(*) AS eligible_crashes,
           count(*) FILTER (WHERE number_of_persons_injured > 0 OR number_of_persons_killed > 0)
               AS crashes_with_injury_or_death,
           100.0 * count(*) FILTER (WHERE number_of_persons_injured > 0 OR number_of_persons_killed > 0)
               / count(*) AS measure
    FROM eligible
    GROUP BY vehicle_group
    ORDER BY CASE vehicle_group WHEN 'Sedan proxy' THEN 1 ELSE 2 END
    """
).df()
rows1.to_csv(OUT / "values_1.csv", index=False)

# Option 2: mean whole-crash count of injured plus killed people per crash.
rows2 = con.execute(
    base + """
    SELECT vehicle_group,
           count(*) AS eligible_crashes,
           sum(number_of_persons_injured) AS persons_injured,
           sum(number_of_persons_killed) AS persons_killed,
           sum(number_of_persons_injured + number_of_persons_killed)
               AS persons_injured_or_killed,
           1.0 * sum(number_of_persons_injured + number_of_persons_killed)
               / count(*) AS measure
    FROM eligible
    GROUP BY vehicle_group
    ORDER BY CASE vehicle_group WHEN 'Sedan proxy' THEN 1 ELSE 2 END
    """
).df()
rows2.to_csv(OUT / "values_2.csv", index=False)


def draw(data, id_, metric, unit, note, fmt):
    labels = data["vehicle_group"].tolist()
    values = data["measure"].astype(float).tolist()
    fig, ax = plt.subplots(figsize=(9.2, 4.8))
    y = list(range(len(labels)))
    bars = ax.barh(y, values, color=["#3569a8", "#e07a35"])
    ax.set_yticks(y, labels)
    ax.invert_yaxis()
    ax.set_xlabel(unit)
    ax.set_title(metric, fontsize=13, weight="bold", pad=17)
    ax.text(
        0.0, 1.015,
        "NYC police-reported crashes, 2017–2025; each crash assigned to one exclusive vehicle group",
        transform=ax.transAxes, fontsize=9, color="#444444", va="bottom"
    )
    ax.grid(axis="x", alpha=0.22)
    ax.set_axisbelow(True)
    offset = max(values) * 0.018 if max(values) else 0.02
    for bar, row, value in zip(bars, data.to_dict("records"), values):
        ax.text(value + offset, bar.get_y() + bar.get_height() / 2,
                f"{fmt(value)}  (n={int(row['eligible_crashes']):,})",
                va="center", fontsize=9)
    ax.text(0.0, -0.20, note, transform=ax.transAxes, fontsize=8.2,
            color="#444444", va="top", wrap=True)
    fig.subplots_adjust(left=0.27, right=0.98, top=0.80, bottom=0.28)
    fig.savefig(OUT / f"option_{id_}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


draw(
    rows1,
    1,
    "Crashes with an injury or fatality (%) — SUV/station-wagon proxy vs sedan",
    "Eligible crashes with ≥1 person injured or killed (%)",
    "SUV type labels include station wagons; outcomes belong to the whole crash, not a particular vehicle. Both-type and neither-type crashes are excluded.",
    lambda x: f"{x:.1f}%",
)
draw(
    rows2,
    2,
    "Mean injured and killed people per crash — SUV/station-wagon proxy vs sedan",
    "Mean persons injured + killed per eligible crash",
    "SUV type labels include station wagons; this is a whole-crash mean, not an occupant-specific or exposure-adjusted vehicle risk. Both-type and neither-type crashes are excluded.",
    lambda x: f"{x:.3f}",
)

print("Option 1:")
print(rows1.to_string(index=False))
print("Option 2:")
print(rows2.to_string(index=False))
