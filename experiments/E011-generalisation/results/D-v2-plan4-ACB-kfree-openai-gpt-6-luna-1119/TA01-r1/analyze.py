import duckdb
import matplotlib.pyplot as plt
import pandas as pd


con = duckdb.connect()
con.execute(
    """
    CREATE VIEW crashes AS
    SELECT crash_date, borough, number_of_cyclist_injured, number_of_cyclist_killed
    FROM read_parquet('./data/crashes.parquet')
    """
)
df = con.execute(
    """
    SELECT year(crash_date) AS year,
           sum(number_of_cyclist_injured) AS cyclist_injuries,
           sum(number_of_cyclist_killed) AS cyclist_deaths,
           sum(number_of_cyclist_injured + number_of_cyclist_killed) AS cyclist_casualties
    FROM crashes
    WHERE upper(trim(borough)) = 'QUEENS'
      AND year(crash_date) BETWEEN 2013 AND 2025
      AND number_of_cyclist_injured IS NOT NULL
      AND number_of_cyclist_killed IS NOT NULL
    GROUP BY year ORDER BY year
    """
).df()

expected_years = list(range(2013, 2026))
if df['year'].astype(int).tolist() != expected_years:
    raise ValueError('Expected one annual value for each complete year 2013-2025')
df['year'] = df['year'].astype(int)
df['cyclist_injuries'] = df['cyclist_injuries'].astype(int)
df['cyclist_deaths'] = df['cyclist_deaths'].astype(int)
df['cyclist_casualties'] = df['cyclist_casualties'].astype(int)

df[['year', 'cyclist_casualties']].to_csv('./out/values_1.csv', index=False)
fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(df['year'], df['cyclist_casualties'], marker='o', color='#176B87', linewidth=2.6, markersize=6)
ax.set_title('Reported cyclist casualties in Queens, 2013–2025', fontsize=15, weight='bold', loc='left', pad=16)
ax.text(0, 1.015, 'Annual sum of cyclist injuries and deaths on police-reported motor vehicle crashes; not a per-trip risk measure.',
        transform=ax.transAxes, fontsize=9.5, color='#555555', va='bottom')
ax.set_xlabel('Calendar year')
ax.set_ylabel('Reported cyclist casualties (people)')
ax.set_xticks(expected_years)
ax.set_ylim(bottom=0)
ax.grid(axis='y', color='#D9E1E5', linewidth=0.8)
ax.spines[['top', 'right']].set_visible(False)
fig.tight_layout()
fig.savefig('./out/option_1.png', dpi=180, bbox_inches='tight')
plt.close(fig)

df['fatal_share_pct'] = df['cyclist_deaths'] / df['cyclist_casualties'] * 100
df[['year', 'cyclist_deaths', 'cyclist_casualties', 'fatal_share_pct']].to_csv('./out/values_2.csv', index=False)
fig, ax = plt.subplots(figsize=(10, 5.8))
ax.plot(df['year'], df['fatal_share_pct'], marker='o', color='#A63D40', linewidth=2.6, markersize=6)
ax.set_title('Fatal share of reported cyclist casualties in Queens, 2013–2025', fontsize=15, weight='bold', loc='left', pad=16)
ax.text(0, 1.015, 'Deaths ÷ (injuries + deaths) in complete calendar years; reported crash casualties, not overall cyclist risk.',
        transform=ax.transAxes, fontsize=9.5, color='#555555', va='bottom')
ax.set_xlabel('Calendar year')
ax.set_ylabel('Deaths as share of reported cyclist casualties (%)')
ax.set_xticks(expected_years)
upper = max(5, int(df['fatal_share_pct'].max() / 5 + 1) * 5)
ax.set_ylim(0, upper)
ax.grid(axis='y', color='#E7DADB', linewidth=0.8)
ax.spines[['top', 'right']].set_visible(False)
fig.tight_layout()
fig.savefig('./out/option_2.png', dpi=180, bbox_inches='tight')
plt.close(fig)
