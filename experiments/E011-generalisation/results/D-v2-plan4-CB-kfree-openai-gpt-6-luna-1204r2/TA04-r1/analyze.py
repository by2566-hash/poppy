from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
FACTOR_COLUMNS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
MISSING_TOKENS = {
    "", "unknown", "unspecified", "not known", "not stated", "not reported",
    "not applicable", "n/a", "na", "none", "no data", "null", "nan",
}
DISTRACTION_PATTERN = r"inattention|distraction|cell[\s-]*phone|texting|on[\s-]*board\s+navigation"


def is_known(series):
    normalized = series.fillna("").astype(str).str.strip().str.casefold()
    return ~normalized.isin(MISSING_TOKENS)


def main():
    OUT.mkdir(exist_ok=True)
    columns = ", ".join(f'"{column}"' for column in ["crash_date", *FACTOR_COLUMNS])
    source = (ROOT / "data/crashes.parquet").as_posix()
    df = duckdb.sql(f"SELECT {columns} FROM read_parquet('{source}')").df()
    df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
    df = df.loc[df["crash_date"].dt.year.between(2013, 2025)].copy()
    df["year"] = df["crash_date"].dt.year

    factor_text = df[FACTOR_COLUMNS].fillna("").astype(str)
    distraction = factor_text.apply(
        lambda column: column.str.contains(DISTRACTION_PATTERN, case=False, regex=True)
    ).any(axis=1)
    known = pd.DataFrame(
        {column: is_known(df[column]) for column in FACTOR_COLUMNS}, index=df.index
    ).any(axis=1)

    records = []
    for year, rows in df.groupby("year", sort=True):
        in_year = rows.index
        total_crashes = int(len(rows))
        coded_count = int(distraction.loc[in_year].sum())
        known_count = int(known.loc[in_year].sum())
        known_distraction_count = int((distraction.loc[in_year] & known.loc[in_year]).sum())
        records.append(
            {
                "year": int(year),
                "all_crash_rows": total_crashes,
                "crashes_with_known_factor_code": known_count,
                "crashes_with_distraction_related_code": coded_count,
                "eligible_crashes_with_distraction_related_code": known_distraction_count,
                "share_of_eligible_crashes_pct": 100 * known_distraction_count / known_count,
            }
        )

    values = pd.DataFrame(records)
    values.to_csv(OUT / "values_1.csv", index=False)
    values.to_csv(OUT / "values_2.csv", index=False)

    plt.figure(figsize=(11, 6.2))
    plt.plot(values["year"], values["crashes_with_distraction_related_code"], marker="o", linewidth=2.2, color="#245b8f")
    plt.xticks(values["year"], rotation=45)
    plt.ylabel("Crash rows")
    plt.xlabel("Crash year")
    plt.grid(axis="y", alpha=0.25)
    plt.title("Annual count of NYC crashes police-coded with distraction-related factors\nAll police-reported crash rows, 2013–2025", pad=22)
    plt.figtext(0.5, 0.015, "Proxy based on contributing-factor text; crashes without a matching code remain in the population but are not counted as distracted.", ha="center", fontsize=9)
    plt.tight_layout(rect=(0, 0.05, 1, 0.91))
    plt.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
    plt.close()

    plt.figure(figsize=(11, 6.2))
    plt.plot(values["year"], values["share_of_eligible_crashes_pct"], marker="o", linewidth=2.2, color="#a34e26")
    plt.xticks(values["year"], rotation=45)
    plt.ylabel("Share of eligible crash rows (%)")
    plt.xlabel("Crash year")
    plt.grid(axis="y", alpha=0.25)
    plt.title("Annual share of eligible NYC crashes police-coded with distraction-related factors\nCrashes with at least one known contributing-factor code, 2013–2025", pad=22)
    plt.figtext(0.5, 0.015, "Police-coded proxy; crashes without any known factor code are excluded, and coding availability can affect the share.", ha="center", fontsize=9)
    plt.tight_layout(rect=(0, 0.05, 1, 0.91))
    plt.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
    plt.close()


if __name__ == "__main__":
    main()
