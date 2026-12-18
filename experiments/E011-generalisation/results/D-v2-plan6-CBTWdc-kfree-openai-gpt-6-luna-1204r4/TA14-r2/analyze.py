from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
PARQUET = (ROOT / "data" / "crashes.parquet").as_posix()


def make_chart(frame, y, title, ylabel, subtitle, filename, percent=False):
    fig, ax = plt.subplots(figsize=(11, 6.2))
    ax.plot(frame["year"], frame[y], color="#126782", marker="o", linewidth=2.3, markersize=5)
    ax.set_title(title, loc="left", fontsize=16, weight="bold", pad=30)
    ax.text(0, 1.025, subtitle, transform=ax.transAxes, ha="left", va="bottom", fontsize=9.5, color="#454545")
    ax.set_xlabel("Crash year")
    ax.set_ylabel(ylabel)
    ax.set_xticks(frame["year"])
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.23)
    if percent:
        ax.set_ylim(bottom=0)
    else:
        ax.set_ylim(bottom=0)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(OUT / filename, dpi=180, bbox_inches="tight")
    plt.close(fig)


def main():
    con = duckdb.connect()
    raw = con.execute(f"SELECT crash_date, number_of_persons_killed, vehicle_type_code1, vehicle_type_code2, vehicle_type_code3, vehicle_type_code4, vehicle_type_code5 FROM read_parquet('{PARQUET}')").fetchdf()
    con.close()
    raw["crash_date"] = pd.to_datetime(raw["crash_date"], errors="coerce")
    raw = raw.loc[raw["crash_date"].notna()].copy()
    raw["year"] = raw["crash_date"].dt.year
    type_cols = [f"vehicle_type_code{i}" for i in range(1, 6)]
    truck_masks = [raw[c].astype("string").str.contains("TRUCK", case=False, na=False) for c in type_cols]
    raw["truck_identified"] = pd.concat(truck_masks, axis=1).any(axis=1)
    trucks = raw.loc[raw["truck_identified"]].copy()
    known = trucks.loc[trucks["number_of_persons_killed"].notna()].copy()

    # Option 1: count fatal crashes (one row is one crash).
    known["fatal_crash"] = known["number_of_persons_killed"] > 0
    total_rows = raw.groupby("year").size().rename("all_crash_rows")
    truck_rows = trucks.groupby("year").size().rename("truck_identified_crashes")
    known_rows = known.groupby("year").size().rename("known_killed_count_rows")
    fatal_crashes = known.loc[known["fatal_crash"]].groupby("year").size().rename("fatal_truck_crashes")
    counts = pd.concat([total_rows, truck_rows, known_rows, fatal_crashes], axis=1).fillna(0).astype(int).reset_index(names="year")
    counts.to_csv(OUT / "values_1.csv", index=False)
    make_chart(
        counts,
        "fatal_truck_crashes",
        "Fatal crashes with a recorded truck in New York City",
        "Fatal crash rows",
        "One crash per row; fatal means ≥1 person killed; truck means a literal TRUCK match in any vehicle-type field. Partial 2012/2026; truck-type coding shifts sharply in 2016.",
        "option_1.png",
    )

    # Option 2: conditional fatal-crash share among identified truck crashes with a known killed count.
    denominator = known.groupby("year").size().rename("truck_crash_denominator")
    fatal = known.loc[known["fatal_crash"]].groupby("year").size().rename("fatal_truck_crashes")
    share = pd.concat([denominator, fatal], axis=1).fillna(0).astype(int)
    share["fatal_share_pct"] = share["fatal_truck_crashes"] / share["truck_crash_denominator"] * 100
    share = share.reset_index()
    share.to_csv(OUT / "values_2.csv", index=False)
    make_chart(
        share,
        "fatal_share_pct",
        "Fatal-crash share among identified truck crashes in New York City",
        "Share of crashes with ≥1 person killed (%)",
        "Denominator: identified truck crashes with a known killed count; truck is a literal TRUCK match. Partial 2012/2026; vehicle coding changes sharply around 2016.",
        "option_2.png",
        percent=True,
    )

    # Option 3: total people killed in identified truck crashes, omitting unknown killed counts.
    deaths = known.groupby("year")["number_of_persons_killed"].sum(min_count=1).rename("persons_killed_sum")
    deaths_frame = pd.concat([truck_rows, known_rows, deaths], axis=1).reset_index(names="year")
    deaths_frame["missing_killed_count_rows"] = deaths_frame["truck_identified_crashes"] - deaths_frame["known_killed_count_rows"]
    deaths_frame.to_csv(OUT / "values_3.csv", index=False)
    make_chart(
        deaths_frame,
        "persons_killed_sum",
        "People killed in crashes with a recorded truck in New York City",
        "People killed (sum of crash counts)",
        "Sum of number_of_persons_killed in truck-identified crashes with a recorded value. Partial 2012/2026; truck coding shifts in 2016 and 2026 killed counts are often missing.",
        "option_3.png",
    )

    for idx, frame, fields in (
        (1, counts, ["fatal_truck_crashes", "truck_identified_crashes"]),
        (2, share, ["fatal_share_pct", "truck_crash_denominator", "fatal_truck_crashes"]),
        (3, deaths_frame, ["persons_killed_sum", "known_killed_count_rows", "missing_killed_count_rows"]),
    ):
        print(f"OPTION {idx}")
        print(frame[["year", *fields]].to_string(index=False))


if __name__ == "__main__":
    main()
