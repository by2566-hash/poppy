from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
VALID_FACTORS = (
    "accelerator defective", "aggressive driving/road rage", "alcohol involvement", "animals action",
    "backing unsafely", "brakes defective", "cell phone (hand-held)", "cell phone (hands-free)",
    "driver inattention/distraction", "driver inexperience", "driverless/runaway vehicle", "drugs (illegal)",
    "eating or drinking", "failure to keep right", "failure to yield right-of-way", "fatigued/drowsy",
    "fell asleep", "following too closely", "glare", "headlights defective", "illness",
    "lane marking improper/inadequate", "listening/using headphones", "lost consciousness", "obstruction/debris",
    "other electronic device", "other lighting defects", "other vehicular", "outside car distraction",
    "oversized vehicle", "passenger distraction", "passing too closely", "passing or lane usage improper",
    "pavement defective", "pavement slippery", "pedestrian/bicyclist/other pedestrian error/confusion",
    "physical disability", "prescription medication", "reaction to other uninvolved vehicle",
    "reaction to uninvolved vehicle", "shoulders defective/improper", "steering failure", "texting",
    "tinted windows", "tire failure/inadequate", "tow hitch defective", "traffic control device improper/non-working",
    "traffic control disregarded", "turning improperly", "unsafe lane changing", "unsafe speed", "unspecified",
    "using on board navigation device", "vehicle vandalism", "view obstructed/limited", "windshield inadequate",
)

con = duckdb.connect()
con.execute(
    "CREATE VIEW crashes AS SELECT crash_date, "
    + ", ".join(f'"{column}"' for column in FACTORS)
    + f" FROM read_parquet('{ROOT / 'data/crashes.parquet'}')"
)

match = " OR ".join(
    f"LOWER(TRIM(COALESCE(\"{column}\", ''))) = 'driver inattention/distraction'"
    for column in FACTORS
)
valid_sql = "(" + ", ".join(repr(value) for value in VALID_FACTORS if value != "unspecified") + ")"
known = " OR ".join(
    f"LOWER(TRIM(COALESCE(\"{column}\", ''))) IN {valid_sql}"
    for column in FACTORS
)

df = con.execute(f"""
    SELECT EXTRACT(year FROM crash_date)::INTEGER AS year,
           COUNT(*)::BIGINT AS total_crashes,
           COUNT(*) FILTER (WHERE {match})::BIGINT AS distraction_attributed_crashes,
           COUNT(*) FILTER (WHERE ({known}))::BIGINT AS crashes_with_known_factor,
           COUNT(*) FILTER (WHERE ({known}) AND ({match}))::BIGINT AS distraction_crashes_with_known_factor
    FROM crashes
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY 1 ORDER BY 1
""").df()

if df["year"].tolist() != list(range(2013, 2026)):
    raise ValueError("Analysis years do not match the final plans (2013–2025).")

df["percent_all_crashes"] = df["distraction_attributed_crashes"] / df["total_crashes"] * 100
df["percent_known_factor_crashes"] = (
    df["distraction_crashes_with_known_factor"] / df["crashes_with_known_factor"] * 100
)

for option_id in (1, 2, 3):
    df.to_csv(OUT / f"values_{option_id}.csv", index=False, float_format="%.6f")

settings = [
    (1, "distraction_attributed_crashes", "NYC police-reported crashes attributed to Driver Inattention/Distraction", "Number of crashes"),
    (2, "percent_all_crashes", "Share of NYC police-reported crashes attributed to Driver Inattention/Distraction", "Crashes with a distraction attribution (%)"),
    (3, "percent_known_factor_crashes", "Share among NYC police-reported crashes with a usable factor attributed to Driver Inattention/Distraction", "Crashes with a distraction attribution (%)"),
]

for option_id, metric_column, chart_title, y_label in settings:
    fig, ax = plt.subplots(figsize=(10, 5.8))
    ax.plot(df["year"], df[metric_column], marker="o", linewidth=2.2, color="#1f5a85")
    ax.set_xticks(df["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.set_ylabel(y_label)
    ax.set_xlabel("Calendar year")
    ax.grid(axis="y", alpha=0.25)
    ax.set_title(f"{chart_title}\n2013–2025, complete calendar years", loc="left", fontsize=14)
    if option_id == 3:
        note = "At least one recognized, non-Unspecified factor required; 697,000 of 2,132,218 crashes excluded. Police-recorded factor, not direct measurement of distraction."
    else:
        note = "Police-recorded contributing factor, not direct measurement of distraction; factor fields often missing or Unspecified."
    fig.text(0.01, 0.015, note, fontsize=8.5, color="#444444")
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

print(df.to_string(index=False))
