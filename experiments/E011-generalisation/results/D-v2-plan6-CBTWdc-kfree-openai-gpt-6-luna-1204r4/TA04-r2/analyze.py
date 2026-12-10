import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "out"
FACTOR_COLS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
DISTRACTION_CODES = {
    "driver inattention/distraction",
    "cell phone (hand-held)",
    "cell phone (hands-free)",
    "texting",
    "other electronic device",
    "listening/using headphones",
    "outside car distraction",
    "passenger distraction",
    "eating or drinking",
    "using on board navigation device",
}
YEARS = list(range(2013, 2026))

con = duckdb.connect()
path = str(ROOT / "data" / "crashes.parquet").replace("'", "''")
df = con.execute(
    "SELECT crash_date, " + ", ".join(FACTOR_COLS) + f" FROM read_parquet('{path}')"
).df()
df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
df["year"] = df["crash_date"].dt.year
df = df[df["year"].isin(YEARS)].copy()

distraction = pd.Series(False, index=df.index)
for col in FACTOR_COLS:
    values = df[col].astype("string").str.strip().str.casefold()
    distraction |= values.isin(DISTRACTION_CODES)
df["distraction_coded"] = distraction

rows = []
for year in YEARS:
    yr = df[df["year"] == year]
    all_rows = len(yr)
    coded = int(yr["distraction_coded"].sum())
    rows.append({
        "year": year,
        "total_crash_rows": all_rows,
        "distraction_coded_crash_rows": coded,
        "share_distraction_coded_percent": coded / all_rows * 100,
    })
values = pd.DataFrame(rows)

for option_id in (1, 2):
    plan = json.loads((OUT / f"plan_{option_id}.json").read_text())
    values.to_csv(OUT / f"values_{option_id}.csv", index=False)
    fig, ax = plt.subplots(figsize=(10.8, 6.2))
    if option_id == 1:
        y = values["distraction_coded_crash_rows"]
        ax.plot(values["year"], y, color="#a63d40", marker="o", linewidth=2.5, markersize=5)
        ax.set_ylabel("Crash rows coded with distraction-related factor")
        ax.set_title("Annual count of NYC crashes coded with distraction-related factors\nPolice-reported crashes, complete calendar years 2013–2025", fontsize=14, pad=16)
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x:,.0f}"))
    else:
        y = values["share_distraction_coded_percent"]
        ax.plot(values["year"], y, color="#386641", marker="o", linewidth=2.5, markersize=5)
        ax.set_ylabel("Share of all crash rows (%)")
        ax.set_title("Share of NYC crashes coded with distraction-related factors\nAll police-reported crashes, complete calendar years 2013–2025", fontsize=14, pad=16)
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x:.1f}%"))
    ax.set_xlabel("Crash year")
    ax.set_xticks(YEARS)
    ax.tick_params(axis="x", rotation=45)
    ax.grid(axis="y", color="#d8d8d8", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.text(
        0.5,
        0.015,
        "Limitation: factor codes reflect police reporting, not actual distraction prevalence or proof of cause; factor 1 is missing/Unspecified much more often in earlier years.",
        ha="center",
        fontsize=8.5,
        wrap=True,
    )
    fig.tight_layout(rect=(0.02, 0.06, 0.99, 0.98))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
