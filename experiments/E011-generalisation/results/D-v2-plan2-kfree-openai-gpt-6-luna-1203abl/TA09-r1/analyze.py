from pathlib import Path

import duckdb
import matplotlib.pyplot as plt
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "crashes.parquet"
vehicle_columns = [f"vehicle_type_code{i}" for i in range(1, 6)]
unknown_tokens = {"", "UNKNOWN", "UNK", "UNSPECIFIED", "N/A", "NA", "NULL", "NONE"}

con = duckdb.connect()
fields = ", ".join(["crash_date"] + vehicle_columns)
df = con.execute(f"SELECT {fields} FROM read_parquet(?)", [str(DATA)]).df()
df["year"] = df["crash_date"].dt.year
df = df[df["year"].between(2013, 2025)].copy()

recognized_counts = pd.Series(0, index=df.index, dtype="int64")
for col in vehicle_columns:
    normalized = df[col].astype("string").str.strip().str.upper()
    recognized = df[col].notna() & ~normalized.isin(unknown_tokens)
    recognized_counts += recognized.astype("int64")
df["at_least_two_recorded_vehicle_types"] = recognized_counts >= 2

values = (
    df.groupby("year", as_index=False)
    .agg(
        qualifying_crashes=("at_least_two_recorded_vehicle_types", "sum"),
        total_crashes=("at_least_two_recorded_vehicle_types", "size"),
    )
)
values["year"] = values["year"].astype(int)
values["qualifying_crashes"] = values["qualifying_crashes"].astype(int)
values["total_crashes"] = values["total_crashes"].astype(int)
values["share"] = values["qualifying_crashes"] / values["total_crashes"]
values.to_csv(OUT / "values_1.csv", index=False)
values.to_csv(OUT / "values_2.csv", index=False)

plt.figure(figsize=(10, 5.8))
plt.plot(values["year"], values["share"] * 100, marker="o", linewidth=2, color="#255f85")
plt.xticks(values["year"], rotation=45)
plt.ylabel("Share of crash rows (%)")
plt.xlabel("Calendar year")
plt.title("Share of NYC crash rows with ≥2 recorded vehicle types\n(complete years, 2013–2025)", pad=18)
plt.suptitle("Vehicle-type fields are a proxy and may under-record vehicles; partial endpoint years excluded.",
             y=0.94, fontsize=9, color="#555555")
plt.grid(axis="y", alpha=0.25)
plt.tight_layout(rect=(0, 0, 1, 0.91))
plt.savefig(OUT / "option_1.png", dpi=180, bbox_inches="tight")
plt.close()

plt.figure(figsize=(10, 5.8))
plt.plot(values["year"], values["qualifying_crashes"], marker="o", linewidth=2, color="#9a552e")
plt.xticks(values["year"], rotation=45)
plt.ylabel("Crash rows with ≥2 recorded vehicle types")
plt.xlabel("Calendar year")
plt.title("Annual count of NYC crash rows with ≥2 recorded vehicle types\n(complete years, 2013–2025)", pad=18)
plt.suptitle("Vehicle-type fields are a proxy; counts also vary with total crash volume.",
             y=0.94, fontsize=9, color="#555555")
plt.grid(axis="y", alpha=0.25)
plt.tight_layout(rect=(0, 0, 1, 0.91))
plt.savefig(OUT / "option_2.png", dpi=180, bbox_inches="tight")
plt.close()
