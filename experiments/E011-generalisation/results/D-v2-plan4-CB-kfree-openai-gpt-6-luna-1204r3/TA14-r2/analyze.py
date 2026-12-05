from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
DATA = ROOT / "data" / "crashes.parquet"
code_cols = [f"vehicle_type_code{i}" for i in range(1, 6)]
selected = ["crash_date", "number_of_persons_killed", *code_cols]
con = duckdb.connect()
df = con.execute(
    f"SELECT {', '.join(selected)} FROM read_parquet(?)", [str(DATA)]
).df()
df["crash_date"] = pd.to_datetime(df["crash_date"], errors="coerce")
df["year"] = df["crash_date"].dt.year
df = df[df["year"].between(2013, 2025)].copy()

def normalize(value):
    if pd.isna(value):
        return ""
    return " ".join(str(value).strip().upper().split())

codes = df[code_cols].apply(lambda col: col.map(normalize))
truck = codes.apply(lambda col: col.str.contains("TRUCK", regex=False)).any(axis=1)
unknown_tokens = {"UNKNOWN", "UNK", "UNSPECIFIED", "NOT KNOWN", "N/A", "NA", "NULL", "NONE", "OTHER", "0"}
all_nonblank_codes_usable = codes.apply(lambda col: col.eq("") | ~col.isin(unknown_tokens)).all(axis=1)
has_recorded_code = codes.ne("").any(axis=1)
vehicle_class = pd.Series("unknown", index=df.index, dtype="object")
vehicle_class.loc[all_nonblank_codes_usable & has_recorded_code & ~truck] = "non-truck"
vehicle_class.loc[truck] = "truck"
killed = df["number_of_persons_killed"]
known_nonnegative_killed = killed.notna() & (killed >= 0)
fatal = killed.notna() & (killed > 0)
years = list(range(2013, 2026))

# Option 1: count of recorded truck-involved fatal crash rows.
all_crash_rows = df.groupby("year").size().reindex(years, fill_value=0)
fatal_truck = df.loc[truck & fatal].groupby("year").size().reindex(years, fill_value=0)
v1 = pd.DataFrame({
    "year": years,
    "fatal_truck_crash_rows": fatal_truck.to_numpy(dtype=int),
    "all_crash_rows": all_crash_rows.to_numpy(dtype=int),
})
v1.to_csv(OUT / "values_1.csv", index=False)
fig, ax = plt.subplots(figsize=(10, 6))
ax.plot(v1.year, v1.fatal_truck_crash_rows, marker="o", color="#176B87", linewidth=2.4)
ax.set(title="Fatal crashes with a recorded truck code | NYC, 2013–2025",
       xlabel="Crash year", ylabel="Fatal truck-involved crash rows")
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.01, "Fatal = at least 1 person killed; truck = any vehicle code contains 'TRUCK'.\n"
         "Only complete years shown; free-text and blank vehicle codes can miss truck involvement.", fontsize=9)
fig.tight_layout(rect=(0, 0.09, 1, 1))
fig.savefig(OUT / "option_1.png", dpi=180)
plt.close(fig)

# Option 2: fatal-crash share among truck-involved crashes with known killed count.
truck_known = truck & known_nonnegative_killed
denom2 = df.loc[truck_known].groupby("year").size().reindex(years, fill_value=0)
num2 = df.loc[truck & fatal].groupby("year").size().reindex(years, fill_value=0)
v2 = pd.DataFrame({
    "year": years,
    "truck_crash_rows_known_killed_denominator": denom2.to_numpy(dtype=int),
    "fatal_truck_crash_rows_numerator": num2.to_numpy(dtype=int),
})
v2["fatal_share"] = v2.fatal_truck_crash_rows_numerator / v2.truck_crash_rows_known_killed_denominator
v2.to_csv(OUT / "values_2.csv", index=False)
fig, ax = plt.subplots(figsize=(10, 5.7))
ax.plot(v2.year, v2.fatal_share * 100, marker="o", color="#A2472F", linewidth=2.4)
ax.set(title="Fatal-crash share among crashes with a recorded truck code | NYC, 2013–2025",
       xlabel="Crash year", ylabel="Fatal truck-involved crashes (% of truck-involved crashes)")
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=45)
ax.grid(axis="y", alpha=0.25)
fig.text(0.01, 0.01, "Numerator: truck-coded crashes with at least 1 person killed; denominator: truck-coded crashes\n"
         "with known nonnegative killed count. Recorded free-text codes can miss truck involvement.", fontsize=9)
fig.tight_layout(rect=(0, 0.09, 1, 1))
fig.savefig(OUT / "option_2.png", dpi=180)
plt.close(fig)

# Option 3: distribution of fatal crash rows by truck classification, including unknown.
fatal_df = df.loc[fatal].copy()
fatal_df["vehicle_class"] = vehicle_class.loc[fatal_df.index]
counts = fatal_df.groupby(["year", "vehicle_class"]).size().unstack(fill_value=0)
for group in ["truck", "non-truck", "unknown"]:
    if group not in counts:
        counts[group] = 0
counts = counts[["truck", "non-truck", "unknown"]].reindex(years, fill_value=0)
v3 = pd.DataFrame({"year": years})
for group in ["truck", "non-truck", "unknown"]:
    v3[f"{group}_fatal_crash_rows"] = counts[group].to_numpy(dtype=int)
v3["fatal_crash_rows_denominator"] = v3[[f"{g}_fatal_crash_rows" for g in ["truck", "non-truck", "unknown"]]].sum(axis=1)
for group in ["truck", "non-truck", "unknown"]:
    v3[f"{group}_share"] = v3[f"{group}_fatal_crash_rows"] / v3["fatal_crash_rows_denominator"]
v3.to_csv(OUT / "values_3.csv", index=False)
fig, ax = plt.subplots(figsize=(10, 5.7))
bottom = np.zeros(len(v3))
palette = {"truck": "#176B87", "non-truck": "#D6A84F", "unknown": "#888888"}
for group, label in [("truck", "Recorded truck"), ("non-truck", "Recorded non-truck"), ("unknown", "Unknown vehicle classification")]:
    heights = v3[f"{group}_share"].to_numpy() * 100
    ax.bar(v3.year, heights, bottom=bottom, color=palette[group], label=label, width=0.78)
    bottom += heights
ax.set(xlabel="Crash year", ylabel="Share of fatal crash rows")
fig.suptitle("Fatal crash rows by recorded truck involvement | NYC, 2013–2025", y=0.97)
ax.set_xticks(years)
ax.tick_params(axis="x", rotation=45)
ax.set_ylim(0, 100)
ax.grid(axis="y", alpha=0.25)
ax.legend(frameon=False, ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.01))
fig.text(0.01, 0.01, "Fatal = at least 1 person killed; blank vehicle slots may coexist with known types.\n"
         "Unknown vehicle classifications remain in the denominator; free-text codes can miss truck involvement.", fontsize=9)
fig.subplots_adjust(left=0.12, right=0.98, top=0.82, bottom=0.2)
fig.savefig(OUT / "option_3.png", dpi=180)
plt.close(fig)

print("Saved values_1..3.csv and option_1..3.png for complete calendar years 2013-2025.")
