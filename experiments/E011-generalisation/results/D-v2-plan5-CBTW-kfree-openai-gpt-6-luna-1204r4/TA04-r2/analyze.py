from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
FACTOR_COLUMNS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
TARGET = "Driver Inattention/Distraction"
FACTOR_MATCH = " OR ".join(f'"{column}" = ?' for column in FACTOR_COLUMNS)

con = duckdb.connect()
projection = ", ".join(['crash_date', *[f'"{c}"' for c in FACTOR_COLUMNS], "number_of_persons_injured"])
con.execute(
    f"CREATE VIEW crashes AS SELECT {projection} FROM read_parquet('{PARQUET.as_posix()}')"
)

query = f"""
SELECT
    year(crash_date)::INTEGER AS year,
    count(*)::BIGINT AS all_crash_rows,
    count(*) FILTER (WHERE {FACTOR_MATCH})::BIGINT AS distraction_recorded_crashes,
    count(number_of_persons_injured) FILTER (
        WHERE ({FACTOR_MATCH}) AND number_of_persons_injured IS NOT NULL
    )::BIGINT AS injury_observed_distraction_crashes,
    sum(number_of_persons_injured) FILTER (
        WHERE ({FACTOR_MATCH}) AND number_of_persons_injured IS NOT NULL
    )::BIGINT AS persons_injured_in_distraction_crashes
FROM crashes
WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
GROUP BY year
ORDER BY year
"""
params = [TARGET] * 15
data = con.execute(query, params).df()
con.close()

data["distraction_share"] = data["distraction_recorded_crashes"] / data["all_crash_rows"]
data["injured_persons_per_crash"] = (
    data["persons_injured_in_distraction_crashes"] / data["injury_observed_distraction_crashes"]
)

for plan_id in (1, 2, 3):
    if plan_id == 1:
        values = data[["year", "distraction_recorded_crashes", "all_crash_rows"]].rename(
            columns={"distraction_recorded_crashes": "distraction_crash_rows", "all_crash_rows": "annual_crash_rows_context"}
        )
        values.to_csv(OUT / "values_1.csv", index=False)
        fig, ax = plt.subplots(figsize=(10.5, 5.8))
        ax.bar(values["year"], values["distraction_crash_rows"], color="#167D9A", width=0.72)
        ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}"))
        ax.set_ylabel("Crash rows")
        ax.set_xlabel("Crash year")
        ax.set_title("Annual crashes with distraction recorded in NYC", loc="left", fontsize=15, weight="bold", pad=30)
        ax.text(0, 1.015, "Exact ‘Driver Inattention/Distraction’ label in any of five contributing-factor fields · full years 2013–2025",
                transform=ax.transAxes, fontsize=9, color="#444444", va="bottom")
        ax.text(0, -0.20, "Police-reported crashes only; missing/unknown factors are not evidence that distraction was absent. Factor recording changed over time.",
                transform=ax.transAxes, fontsize=8.5, color="#555555", va="top")
        ax.set_xticks(values["year"])
        ax.tick_params(axis="x", rotation=0)
        ax.grid(axis="y", alpha=0.2)
        ax.spines[["top", "right"]].set_visible(False)
        fig.subplots_adjust(left=0.12, right=0.98, top=0.82, bottom=0.22)
        fig.savefig(OUT / "option_1.png", dpi=180, facecolor="white")
        plt.close(fig)

    elif plan_id == 2:
        values = data[["year", "distraction_recorded_crashes", "all_crash_rows", "distraction_share"]].rename(
            columns={"distraction_recorded_crashes": "numerator_distraction_crashes", "all_crash_rows": "denominator_all_crashes", "distraction_share": "share"}
        )
        values.to_csv(OUT / "values_2.csv", index=False)
        fig, ax = plt.subplots(figsize=(10.5, 5.8))
        ax.plot(values["year"], values["share"] * 100, color="#167D9A", marker="o", linewidth=2.4, markersize=5.5)
        ax.yaxis.set_major_formatter(mtick.PercentFormatter(xmax=100, decimals=0))
        ax.set_ylabel("Share of all crash rows")
        ax.set_xlabel("Crash year")
        ax.set_title("Share of NYC crashes with distraction recorded", loc="left", fontsize=15, weight="bold", pad=30)
        ax.text(0, 1.015, "Crashes with exact ‘Driver Inattention/Distraction’ label ÷ all police-reported crash rows · full years 2013–2025",
                transform=ax.transAxes, fontsize=9, color="#444444", va="bottom")
        ax.text(0, -0.20, "Missing/unknown factor rows remain in the denominator; changing factor recording can shift the share independently of behavior.",
                transform=ax.transAxes, fontsize=8.5, color="#555555", va="top")
        ax.set_xticks(values["year"])
        ax.grid(axis="y", alpha=0.2)
        ax.spines[["top", "right"]].set_visible(False)
        fig.subplots_adjust(left=0.12, right=0.98, top=0.82, bottom=0.22)
        fig.savefig(OUT / "option_2.png", dpi=180, facecolor="white")
        plt.close(fig)

    else:
        values = data[["year", "persons_injured_in_distraction_crashes", "injury_observed_distraction_crashes", "injured_persons_per_crash"]].rename(
            columns={"persons_injured_in_distraction_crashes": "injured_persons", "injury_observed_distraction_crashes": "denominator_crashes_with_observed_injury_count", "injured_persons_per_crash": "injured_persons_per_crash"}
        )
        values.to_csv(OUT / "values_3.csv", index=False)
        fig, ax = plt.subplots(figsize=(10.5, 5.8))
        ax.plot(values["year"], values["injured_persons_per_crash"], color="#B35A36", marker="o", linewidth=2.4, markersize=5.5)
        ax.set_ylabel("Injured persons per crash")
        ax.set_xlabel("Crash year")
        ax.set_title("Injury burden in NYC crashes with distraction recorded", loc="left", fontsize=15, weight="bold", pad=30)
        ax.text(0, 1.015, "Reported persons injured ÷ distraction-recorded crashes with a nonmissing injury count · full years 2013–2025",
                transform=ax.transAxes, fontsize=9, color="#444444", va="bottom")
        ax.text(0, -0.20, "Not injury risk per trip or mile; crashes qualify by the exact factor label, whose recording changed over time.",
                transform=ax.transAxes, fontsize=8.5, color="#555555", va="top")
        ax.set_xticks(values["year"])
        ax.grid(axis="y", alpha=0.2)
        ax.spines[["top", "right"]].set_visible(False)
        fig.subplots_adjust(left=0.12, right=0.98, top=0.82, bottom=0.22)
        fig.savefig(OUT / "option_3.png", dpi=180, facecolor="white")
        plt.close(fig)
