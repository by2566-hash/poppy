from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
PARQUET = ROOT / "data" / "crashes.parquet"
CODE_COLUMNS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOME_COLUMNS = ["number_of_persons_injured", "number_of_persons_killed"]
YEARS = range(2013, 2026)
CLASSES = ["Taxi", "Private-car proxy"]


def matches(value, kind):
    if pd.isna(value):
        return False
    text = str(value).strip().upper()
    if text in {"", "UNKNOWN", "UNK", "NOT KNOWN", "NOT STATED", "NOT REPORTED", "NOT PROVIDED", "UNSPECIFIED", "UNDETERMINED", "UNABLE TO DETERMINE", "N/A", "NA", "NONE", "NULL", "-", "0"}:
        return False
    if kind == "Taxi":
        return "TAXI" in text
    return "TAXI" not in text and any(token in text for token in ("SEDAN", "PASSENGER VEHICLE", "SPORT UTILITY VEHICLE"))


def main():
    OUT.mkdir(exist_ok=True)
    cols = ["crash_date", *CODE_COLUMNS, *OUTCOME_COLUMNS]
    select = ", ".join(f'"{c}"' for c in cols)
    df = duckdb.sql(
        f"SELECT {select} FROM read_parquet(?) "
        "WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'",
        params=[str(PARQUET)],
    ).df()
    df["year"] = pd.to_datetime(df["crash_date"]).dt.year
    df["both_outcomes_present"] = df[OUTCOME_COLUMNS].notna().all(axis=1)
    results = {1: [], 2: []}

    for kind in CLASSES:
        matches_any = df[CODE_COLUMNS].apply(lambda c: c.map(lambda v: matches(v, kind))).any(axis=1)
        population = df.loc[matches_any & df.both_outcomes_present].copy()
        for year in YEARS:
            year_rows = population[population.year == year]
            denominator = len(year_rows)
            injured = year_rows.number_of_persons_injured.fillna(0).sum()
            killed = year_rows.number_of_persons_killed.fillna(0).sum()
            injury_or_death_crashes = int(
                ((year_rows.number_of_persons_injured > 0) | (year_rows.number_of_persons_killed > 0)).sum()
            )
            results[1].append({
                "year": year,
                "vehicle_class": kind,
                "eligible_crash_records": denominator,
                "records_with_injury_or_death": injury_or_death_crashes,
                "share_with_injury_or_death_pct": injury_or_death_crashes / denominator * 100 if denominator else None,
            })
            results[2].append({
                "year": year,
                "vehicle_class": kind,
                "eligible_crash_records": denominator,
                "persons_injured": int(injured),
                "persons_killed": int(killed),
                "persons_injured_or_killed": int(injured + killed),
                "persons_injured_or_killed_per_100_crashes": (injured + killed) / denominator * 100 if denominator else None,
            })

    labels = {
        1: {
            "value_col": "share_with_injury_or_death_pct",
            "ylabel": "Crash records with ≥1 person injured or killed (%)",
            "title": "Share of police-reported crash records with any injury or death",
        },
        2: {
            "value_col": "persons_injured_or_killed_per_100_crashes",
            "ylabel": "People injured or killed per 100 crash records",
            "title": "People injured or killed per 100 police-reported crash records",
        },
    }
    for option_id in (1, 2):
        values = pd.DataFrame(results[option_id])
        values.to_csv(OUT / f"values_{option_id}.csv", index=False)
        fig, ax = plt.subplots(figsize=(11, 6.2))
        for kind in CLASSES:
            series = values[values.vehicle_class == kind]
            ax.plot(series.year, series[labels[option_id]["value_col"]], marker="o", linewidth=2.1, label=kind)
        ax.set_title(labels[option_id]["title"] + "\nNYC crashes listing a taxi or private-car proxy, 2013–2025", fontsize=13, pad=14)
        ax.text(
            0.5, 1.01,
            "Not a per-trip comparison; vehicle-type labels shift around 2016 and 2019–2020 crash counts fall sharply.",
            transform=ax.transAxes, ha="center", va="bottom", fontsize=9,
        )
        ax.set_xlabel("Calendar year")
        ax.set_ylabel(labels[option_id]["ylabel"])
        ax.set_xticks(list(YEARS))
        ax.tick_params(axis="x", rotation=45)
        ax.grid(axis="y", alpha=0.25)
        ax.legend(title="Vehicle type listed in crash record")
        fig.tight_layout(rect=(0, 0, 1, 0.95))
        fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
        plt.close(fig)

    print(pd.DataFrame(results[1]).to_string(index=False))
    print("\n", pd.DataFrame(results[2]).to_string(index=False))


if __name__ == "__main__":
    main()
