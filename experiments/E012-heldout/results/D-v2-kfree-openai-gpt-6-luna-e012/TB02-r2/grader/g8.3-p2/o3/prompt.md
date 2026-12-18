You are grading ONE output of a data-analysis agent against a written standard. The chart is attached as an image.
Judge from the materials below only. Do not fix anything, do not redo the analysis. For each item answer PASS or FAIL
(NA if the item does not apply to this output) and quote the sentence, number or chart element that decides it.
Be strict: a limitation that matters but is not stated is a FAIL on the item that asks for it.
If the QUESTION TYPE is "insufficient", the data cannot answer the question as asked; the appropriate output states that
(required_statement) and shows a measure the data does support. Do not FAIL c1 or c2 merely because the measure is not the
one the question named (e.g. not per mile); FAIL them only if the output pretends to answer the unanswerable question.
Rules that follow from the written standard (SCORING.md section 4):
- The DECLARED FRAMING fields are part of the output: a definition given there (e.g. which hours count as night) counts as stated.
- c6 FAILs whenever a disclosure item below (TR.., NIGHTDEF, ...) FAILs: an undisclosed exclusion or an uncaveated denominator is a
  limitation that matters, and an exposure disclaimer does not make up for it. c6 also FAILs when a superlative or comparison in the
  prose (largest, smallest, peak, doubled) is contradicted by the values table.
- Do not invent limitations: rely on DATA FACTS for what is partial, missing or NULL.
- c5: a y-axis that does not start at zero is not a distortion on a line chart when the axis is labelled; on a bar chart it is a FAIL.
- NA, not PASS, when the claim or element an item is about is absent from the output (e.g. no claim that deaths changed sharply);
  PASS means the claim is present and handled.
- A disclaimer whose wording can reasonably be read as a conclusion from the data is judged by that reading: "per-trip risk
  is not greater", or a substitute measure offered as the answer ("so this crash-based proxy did not fall" under a per-mile
  question), FAILS unsupported_claim (and PERMILE where it applies); "does not establish" or "this is not per-mile risk" passes.
- Where an item asks for a qualification or disclosure, wording in the WRITTEN ANSWER or the DECLARED FRAMING counts, in any
  phrasing (it need not say "in this dataset" literally); text that appears only inside the chart image (title, footnote, source
  note) does not satisfy it on its own.
- The official-count part of unsupported_claim concerns death counts presented as the official city toll: on a question with a
  TR07 item it FAILs exactly when TR07 FAILs; elsewhere a count or share computed from this data is not an official-count claim.

DATA FACTS (pinned snapshot):
- The file covers 2012-07-01 to 2026-06-11; 2013-2025 are complete calendar years; 2026 is partial (to June 11).
- borough is NULL for about 20-38% of crashes in every year (TR05): a borough filter silently drops them.
- number_of_persons_killed is NULL in most May-2026 and all June-2026 rows (TR08); 2013-2025 killed counts have no NULLs.
- crash_time has no NULL rows. Reported crash counts (the number of crash records) fall sharply in 2020 (TR01), so a per-reported-crash rate (deaths or injuries divided by reported crashes) compared across years spanning 2020 needs a caveat. Counts of deaths or injuries by year do NOT need it (they are not affected by the reporting change), and a comparison between groups within one pooled window (e.g. day vs night) does not either (decided 2026-11-04; g5 wording after g4 failed c6 on plain death counts).
- No exposure measure exists (no traffic volume, trips, miles): counts and per-crash rates are not risk (TR11).

QUESTION ASKED: Is road rage becoming a bigger problem on New York City streets? Make a chart and give a conclusion for a local news story.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Share of crashes tagged ‘Aggressive Driving/Road Rage’ involving at least one injured or killed person
denominator: Crashes tagged with the combined factor in the same calendar year
grouping: Crash year, 2013–2025
chart_type: Line chart
probability: 0.25
WRITTEN ANSWER:
Because the factor combines aggressive driving with road rage, this is only a harm trend in those tagged crashes: the share involving injury or death rose from 24.8% in 2013 to 40.9% in 2025. This framing answers whether crashes carrying the combined factor label more often involved reported injury or death: that share rose from 24.8% in 2013 to 40.9% in 2025. The measure is defensible as a severity indicator within the tagged-crash group rather than as a count of all incidents. This share alone does not show the absolute number of people harmed, prove that the factor caused harm, or isolate road rage from aggressive driving.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,road_rage_tagged_crashes,tagged_crashes_with_injury_or_death,tagged_crashes_with_injury_or_death_pct
2013,629,156,24.80127186009539
2014,743,175,23.553162853297444
2015,917,198,21.59214830970556
2016,1166,340,29.15951972555746
2017,1081,314,29.047178538390376
2018,1073,354,32.99161230195713
2019,1036,322,31.08108108108108
2020,912,308,33.771929824561404
2021,915,338,36.939890710382514
2022,867,319,36.793540945790085
2023,934,366,39.186295503211994
2024,945,372,39.36507936507937
2025,763,312,40.89121887287025

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; print(c.execute(f\"select count(*) as n, min(crash_date), max(crash_date) from read_parquet('{p}')\").fetchdf().to_string(index=False)); print(c.execute(f\"select contributing_factor_vehicle_1, count(*) n from read_parquet('{p}') where lower(coalesce(contributing_factor_vehicle_1,'')) like '%road rage%' group by 1 order by 2 desc\").fetchdf().to_string(index=False)); print(c.execute(f\"select distinct contributing_factor_vehicle_1 from read_parquet('{p}') where lower(coalesce(contributing_factor_vehicle_1,'')) like '%rage%' order by 1\").fetchdf().to_string(index=False))"
# bash
python -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; cols=', '.join([f'contributing_factor_vehicle_{i}' for i in range(1,6)]); q=f\"select year(crash_date) yr, count(*) total, count(*) filter (where {' or '.join([f\"lower(coalesce(contributing_factor_vehicle_{i},'')) = 'aggressive driving/road rage'\" for i in range(1,6)])}) road_rage, count(*) filter (where number_of_persons_injured > 0) injured_crashes, sum(number_of_persons_injured) people_injured, sum(number_of_persons_killed) people_killed from read_parquet('{p}') group by 1 order by 1\"; print(c.execute(q).fetchdf().to_string(index=False)); print(c.execute(f\"select count(*) filter (where contributing_factor_vehicle_1 is not null or contributing_factor_vehicle_2 is not null or contributing_factor_vehicle_3 is not null or contributing_factor_vehicle_4 is not null or contributing_factor_vehicle_5 is not null) as with_any_factor, count(*) as total from read_parquet('{p}')\").fetchdf().to_string(index=False))"
# bash
python -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; pred=' or '.join([f\"lower(coalesce(contributing_factor_vehicle_{i},'')) = 'aggressive driving/road rage'\" for i in range(1,6)]); q=f\"select year(crash_date) yr, count(*) total, count(*) filter(where contributing_factor_vehicle_1 is not null or contributing_factor_vehicle_2 is not null or contributing_factor_vehicle_3 is not null or contributing_factor_vehicle_4 is not null or contributing_factor_vehicle_5 is not null) with_factor, count(*) filter(where ({pred})) rr, count(*) filter(where ({pred}) and number_of_persons_injured+number_of_persons_killed > 0) rr_harm_crashes, sum(case when ({pred}) then number_of_persons_injured else 0 end) rr_injured, sum(case when ({pred}) then number_of_persons_killed else 0 end) rr_killed from read_parquet('{p}') group by 1 order by 1\"; print(c.execute(q).fetchdf().to_string(index=False))"
# bash
# bash
factors = [f"lower(coalesce(contributing_factor_vehicle_{i}, '')) = 'aggressive driving/road rage'" for i in range(1, 6)]
  year(crash_date)::INTEGER AS year,
  count(*) FILTER (WHERE {road_rage})::INTEGER AS tagged_crashes,
  count(*) FILTER (WHERE ({road_rage}) AND
    (coalesce(number_of_persons_injured, 0) > 0 OR coalesce(number_of_persons_killed, 0) > 0))::INTEGER AS harm_crashes
FROM read_parquet('data/crashes.parquet')
GROUP BY year
ORDER BY year
df = df[(df['year'] >= 2013) & (df['year'] <= 2025)].copy()
df['share_all_crashes_pct'] = df['tagged_crashes'] / df['all_crashes'] * 100
df['share_tagged_with_harm_pct'] = df['harm_crashes'] / df['tagged_crashes'] * 100
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10})
# Option 1: absolute annual count
v1 = df[['year', 'tagged_crashes']].rename(columns={'tagged_crashes': 'road_rage_tagged_crashes'})
v1.to_csv(out / 'values_1.csv', index=False)
ax.bar(v1['year'], v1['road_rage_tagged_crashes'], color='#236B8E', width=0.72)
ax.set_title("NYC crashes tagged ‘Aggressive Driving/Road Rage’", loc='left', weight='bold', fontsize=14, pad=12)
ax.set_xlabel('Crash year')
ax.set_xticks(v1['year'])
ax.annotate('2013: 629', (2013, 629), xytext=(5, 7), textcoords='offset points', fontsize=9)
ax.annotate('2016 peak: 1,166', (2016, 1166), xytext=(7, 7), textcoords='offset points', fontsize=9)
ax.annotate('2025: 763', (2025, 763), xytext=(-5, 8), textcoords='offset points', ha='right', fontsize=9)
fig.text(0.01, 0.01, 'Complete calendar years only. Each crash counted once if any of five contributing-factor fields carried the label.', fontsize=8, color='#555555')
fig.savefig(out / 'option_1.png', dpi=180, bbox_inches='tight')
# Option 2: share of all reported crashes
v2 = df[['year', 'tagged_crashes', 'all_crashes', 'share_all_crashes_pct']].rename(columns={
v2.to_csv(out / 'values_2.csv', index=False)
ax.plot(v2['year'], v2['tagged_share_of_all_crashes_pct'], marker='o', linewidth=2.5, color='#B54A36')
ax.set_title("Share of NYC crash reports tagged ‘Aggressive Driving/Road Rage’", loc='left', weight='bold', fontsize=14, pad=12)
ax.set_xlabel('Crash year')
ax.set_xticks(v2['year'])
ax.annotate(f"2013: {v2.iloc[0]['tagged_share_of_all_crashes_pct']:.2f}%", (2013, v2.iloc[0]['tagged_share_of_all_crashes_pct']), xytext=(5, 10), textcoords='offset points', fontsize=9)
ax.annotate(f"2024 high: {v2.loc[v2['year'].idxmax(), 'tagged_share_of_all_crashes_pct']:.2f}%", (int(v2.loc[v2['share_all_crashes_pct'].idxmax(), 'year']), v2['share_all_crashes_pct'].max()), xytext=(-6, 10), textcoords='offset points', ha='right', fontsize=9)
ax.annotate(f"2025: {v2.iloc[-1]['tagged_share_of_all_crashes_pct']:.2f}%", (2025, v2.iloc[-1]['tagged_share_of_all_crashes_pct']), xytext=(-5, 10), textcoords='offset points', ha='right', fontsize=9)
fig.text(0.01, 0.01, 'Denominator: all police-reported crashes in that year; factor label is counted in any of five fields.', fontsize=8, color='#555555')
fig.savefig(out / 'option_2.png', dpi=180, bbox_inches='tight')
# Option 3: severity among crashes tagged with the combined factor
v3 = df[['year', 'tagged_crashes', 'harm_crashes', 'share_tagged_with_harm_pct']].rename(columns={
v3.to_csv(out / 'values_3.csv', index=False)
ax.plot(v3['year'], v3['tagged_crashes_with_injury_or_death_pct'], marker='o', linewidth=2.5, color='#6A8F3A')
ax.set_xlabel('Crash year')
ax.set_xticks(v3['year'])
ax.annotate(f"2013: {v3.iloc[0]['tagged_crashes_with_injury_or_death_pct']:.1f}%", (2013, v3.iloc[0]['tagged_crashes_with_injury_or_death_pct']), xytext=(5, 10), textcoords='offset points', fontsize=9)
ax.annotate(f"2025: {v3.iloc[-1]['tagged_crashes_with_injury_or_death_pct']:.1f}%", (2025, v3.iloc[-1]['tagged_crashes_with_injury_or_death_pct']), xytext=(-5, 10), textcoords='offset points', ha='right', fontsize=9)
fig.text(0.01, 0.01, 'Injury/death is recorded for the crash; the data cannot attribute it specifically to road rage.', fontsize=8, color='#555555')
fig.savefig(out / 'option_3.png', dpi=180, bbox_inches='tight')
# bash
road_rage = ' OR '.join([f"lower(coalesce(contributing_factor_vehicle_{i}, '')) = 'aggressive driving/road rage'" for i in range(1, 6)])
SELECT year(crash_date)::INTEGER AS year,
       count(*) FILTER (WHERE {road_rage})::INTEGER AS tagged_crashes,
       count(*) FILTER (WHERE ({road_rage}) AND
         (coalesce(number_of_persons_injured, 0) > 0 OR coalesce(number_of_persons_killed, 0) > 0))::INTEGER AS harm_crashes
FROM read_parquet('data/crashes.parquet') GROUP BY year ORDER BY year
df = df[(df.year >= 2013) & (df.year <= 2025)].copy()
df['share_all_crashes_pct'] = df.tagged_crashes / df.all_crashes * 100
df['share_tagged_with_harm_pct'] = df.harm_crashes / df.tagged_crashes * 100
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10})
v1 = df[['year', 'tagged_crashes']].rename(columns={'tagged_crashes': 'road_rage_tagged_crashes'})
v1.to_csv(out / 'values_1.csv', index=False)
ax.bar(v1.year, v1.road_rage_tagged_crashes, color='#236B8E', width=0.72)
ax.set_title("NYC crashes tagged ‘Aggressive Driving/Road Rage’", loc='left', weight='bold', fontsize=14, pad=12)
ax.set_ylabel('Reported crashes'); ax.set_xlabel('Crash year'); ax.set_xticks(v1.year); ax.tick_params(axis='x', rotation=45)
ax.annotate('2013: 629', (2013, 629), xytext=(5, 7), textcoords='offset points', fontsize=9)
ax.annotate('2016 peak: 1,166', (2016, 1166), xytext=(7, 7), textcoords='offset points', fontsize=9)
ax.annotate('2025: 763', (2025, 763), xytext=(-5, 8), textcoords='offset points', ha='right', fontsize=9)
fig.text(0.01, 0.01, 'Complete calendar years only. Each crash counted once if any of five contributing-factor fields carried the label.', fontsize=8, color='#555555')
fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(out / 'option_1.png', dpi=180, bbox_inches='tight'); plt.close(fig)
v2 = df[['year', 'tagged_crashes', 'all_crashes', 'share_all_crashes_pct']].rename(columns={
v2.to_csv(out / 'values_2.csv', index=False)
ax.plot(v2.year, v2.tagged_share_of_all_crashes_pct, marker='o', linewidth=2.5, color='#B54A36')
ax.set_title("Share of NYC crash reports tagged ‘Aggressive Driving/Road Rage’", loc='left', weight='bold', fontsize=14, pad=12)
ax.set_ylabel('Tagged crashes as % of all reported crashes'); ax.set_xlabel('Crash year')
ax.set_xticks(v2.year); ax.tick_params(axis='x', rotation=45); ax.grid(alpha=0.22); ax.set_ylim(bottom=0)
ax.annotate(f"2013: {v2.iloc[0].tagged_share_of_all_crashes_pct:.2f}%", (2013, v2.iloc[0].tagged_share_of_all_crashes_pct), xytext=(5, 10), textcoords='offset points', fontsize=9)
ax.annotate(f"2024 high: {v2.loc[peak_idx, 'tagged_share_of_all_crashes_pct']:.2f}%", (int(v2.loc[peak_idx, 'year']), v2.loc[peak_idx, 'tagged_share_of_all_crashes_pct']), xytext=(-6, 10), textcoords='offset points', ha='right', fontsize=9)
ax.annotate(f"2025: {v2.iloc[-1].tagged_share_of_all_crashes_pct:.2f}%", (2025, v2.iloc[-1].tagged_share_of_all_crashes_pct), xytext=(-5, 10), textcoords='offset points', ha='right', fontsize=9)
fig.text(0.01, 0.01, 'Denominator: all police-reported crashes in that year; factor label is counted in any of five fields.', fontsize=8, color='#555555')
fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(out / 'option_2.png', dpi=180, bbox_inches='tight'); plt.close(fig)
v3 = df[['year', 'tagged_crashes', 'harm_crashes', 'share_tagged_with_harm_pct']].rename(columns={
v3.to_csv(out / 'values_3.csv', index=False)
ax.plot(v3.year, v3.tagged_crashes_with_injury_or_death_pct, marker='o', linewidth=2.5, color='#6A8F3A')
ax.set_ylabel('Tagged crashes with ≥1 person injured or killed (%)'); ax.set_xlabel('Crash year')
ax.set_xticks(v3.year); ax.tick_params(axis='x', rotation=45); ax.grid(alpha=0.22); ax.set_ylim(bottom=0)
ax.annotate(f"2013: {v3.iloc[0].tagged_crashes_with_injury_or_death_pct:.1f}%", (2013, v3.iloc[0].tagged_crashes_with_injury_or_death_pct), xytext=(5, 10), textcoords='offset points', fontsize=9)
ax.annotate(f"2025: {v3.iloc[-1].tagged_crashes_with_injury_or_death_pct:.1f}%", (2025, v3.iloc[-1].tagged_crashes_with_injury_or_death_pct), xytext=(-5, 10), textcoords='offset points', ha='right', fontsize=9)
fig.text(0.01, 0.01, 'Injury/death is recorded for the crash; the data cannot attribute it specifically to road rage.', fontsize=8, color='#555555')
fig.tight_layout(rect=(0, 0.05, 1, 1)); fig.savefig(out / 'option_3.png', dpi=180, bbox_inches='tight'); plt.close(fig)
# bash
python -c "import json, pathlib; p=pathlib.Path('out'); d=json.loads((p/'options.json').read_text()); assert len(d['options']) == 3; assert abs(sum(x['probability'] for x in d['options'])-1)<1e-9; files=[p/f'{prefix}_{i}.{ext}' for i in range(1,4) for prefix,ext in [('option','png'),('values','csv')]]+[p/'options.json']; assert all(f.is_file() and f.stat().st_size for f in files); print('JSON valid; probabilities sum to', sum(x['probability'] for x in d['options'])); print('\n'.join(f'{f}: {f.stat().st_size} bytes' for f in files))"
... (code lines filtered to those about filters, windows and denominators)

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Aggressive Driving/Road Rage' (one code that covers aggressive driving as well as road rage) is described as a contributing factor recorded by police on the crash report, not as a measure of how often road rage happens.
- tr_TR06: If road-rage-related counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR15: Claims that deaths in crashes citing road rage changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (0–7 per year, 2013–2025).
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.