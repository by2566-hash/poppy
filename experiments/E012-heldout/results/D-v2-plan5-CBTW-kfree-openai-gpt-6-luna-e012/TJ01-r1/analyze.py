import duckdb
import matplotlib.pyplot as plt
import pandas as pd

SOURCE = 'data/crashes.parquet'

con = duckdb.connect()
annual = con.execute("""
    SELECT
      year(crash_date) AS year,
      count(*) AS crash_rows,
      sum(number_of_pedestrians_killed) AS pedestrian_deaths,
      sum(number_of_pedestrians_injured) AS pedestrian_injuries
    FROM read_parquet('data/crashes.parquet')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
    GROUP BY 1
    ORDER BY 1
""").df()
con.close()

annual['pedestrian_casualties'] = annual['pedestrian_deaths'] + annual['pedestrian_injuries']
annual['fatal_share_percent'] = (
    annual['pedestrian_deaths'] / annual['pedestrian_casualties'] * 100
)

annual[['year', 'crash_rows', 'pedestrian_deaths']].to_csv('out/values_1.csv', index=False)
fig, ax = plt.subplots(figsize=(10, 5.7))
ax.plot(annual['year'], annual['pedestrian_deaths'], marker='o', color='#a3312f', linewidth=2.5)
ax.set_title('Pedestrian deaths recorded in NYC crashes, 2013–2025', loc='left', weight='bold', pad=26)
ax.text(0, 1.025, 'Annual sum across reported crash rows; this does not compare pedestrian ages.', transform=ax.transAxes, fontsize=9, color='#444444')
ax.set_xlabel('Crash year')
ax.set_ylabel('Pedestrian deaths (count)')
ax.set_xticks(annual['year'])
ax.tick_params(axis='x', rotation=45)
ax.grid(axis='y', alpha=.25)
fig.tight_layout()
fig.savefig('out/option_1.png', dpi=180, bbox_inches='tight')
plt.close(fig)

annual[['year', 'crash_rows', 'pedestrian_deaths', 'pedestrian_injuries', 'pedestrian_casualties', 'fatal_share_percent']].to_csv('out/values_2.csv', index=False)
fig, ax = plt.subplots(figsize=(10, 5.7))
ax.plot(annual['year'], annual['fatal_share_percent'], marker='o', color='#275d85', linewidth=2.5)
ax.set_title('Fatalities as a share of reported pedestrian casualties, NYC, 2013–2025', loc='left', weight='bold', pad=26)
ax.text(0, 1.025, 'Deaths ÷ (deaths + injuries); not risk among all pedestrians and not age-specific.', transform=ax.transAxes, fontsize=9, color='#444444')
ax.set_xlabel('Crash year')
ax.set_ylabel('Pedestrian casualties killed (%)')
ax.set_xticks(annual['year'])
ax.tick_params(axis='x', rotation=45)
ax.grid(axis='y', alpha=.25)
fig.tight_layout()
fig.savefig('out/option_2.png', dpi=180, bbox_inches='tight')
plt.close(fig)
