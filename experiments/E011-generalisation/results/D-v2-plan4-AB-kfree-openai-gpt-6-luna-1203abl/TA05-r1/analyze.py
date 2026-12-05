import duckdb
import matplotlib.pyplot as plt
import pandas as pd


SOURCE = "./data/crashes.parquet"
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
OUTCOME_COLS = ["number_of_persons_injured", "number_of_persons_killed"]
YEARS = range(2013, 2026)


def vehicle_groups(df):
    types = df[TYPE_COLS].fillna("").apply(lambda col: col.astype(str).str.strip())
    suv = types.apply(
        lambda col: col.str.contains(r"\bsuv\b|sport utility", case=False, regex=True, na=False)
    ).any(axis=1)
    car = types.apply(
        lambda col: col.str.contains(
            r"sedan|coupe|hatchback|passenger vehicle|passenger car",
            case=False,
            regex=True,
            na=False,
        )
    ).any(axis=1)
    return suv, car


def main():
    con = duckdb.connect()
    df = con.execute(
        f"""SELECT crash_date, {', '.join(TYPE_COLS)}, {', '.join(OUTCOME_COLS)}
            FROM read_parquet('{SOURCE}')
            WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'"""
    ).df()
    df["crash_date"] = pd.to_datetime(df["crash_date"])
    df["year"] = df["crash_date"].dt.year
    df = df[df["year"].isin(YEARS)].copy()
    suv, car = vehicle_groups(df)
    df["casualties"] = df[OUTCOME_COLS].sum(axis=1, min_count=2)
    df = df[df[OUTCOME_COLS].notna().all(axis=1)].copy()

    grouped = []
    for label, mask in [("SUV-listed", suv), ("Regular-car-listed", car)]:
        subset = df.loc[mask].copy()
        for year, group in subset.groupby("year", sort=True):
            denominator = len(group)
            injury_or_death_crashes = int((group["casualties"] > 0).sum())
            total_casualties = int(group["casualties"].sum())
            grouped.append(
                {
                    "year": int(year),
                    "vehicle_category": label,
                    "crash_rows": denominator,
                    "crash_rows_with_injury_or_death": injury_or_death_crashes,
                    "injury_or_death_share_pct": 100 * injury_or_death_crashes / denominator,
                    "total_casualties": total_casualties,
                    "mean_casualties_per_crash": total_casualties / denominator,
                }
            )
    values = pd.DataFrame(grouped).sort_values(["year", "vehicle_category"])

    option1 = values[
        ["year", "vehicle_category", "crash_rows", "crash_rows_with_injury_or_death", "injury_or_death_share_pct"]
    ].copy()
    option1.to_csv("./out/values_1.csv", index=False)

    colors = {"SUV-listed": "#d95f02", "Regular-car-listed": "#1b6ca8"}
    fig, ax = plt.subplots(figsize=(11, 6.2))
    for category in ["SUV-listed", "Regular-car-listed"]:
        series = option1[option1["vehicle_category"] == category]
        ax.plot(series["year"], series["injury_or_death_share_pct"], marker="o", linewidth=2.2,
                markersize=4, color=colors[category], label=category)
    ax.set_title("Share of NYC crashes listing an SUV or regular car with any injury or death", fontsize=14, pad=14)
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Crashes with ≥1 injured or killed person (%)")
    ax.set_xticks(list(YEARS))
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False)
    fig.text(0.5, 0.015,
             "2013–2025; crash-level association only—casualties are not linked to a specific vehicle; categories overlap.",
             ha="center", fontsize=9)
    fig.tight_layout(rect=[0, 0.05, 1, 1])
    fig.savefig("./out/option_1.png", dpi=180, bbox_inches="tight")
    plt.close(fig)

    option2 = values[
        ["year", "vehicle_category", "crash_rows", "total_casualties", "mean_casualties_per_crash"]
    ].copy()
    option2.to_csv("./out/values_2.csv", index=False)

    fig, ax = plt.subplots(figsize=(11, 6.2))
    for category in ["SUV-listed", "Regular-car-listed"]:
        series = option2[option2["vehicle_category"] == category]
        ax.plot(series["year"], series["mean_casualties_per_crash"], marker="o", linewidth=2.2,
                markersize=4, color=colors[category], label=category)
    ax.set_title("Mean injured plus killed per NYC crash listing an SUV or regular car", fontsize=14, pad=14)
    ax.set_xlabel("Crash year")
    ax.set_ylabel("Mean people injured + killed per crash")
    ax.set_xticks(list(YEARS))
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", alpha=0.25)
    ax.legend(frameon=False)
    fig.text(0.5, 0.015,
             "2013–2025; crash-level association only—casualties are not linked to a specific vehicle; categories overlap.",
             ha="center", fontsize=9)
    fig.tight_layout(rect=[0, 0.05, 1, 1])
    fig.savefig("./out/option_2.png", dpi=180, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
