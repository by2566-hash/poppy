import duckdb
import matplotlib.pyplot as plt
import pandas as pd


con = duckdb.connect()
data = con.execute(
    """
    SELECT month(crash_date) AS month_number,
           strftime(crash_date, '%B') AS calendar_month,
           count(*) AS crash_records,
           avg(number_of_persons_injured) AS mean_persons_injured_per_crash
    FROM read_parquet('./data/crashes.parquet')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND number_of_persons_injured IS NOT NULL
    GROUP BY month_number, calendar_month
    ORDER BY month_number
    """
).df()

data.to_csv('./out/values_1.csv', index=False, float_format='%.6f')

fig, ax = plt.subplots(figsize=(11, 6.2))
ax.plot(
    data['calendar_month'],
    data['mean_persons_injured_per_crash'],
    color='#236b8e',
    marker='o',
    linewidth=2.4,
    markersize=6,
)
ax.set_title(
    'Mean persons injured per crash — NYC police-reported crashes, 2013–2025',
    fontsize=14,
    weight='bold',
    pad=28,
)
ax.text(
    0.5,
    1.015,
    'Each calendar month pools all years; records with missing injury counts are excluded (18 rows).',
    transform=ax.transAxes,
    ha='center',
    va='bottom',
    fontsize=9,
    color='#555555',
)
ax.set_xlabel('Calendar month (pooled across 2013–2025)')
ax.set_ylabel('Mean persons injured per crash record')
ax.grid(axis='y', color='#d9e1e5', linewidth=0.8)
ax.spines[['top', 'right']].set_visible(False)
fig.text(
    0.5,
    0.015,
    'Limitation: measures police-reported crashes with nonmissing injury counts, not all crashes or all people.',
    ha='center',
    fontsize=8.5,
    color='#555555',
)
fig.tight_layout(rect=(0, 0.045, 1, 0.94))
fig.savefig('./out/option_1.png', dpi=180, bbox_inches='tight')
