import json
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
FACTORS = [f"contributing_factor_vehicle_{i}" for i in range(1, 6)]
PLACEHOLDERS = {"", "unknown", "unspecified", "unidentified", "not reported", "not known", "n/a", "na", "none", "null", "missing"}

con = duckdb.connect()
path = str(DATA).replace("'", "''")
factors = ", ".join(FACTORS)
df = con.execute(
    f"""
    SELECT year(crash_date) AS year, number_of_persons_injured, {factors}
    FROM read_parquet('{path}')
    WHERE crash_date >= DATE '2017-01-01' AND crash_date < DATE '2026-01-01'
    """
).df()
con.close()

factor_frame = df[FACTORS].astype("string")
normalized = factor_frame.apply(lambda col: col.str.strip().str.casefold())
speed = normalized.eq("unsafe speed").fillna(False).any(axis=1)
usable = (~normalized.isna() & ~normalized.isin(PLACEHOLDERS)).any(axis=1)
df["speed"] = speed
df["usable"] = usable
df["year"] = df["year"].astype(int)

plans = {i: json.loads((OUT / f"plan_{i}.json").read_text()) for i in (1, 2, 3)}

for option_id, plan in plans.items():
    rows = []
    for year in range(2017, 2026):
        current = df[df.year == year]
        if option_id == 1:
            value = int(current.speed.sum())
            rows.append({"year": year, "unsafe_speed_crash_rows": value})
        elif option_id == 2:
            denom = int(current.usable.sum())
            numer = int((current.speed & current.usable).sum())
            rows.append({
                "year": year,
                "unsafe_speed_crash_rows": numer,
                "crashes_with_any_usable_factor": denom,
                "share_percent": numer / denom * 100 if denom else None,
            })
        else:
            selected = current[current.speed]
            rows.append({
                "year": year,
                "persons_injured_in_unsafe_speed_factor_crashes": int(selected.number_of_persons_injured.sum()),
                "unsafe_speed_factor_crash_rows": len(selected),
            })

    values = pd.DataFrame(rows)
    values.to_csv(OUT / f"values_{option_id}.csv", index=False)

    fig, ax = plt.subplots(figsize=(10.8, 6.4))
    if option_id == 1:
        ycol = "unsafe_speed_crash_rows"
        ax.bar(values.year, values[ycol], color="#2463a6", width=0.72)
        ax.set_ylabel("Crash rows")
        title = "Annual NYC crashes with an Unsafe Speed factor (2017–2025)"
    elif option_id == 2:
        ycol = "share_percent"
        ax.plot(values.year, values[ycol], marker="o", linewidth=2.5, color="#b64a36")
        ax.set_ylabel("Share of crashes with usable factor data (%)")
        ax.set_ylim(bottom=0)
        title = "Unsafe Speed share among crashes with usable factor data (2017–2025)"
    else:
        ycol = "persons_injured_in_unsafe_speed_factor_crashes"
        ax.bar(values.year, values[ycol], color="#3c8154", width=0.72)
        ax.set_ylabel("Reported persons injured")
        title = "People injured in NYC crashes listing Unsafe Speed (2017–2025)"

    ax.set_title(title, fontsize=14, pad=16)
    ax.set_xlabel("Crash year")
    ax.set_xticks(values.year)
    ax.grid(axis="y", alpha=0.25)
    ax.spines[["top", "right"]].set_visible(False)
    if option_id == 1:
        foot = "2013–2016 excluded: Unsafe Speed factor recording changes sharply; 2026 is partial. Many crashes have no usable factor entry."
    elif option_id == 2:
        foot = "2013–2016 excluded: factor recording changes sharply; 2026 is partial. Annual denominator is crashes with at least one usable factor entry."
    else:
        foot = "2013–2016 excluded: factor recording changes sharply; 2026 is partial. Injuries are all persons hurt in these crashes, not injuries attributed to speeding."
    fig.text(0.09, 0.025, foot, ha="left", va="bottom", fontsize=8.5, color="#444444", wrap=True)
    fig.tight_layout(rect=(0, 0.07, 1, 1))
    fig.savefig(OUT / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
    plt.close(fig)
