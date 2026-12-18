from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
TYPE_COLS = [f"vehicle_type_code{i}" for i in range(1, 6)]
YEARS = list(range(2013, 2026))
df = duckdb.connect().execute(
    "SELECT crash_date, vehicle_type_code1, vehicle_type_code2, vehicle_type_code3, "
    "vehicle_type_code4, vehicle_type_code5, number_of_persons_killed "
    "FROM read_parquet(?) WHERE crash_date >= DATE '2013-01-01' "
    "AND crash_date < DATE '2026-01-01'",
    [str(ROOT / "data" / "crashes.parquet")],
).fetchdf()
df["year"] = df["crash_date"].dt.year

def normalized(series):
    return series.astype("string").str.strip().str.casefold()

groups = {"Taxi": pd.Series(False, index=df.index), "Sedan": pd.Series(False, index=df.index)}
for col in TYPE_COLS:
    values = normalized(df[col])
    groups["Taxi"] |= values.eq("taxi").fillna(False)
    groups["Sedan"] |= values.eq("sedan").fillna(False)

records = []
for group, mask in groups.items():
    cohort = df.loc[mask & df["number_of_persons_killed"].notna()]
    for year in YEARS:
        annual = cohort[cohort["year"] == year]
        if len(annual):
            fatal_rows = int((annual["number_of_persons_killed"] > 0).sum())
            records.append({
                "year": year,
                "group": group,
                "fatal_crash_rows": fatal_rows,
                "crash_rows": len(annual),
                "fatal_crash_share_percent": 100 * fatal_rows / len(annual),
            })

values = pd.DataFrame(records).sort_values(["group", "year"])
values.to_csv(OUT / "values_3.csv", index=False)
fig, ax = plt.subplots(figsize=(11.5, 6.3))
styles = {"Taxi": "o-", "Sedan": "s-"}
colors = {"Taxi": "#0072B2", "Sedan": "#D55E00"}
for group in ("Taxi", "Sedan"):
    line = values[values["group"] == group]
    ax.plot(line["year"], line["fatal_crash_share_percent"], styles[group], color=colors[group],
            linewidth=2, markersize=5, label=f"{group}-coded crashes")
ax.set_title("Share of Taxi- and Sedan-coded crash rows with ≥1 reported death, NYC, 2013–2025",
             loc="left", fontsize=14, fontweight="bold", pad=27)
ax.text(0, 1.015, "Exact normalized code match in any of five vehicle slots; annual values use rows with nonmissing death totals.",
        transform=ax.transAxes, fontsize=9, color="#444444", va="bottom")
ax.set_xlabel("Crash year")
ax.set_ylabel("Crash rows with ≥1 reported death (%)")
ax.set_ylim(0, 0.25)
ax.set_xticks(YEARS)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", color="#dddddd", linewidth=0.8)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, loc="best")
fig.text(0.01, 0.015,
         "Crash-level outcome, not per-trip risk; death totals are not attributable to the coded vehicle. Exact codes do not verify taxi trips or private-car use; groups overlap and Sedan-coded coverage changes sharply in 2016–2017.",
         fontsize=8.5, color="#444444", wrap=True)
fig.tight_layout(rect=(0, 0.06, 1, 0.96))
fig.savefig(OUT / "option_3.png", dpi=180, bbox_inches="tight")
plt.close(fig)
