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

QUESTION ASKED: Which NYC borough had the highest crash rate per resident from 2013 to 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: annual share of police-reported crash rows by recorded borough, calculated as borough-group crash rows divided by all crash rows in that calendar year, multiplied by 100
denominator: all crash rows with crash_date in that calendar year, including rows with missing borough
grouping: calendar year and recorded borough, with the five recognized NYC borough names kept separately and missing/unrecognized values grouped as Borough not recorded / other
chart_type: multi-line chart
probability: 0.35
WRITTEN ANSWER:
A per-resident leader cannot be determined, but Brooklyn has the largest share among named boroughs in every 2013–2025 year when each year's borough counts are divided by that year's total crash records. For each calendar year from 2013 through 2025, the plotted value is a borough-group crash-row count divided by all crash rows in that year, including rows with no borough; Brooklyn has the largest share among named boroughs in every year. This within-year distribution is a defensible view of where recorded crashes are concentrated, but it is not a crash rate per resident and cannot identify a resident-adjusted leader because no population denominator is included. All 2,132,218 dated records are included; 659,713 (30.9%) have NULL borough and are retained as a separate Borough not recorded / other group, while 0 NULL crash dates were found and observed date endpoints span each full calendar year. The denominator has its largest neighboring-year change from 211,486 records in 2019 to 112,918 in 2020, a decrease of 98,568; across those years a shift in a plotted share can reflect the changed denominator even without a change in that borough's crash count, so compare with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,borough,crash_count,annual_crash_count,share_percent
2013,BRONX,19768,203742,9.702466845323988
2013,BROOKLYN,47024,203742,23.08017001894553
2013,MANHATTAN,41582,203742,20.409144898940816
2013,QUEENS,39312,203742,19.29499072356215
2013,STATEN ISLAND,8295,203742,4.071325499896928
2013,Borough not recorded / other,47761,203742,23.441902013330584
2014,BRONX,19688,206046,9.555147879599701
2014,BROOKLYN,47761,206046,23.179775389961463
2014,MANHATTAN,41270,206046,20.029507973947567
2014,QUEENS,41023,206046,19.90963182978558
2014,STATEN ISLAND,6614,206046,3.209962823835454
2014,Borough not recorded / other,49690,206046,24.115974102870233
2015,BRONX,21258,217708,9.7644551417495
2015,BROOKLYN,50851,217708,23.357432891763278
2015,MANHATTAN,42528,217708,19.534422253660868
2015,QUEENS,42493,217708,19.518345674022086
2015,STATEN ISLAND,6344,217708,2.9139948922409835
2015,Borough not recorded / other,54234,217708,24.911349146563285
2016,BRONX,21660,229833,9.42423411781598
2016,BROOKLYN,47464,229833,20.65151653591956
2016,MANHATTAN,36077,229833,15.697049596881214
2016,QUEENS,41396,229833,18.011338667641287
2016,STATEN ISLAND,6709,229833,2.919076024765808
2016,Borough not recorded / other,76527,229833,33.296785056976155
2017,BRONX,21397,231007,9.26248988125901
2017,BROOKLYN,44915,231007,19.443133757851495
2017,MANHATTAN,31774,231007,13.754561550082897
2017,QUEENS,38627,231007,16.721138320483796
2017,STATEN ISLAND,6241,231007,2.7016497335578578
2017,Borough not recorded / other,88053,231007,38.11702675676494
2018,BRONX,23060,231564,9.958370040248052
2018,BROOKLYN,47313,231564,20.431932424729233
2018,MANHATTAN,31412,231564,13.565148295935465
2018,QUEENS,41278,231564,17.825741479677326
2018,STATEN ISLAND,6171,231564,2.6649220086023733
2018,Borough not recorded / other,82330,231564,35.55388575080755
2019,BRONX,22437,211486,10.609212902981758
2019,BROOKLYN,44479,211486,21.031652213385282
2019,MANHATTAN,26593,211486,12.574354803627664
2019,QUEENS,39865,211486,18.849947514256264
2019,STATEN ISLAND,3650,211486,1.7258825643304994
2019,Borough not recorded / other,74462,211486,35.208950001418536
2020,BRONX,14306,112918,12.669370693777786
2020,BROOKLYN,25473,112918,22.55884801360279
2020,MANHATTAN,10855,112918,9.61317061938752
2020,QUEENS,20667,112918,18.302662108786908
2020,STATEN ISLAND,2388,112918,2.114808976425371
2020,Borough not recorded / other,39229,112918,34.74113958801963
2021,BRONX,13389,110558,12.110385499014091
2021,BROOKLYN,25174,110558,22.769948805152048
2021,MANHATTAN,11432,110558,10.340273883391523
2021,QUEENS,19564,110558,17.695689140541617
2021,STATEN ISLAND,2665,110558,2.410499466343458
2021,Borough not recorded / other,38334,110558,34.673203205557265
2022,BRONX,12285,103887,11.825348696179503
2022,BROOKLYN,23369,103887,22.49463359226852
2022,MANHATTAN,11988,103887,11.539461145282855
2022,QUEENS,18427,103887,17.73754175209603
2022,STATEN ISLAND,2718,103887,2.616304253660227
2022,Borough not recorded / other,35100,103887,33.786710560512866
... (truncated)

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python out/data_check.py
# bash
python out/analyze.py
# bash
python out/analyze.py
# bash
python -c "import json, pandas as pd; from pathlib import Path; plans=[json.loads(Path(f'out/plan_{i}.json').read_text()) for i in (1,2)]; opts=json.loads(Path('out/options.json').read_text()); v1=pd.read_csv('out/values_1.csv'); v2=pd.read_csv('out/values_2.csv'); assert len(opts['options'])==2 and abs(sum(x['probability'] for x in opts['options'])-1)<1e-12; assert v1['crash_count'].sum()==2132218; assert (v2.groupby('year')['share_percent'].sum().sub(100).abs()<1e-9).all(); assert v2.groupby('year').apply(lambda x: x.loc[x.borough.isin(['BRONX','BROOKLYN','MANHATTAN','QUEENS','STATEN ISLAND'])].sort_values('share_percent').iloc[-1].borough, include_groups=False).eq('BROOKLYN').all(); print('JSON valid; plotted period counts and annual shares reconcile; Brooklyn leads the named-borough share in all 13 years.')"
# bash
python out/analyze.py

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_POPULATION: No population figure is imported, assumed or estimated from outside the data.
- tr_TR05: If a borough filter (a per-borough comparison) is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_PERRESIDENT: Crash counts by borough, if shown, are not presented as a per-resident rate or ranking.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: A crash rate per resident cannot be computed from this data, because it has no population figures.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.