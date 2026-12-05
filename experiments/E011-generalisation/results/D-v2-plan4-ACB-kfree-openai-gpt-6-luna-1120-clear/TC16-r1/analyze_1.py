import csv
import duckdb
import matplotlib.pyplot as plt

PARQUET = "data/crashes.parquet"
con = duckdb.connect()
result = con.execute(
    """
    SELECT trim(CAST(zip_code AS VARCHAR)) AS zip_code,
           count(*) AS injured_crash_rows
    FROM read_parquet(?)
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND number_of_persons_injured >= 1
      AND zip_code IS NOT NULL
      AND trim(CAST(zip_code AS VARCHAR)) <> ''
    GROUP BY 1
    ORDER BY injured_crash_rows DESC, zip_code ASC
    LIMIT 10
    """,
    [PARQUET],
).fetchall()

with open("out/values_1.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["zip_code", "injured_crash_rows"])
    writer.writerows(result)

# Plot the top-ranked entry first while preserving the specified ranking order.
labels = [row[0] for row in result]
counts = [row[1] for row in result]
fig, ax = plt.subplots(figsize=(10, 6.5))
bars = ax.barh(labels[::-1], counts[::-1], color="#3274a1")
ax.set_xlabel("Crashes with at least one person injured (row count)")
ax.set_ylabel("Recorded ZIP code")
fig.suptitle("Top 10 ZIP codes by injured-crash count | NYC police-reported, 2013–2025", y=0.985, fontsize=14)
fig.text(
    0.5,
    0.94,
    "Counts, not rates; excludes blank ZIPs and missing injury counts; unusual recorded ZIPs retained.",
    ha="center",
    fontsize=9,
)
ax.bar_label(bars, fmt="{:,.0f}", padding=4, fontsize=9)
ax.grid(axis="x", alpha=0.22)
ax.set_axisbelow(True)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout(rect=[0, 0, 1, 0.90])
fig.savefig("out/option_1.png", dpi=180, bbox_inches="tight")
plt.close(fig)

print(f"Wrote top {len(result)} ZIP groups to out/values_1.csv and out/option_1.png")
for zip_code, count in result:
    print(f"{zip_code}: {count}")
