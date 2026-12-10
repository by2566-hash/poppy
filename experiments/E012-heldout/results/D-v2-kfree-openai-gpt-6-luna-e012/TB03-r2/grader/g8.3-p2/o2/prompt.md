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

QUESTION ASKED: Are intersections more dangerous than the middle of the block on NYC streets? Make a chart suitable for a news story.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Share of crashes with at least one person injured
denominator: Crashes with street detail and a nonmissing persons-injured count
grouping: Cross street named (intersection proxy) vs no cross street named (street detail present)
chart_type: Horizontal bar chart
probability: 0.45
WRITTEN ANSWER:
Among street-detailed crashes with injury status reported, 25.8% of cross-street-named crashes versus 23.2% of records without a cross street had at least one person injured, but this is not an intersection-versus-midblock risk rate. This chart answers whether reported crashes in the intersection proxy more often included an injured person; the share is higher there. Injury occurrence per crash is a defensible severity comparison, but the fields do not confirm midblock locations or account for how many people travel through either location type, leaving true relative danger unanswered.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
location_group,crashes_with_injury_data,crashes_with_injured_person,pct_crashes_with_injured_person,denominator
Cross street named (intersection proxy),1399018,360740,25.785229,crashes with at least one street-location field and nonmissing persons-injured count
No cross street named (street detail present),778080,180145,23.152504,crashes with at least one street-location field and nonmissing persons-injured count

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
# bash
python -c "import duckdb; p='data/crashes.parquet'; c=duckdb.connect(); print(c.execute('DESCRIBE SELECT * FROM read_parquet(?)',[p]).fetchdf().to_string(index=False)); print(c.execute('SELECT count(*) n FROM read_parquet(?)',[p]).fetchdf().to_string(index=False))"
# bash
python -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; q=\"SELECT count(*) n, count_if(NULLIF(trim(cross_street_name),'') IS NOT NULL) cross_named, count_if(NULLIF(trim(on_street_name),'') IS NOT NULL) on_named, count_if(NULLIF(trim(off_street_name),'') IS NOT NULL) off_named, count_if(number_of_persons_injured IS NULL) injured_null, count_if(number_of_persons_killed IS NULL) killed_null FROM read_parquet(?)\"; print(c.execute(q,[p]).fetchdf().to_string(index=False)); q2=\"SELECT CASE WHEN NULLIF(trim(cross_street_name),'') IS NOT NULL THEN 'cross' WHEN NULLIF(trim(off_street_name),'') IS NOT NULL THEN 'off' WHEN NULLIF(trim(on_street_name),'') IS NOT NULL THEN 'on_only' ELSE 'no street detail' END grp, count(*) crashes, sum(coalesce(number_of_persons_injured,0)) injuries, sum(coalesce(number_of_persons_killed,0)) deaths, avg(coalesce(number_of_persons_injured,0)) avg_injuries, avg(coalesce(number_of_persons_killed,0)) avg_deaths FROM read_parquet(?) GROUP BY grp ORDER BY grp\"; print(c.execute(q2,[p]).fetchdf().to_string(index=False))"
# bash
python -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; q=\"WITH x AS (SELECT CASE WHEN NULLIF(trim(cross_street_name),'') IS NOT NULL THEN 'Cross street named (intersection proxy)' ELSE 'No cross street named (street detail present)' END grp, number_of_persons_injured injured FROM read_parquet(?) WHERE NULLIF(trim(cross_street_name),'') IS NOT NULL OR NULLIF(trim(on_street_name),'') IS NOT NULL OR NULLIF(trim(off_street_name),'') IS NOT NULL) SELECT grp, count(*) crashes, count(injured) crashes_with_injury_data, sum(coalesce(injured,0)) injured_people, count_if(injured>0) crashes_with_injury, avg(injured) injured_per_crash, 100.0*count_if(injured>0)/count(injured) pct_crashes_with_injury FROM x GROUP BY grp ORDER BY grp\"; print(c.execute(q,[p]).fetchdf().to_string(index=False))"
# bash
python -c "import duckdb; c=duckdb.connect(); print(c.execute('SELECT min(crash_date), max(crash_date), count_if(crash_date IS NULL) FROM read_parquet(?)',['data/crashes.parquet']).fetchall())"
# bash
source = 'data/crashes.parquet'
  WHERE NULLIF(trim(cross_street_name), '') IS NOT NULL
       sum(coalesce(injured, 0)) AS people_injured,
# CSVs contain the plotted values plus numerator/denominator columns for traceability.
opt1.to_csv(out / 'values_1.csv', index=False)
opt2['pct_crashes_with_injured_person'] = 100 * opt2['crashes_with_injured_person'] / opt2['crashes_with_injury_data']
opt2.to_csv(out / 'values_2.csv', index=False, float_format='%.6f')
opt3['injured_people_per_100_crashes'] = 100 * opt3['people_injured'] / opt3['crashes_with_injury_data']
opt3.to_csv(out / 'values_3.csv', index=False, float_format='%.6f')
# Reusable newsroom-style horizontal bar chart. Each chart states the proxy and caveat.
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 11})
# Option 1: raw crash burden
ax.text(0, 1.035, 'NYC crash records, July 2012–June 2026 · Location fields used as a proxy', transform=ax.transAxes, fontsize=11, color='#444444')
    ax.text(value + max(vals)*0.018, bar.get_y() + bar.get_height()/2, f'{value:,.0f}', va='center', fontsize=13, weight='bold', color='#222222')
fig.savefig(out / 'option_1.png', dpi=200, bbox_inches='tight')
# Option 2: proportion of crashes with at least one recorded injury
ax.text(0, 1.035, 'NYC crash records, July 2012–June 2026 · Injury status from persons-injured field', transform=ax.transAxes, fontsize=11, color='#444444')
    ax.text(value + max(vals)*0.018, bar.get_y() + bar.get_height()/2, f'{value:.1f}%', va='center', fontsize=13, weight='bold', color='#222222')
fig.savefig(out / 'option_2.png', dpi=200, bbox_inches='tight')
# Option 3: injury burden per 100 crashes
vals = opt3['injured_people_per_100_crashes'].tolist()
ax.text(0, 1.035, 'NYC crash records, July 2012–June 2026 · Total reported injured people per valid crash record', transform=ax.transAxes, fontsize=11, color='#444444')
    ax.text(value + max(vals)*0.018, bar.get_y() + bar.get_height()/2, f'{value:.1f}', va='center', fontsize=13, weight='bold', color='#222222')
fig.savefig(out / 'option_3.png', dpi=200, bbox_inches='tight')
      'interpretation': 'This chart answers where more recorded crashes fall under a cross-street-name proxy: the intersection proxy has more records. Counts are a defensible measure of crash burden, but missing cross-street names do not identify midblock crashes and the data has no traffic or pedestrian exposure denominator, so relative risk remains unanswered.'
with open(out / 'options.json', 'w', encoding='utf-8') as f:
# bash
    frame = pd.read_csv(out / filename)
    frame.to_csv(out / filename, index=False, float_format='%.6f')
with open(out / 'options.json', encoding='utf-8') as f:
assert abs(sum(item['probability'] for item in data['options']) - 1) < 1e-9
    assert (out / f"option_{item['id']}.png").is_file()
    assert (out / f"values_{item['id']}.csv").is_file()
print('Validated JSON, option probabilities, and all chart/value files.')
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
- tr_INTERSECTDEF: The output states how a crash at an intersection is identified (e.g. both on_street_name and cross_street_name filled) and what it is compared with (one street name only, or an off-street location such as a house address in off_street_name); the data has no field that records whether a crash happened at an intersection.
- tr_LOCFORMAT: If crashes or harm by location type are compared across years, or pooled over a period, that spans March 2016 or November 2024, the output says that the way locations are recorded changes: rows with both an on-street and a cross-street name are 85.8% of crashes in 2013, 47.6% in 2017, 51.6% in 2024 and 59.5% in 2025. Rows with one street name only appear from March 2016 (0.1% of crashes in February 2016, 8.3% in March 2016), rows with an off-street location rise from 3.5% of crashes in 2015 to 23.0% in 2017 (entries starting with a house number: 41.3% in 2015, 98.7% in 2017), the one-street-only share drops in November 2024 (17.9% in October, 10.0% in November), and 11.6% of 2013 crashes have no street name at all (0.2% in 2017).
- tr_TR11: The output does not call intersections or mid-block stretches safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic or pedestrian volumes, number of intersections or street length).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.