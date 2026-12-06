import csv
from pathlib import Path

import duckdb
import matplotlib.pyplot as plt


out = Path("out")
con = duckdb.connect()
rows = con.execute(
    """
    SELECT
      CASE
        WHEN number_of_persons_injured = 0 THEN '0'
        WHEN number_of_persons_injured = 1 THEN '1'
        WHEN number_of_persons_injured = 2 THEN '2'
        ELSE '3+'
      END AS injury_bucket,
      COUNT(*) AS record_count
    FROM read_parquet('data/crashes.parquet')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND number_of_persons_injured IS NOT NULL
      AND number_of_persons_injured >= 0
    GROUP BY 1
    """
).fetchall()
order = {"0": 0, "1": 1, "2": 2, "3+": 3}
counts = sorted(rows, key=lambda row: order[row[0]])
denominator = sum(count for _, count in counts)
assert [bucket for bucket, _ in counts] == ["0", "1", "2", "3+"]

with open(out / "values_1.csv", "w", newline="") as stream:
    writer = csv.writer(stream)
    writer.writerow(["injured_persons_bucket", "crash_records"])
    writer.writerows(counts)

with open(out / "values_2.csv", "w", newline="") as stream:
    writer = csv.writer(stream)
    writer.writerow(["injured_persons_bucket", "crash_records", "eligible_records_denominator", "share_percent"])
    for bucket, count in counts:
        writer.writerow([bucket, count, denominator, count / denominator * 100])

labels = [bucket for bucket, _ in counts]
values = [count for _, count in counts]
limitation = "Police-reported crashes only; 18 records with missing injury counts excluded."

fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(labels, values, color="#3B78A5")
ax.bar_label(bars, labels=[f"{value:,}" for value in values], padding=3)
ax.set_xlabel("Persons injured per crash record")
ax.set_ylabel("Crash records")
ax.set_title("Crash records by persons injured\nNYC police-reported crashes, 2013–2025")
fig.text(0.5, 0.015, limitation, ha="center", fontsize=9)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(out / "option_1.png", dpi=160)
plt.close(fig)

shares = [count / denominator * 100 for count in values]
fig, ax = plt.subplots(figsize=(8, 5))
bars = ax.bar(labels, shares, color="#4C956C")
ax.bar_label(bars, labels=[f"{value:.2f}%" for value in shares], padding=3)
ax.set_xlabel("Persons injured per crash record")
ax.set_ylabel("Share of eligible crash records (%)")
ax.set_title("Share of crash records by persons injured\nNYC police-reported crashes, 2013–2025")
fig.text(0.5, 0.015, limitation, ha="center", fontsize=9)
fig.tight_layout(rect=(0, 0.06, 1, 1))
fig.savefig(out / "option_2.png", dpi=160)
plt.close(fig)

print({"eligible_records": denominator, "counts": counts, "shares_percent": shares})
