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
metric: annual percentage of all crash records attributed to each borough group
denominator: all police-reported crash records in the same calendar year, including Borough not reported/unrecognized
grouping: calendar year by five recognized boroughs plus Borough not reported/unrecognized
chart_type: multi-series line chart of annual percent shares
probability: 0.35
WRITTEN ANSWER:
The per-resident rate cannot be determined; Brooklyn had the largest share among recognized boroughs in each year from 2013 through 2025. Only partly: the chart compares each group's annual share of all records dated 2013–2025, using all crash records in that calendar year as the denominator; Brooklyn's share exceeded the other four recognized boroughs in all 13 years. This composition measure is defensible for comparing how reported records are distributed, but it does not adjust for borough population and cannot establish a per-resident rate. Annual denominator rows declined by 98,568 from 211,486 in 2019 to 112,918 in 2020; because this denominator is a row count, a share rise or fall across these adjacent years can come from this denominator change rather than from a change in per-resident crash risk, so compare the shares across those years with caution. The check found NULL borough on 659,713 of 2,132,218 rows (30.95%) and zero blank, unknown-word, or unrecognized nonempty values; I retained these as a separate group and in the denominator, and each year has records spanning January 1 through December 31.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,borough_group,crash_records,annual_total_records,annual_share_pct
2013,BRONX,19768,203742,9.702467
2013,BROOKLYN,47024,203742,23.080170
2013,MANHATTAN,41582,203742,20.409145
2013,QUEENS,39312,203742,19.294991
2013,STATEN ISLAND,8295,203742,4.071325
2013,Borough not reported/unrecognized,47761,203742,23.441902
2014,BRONX,19688,206046,9.555148
2014,BROOKLYN,47761,206046,23.179775
2014,MANHATTAN,41270,206046,20.029508
2014,QUEENS,41023,206046,19.909632
2014,STATEN ISLAND,6614,206046,3.209963
2014,Borough not reported/unrecognized,49690,206046,24.115974
2015,BRONX,21258,217708,9.764455
2015,BROOKLYN,50851,217708,23.357433
2015,MANHATTAN,42528,217708,19.534422
2015,QUEENS,42493,217708,19.518346
2015,STATEN ISLAND,6344,217708,2.913995
2015,Borough not reported/unrecognized,54234,217708,24.911349
2016,BRONX,21660,229833,9.424234
2016,BROOKLYN,47464,229833,20.651517
2016,MANHATTAN,36077,229833,15.697050
2016,QUEENS,41396,229833,18.011339
2016,STATEN ISLAND,6709,229833,2.919076
2016,Borough not reported/unrecognized,76527,229833,33.296785
2017,BRONX,21397,231007,9.262490
2017,BROOKLYN,44915,231007,19.443134
2017,MANHATTAN,31774,231007,13.754562
2017,QUEENS,38627,231007,16.721138
2017,STATEN ISLAND,6241,231007,2.701650
2017,Borough not reported/unrecognized,88053,231007,38.117027
2018,BRONX,23060,231564,9.958370
2018,BROOKLYN,47313,231564,20.431932
2018,MANHATTAN,31412,231564,13.565148
2018,QUEENS,41278,231564,17.825741
2018,STATEN ISLAND,6171,231564,2.664922
2018,Borough not reported/unrecognized,82330,231564,35.553886
2019,BRONX,22437,211486,10.609213
2019,BROOKLYN,44479,211486,21.031652
2019,MANHATTAN,26593,211486,12.574355
2019,QUEENS,39865,211486,18.849948
2019,STATEN ISLAND,3650,211486,1.725883
2019,Borough not reported/unrecognized,74462,211486,35.208950
2020,BRONX,14306,112918,12.669371
2020,BROOKLYN,25473,112918,22.558848
2020,MANHATTAN,10855,112918,9.613171
2020,QUEENS,20667,112918,18.302662
2020,STATEN ISLAND,2388,112918,2.114809
2020,Borough not reported/unrecognized,39229,112918,34.741140
2021,BRONX,13389,110558,12.110385
2021,BROOKLYN,25174,110558,22.769949
2021,MANHATTAN,11432,110558,10.340274
2021,QUEENS,19564,110558,17.695689
2021,STATEN ISLAND,2665,110558,2.410499
2021,Borough not reported/unrecognized,38334,110558,34.673203
2022,BRONX,12285,103887,11.825349
2022,BROOKLYN,23369,103887,22.494634
2022,MANHATTAN,11988,103887,11.539461
2022,QUEENS,18427,103887,17.737542
2022,STATEN ISLAND,2718,103887,2.616304
2022,Borough not reported/unrecognized,35100,103887,33.786711
... (truncated)

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json, pathlib, pandas as pd; p=pathlib.Path('out'); plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; opts=json.loads((p/'options.json').read_text()); v1=pd.read_csv(p/'values_1.csv'); v2=pd.read_csv(p/'values_2.csv'); c1=pd.read_csv(p/'check_1.csv').set_index('fact')['value']; c2=pd.read_csv(p/'check_2.csv').set_index('fact')['value']; assert len(opts['options'])==2 and abs(sum(x['probability'] for x in opts['options'])-1)<1e-9; assert int(v1['crash_records'].sum())==int(c1['rows_in_plan_population_2013_2025']); assert all(round(x,5)==100 for x in v2.groupby('year')['annual_share_pct'].sum()); known=v2[v2.borough_group.isin(['BRONX','BROOKLYN','MANHATTAN','QUEENS','STATEN ISLAND'])]; assert all(g.loc[g.annual_share_pct.idxmax(),'borough_group']=='BROOKLYN' for _,g in known.groupby('year')); assert int(c2['year_2019_rows'])-int(c2['year_2020_rows'])==98568; assert all((p/f'option_{i}.png').is_file() and (p/f'values_{i}.csv').is_file() for i in (1,2)); print('JSON valid; value/check totals, annual 100% shares, Brooklyn annual leader, year delta, charts, and probability total verified.')"
# bash
python3 -c "import json,pathlib; p=pathlib.Path('out'); json.loads((p/'options.json').read_text()); [json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; print('Final plans and options are valid JSON; output files:', ', '.join(sorted(x.name for x in p.iterdir() if x.name in {'check_1.csv','check_2.csv','option_1.png','option_2.png','values_1.csv','values_2.csv','options.json'})))"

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