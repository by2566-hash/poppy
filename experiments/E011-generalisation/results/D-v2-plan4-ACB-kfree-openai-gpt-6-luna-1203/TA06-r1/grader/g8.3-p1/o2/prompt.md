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

QUESTION ASKED: Is the Bronx more dangerous than Manhattan for drivers?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual percentage of eligible crashes with number_of_motorist_injured greater than zero
denominator: All eligible police-reported crash rows in each borough and year
grouping: Year and borough (Bronx, Manhattan), 2013-2025
chart_type: line chart
probability: 0.35
WRITTEN ANSWER:
Only partly answerable: crashes with at least one motorist injury made up a larger share in the Bronx in every complete year; in 2025 the shares were 24.33% in the Bronx and 14.61% in Manhattan, a crash-level comparison rather than per-driver risk. This partly answers the question by comparing, in complete years 2013-2025, the percentage of borough-assigned crash rows with number_of_motorist_injured greater than zero, using all eligible crash rows in that borough-year as the denominator; the Bronx share is higher in each year, including 24.33% versus 14.61% in 2025, making it a defensible crash-level injury-frequency measure. It leaves danger per driver unanswered because there is no driver, trip, or vehicle-mile exposure denominator, and the motorist outcome is not driver-specific. The denominator is crash rows: Manhattan had 15,738 fewer rows from 2019 to 2020, the largest adjacent-year change within a borough in check_2.csv, so a change in share across those years can come from the changing denominator as well as the injury-crash count and should be compared cautiously. The check found partial 2012 and 2026 excluded; 659,713 of 2,132,218 complete-year rows (30.9%) had NULL/blank borough and were excluded, while no unknown/unrecognized nonblank boroughs or missing motorist-injury values were found among the 542,510 eligible Bronx/Manhattan rows.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,borough,crash_rows,injury_crash_rows,percent
2013,BRONX,19768,2642,13.365034
2013,MANHATTAN,41582,2438,5.863114
2014,BRONX,19688,2444,12.413653
2014,MANHATTAN,41270,2188,5.301672
2015,BRONX,21258,2464,11.590930
2015,MANHATTAN,42528,2174,5.111926
2016,BRONX,21660,2644,12.206833
2016,MANHATTAN,36077,2179,6.039859
2017,BRONX,21397,2630,12.291443
2017,MANHATTAN,31774,2021,6.360546
2018,BRONX,23060,2884,12.506505
2018,MANHATTAN,31412,1927,6.134598
2019,BRONX,22437,3081,13.731782
2019,MANHATTAN,26593,1893,7.118415
2020,BRONX,14306,2445,17.090731
2020,MANHATTAN,10855,1204,11.091663
2021,BRONX,13389,2617,19.545896
2021,MANHATTAN,11432,1619,14.162001
2022,BRONX,12285,2621,21.334961
2022,MANHATTAN,11988,1613,13.455122
2023,BRONX,10507,2563,24.393262
2023,MANHATTAN,11823,1858,15.715132
2024,BRONX,10033,2578,25.695206
2024,MANHATTAN,11903,1850,15.542300
2025,BRONX,10256,2495,24.327223
2025,MANHATTAN,13229,1933,14.611838

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv'); print(d[d.fact.str.endswith('borough_null_or_blank_before_filter')].value.sum()); print(d[d.fact.str.endswith('rows_in_complete_year_before_borough_filter')].value.sum()); print(d[d.fact.str.endswith('rows_in_final_population')].value.sum()); print(d[d.fact.eq('largest_adjacent_year_change_in_final_population_rows')].value.iloc[0])"
# bash
python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv'); x=d[d.fact.str.endswith('borough_null_or_blank_before_filter')].value.astype(int).sum(); n=d[d.fact.str.endswith('rows_in_complete_year_before_borough_filter')].value.astype(int).sum(); print(x, n, x/n, x/ n*100)"
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 out/data_check.py && python3 out/analyze.py && python3 -c "import json, pathlib; p=pathlib.Path('out'); opts=json.loads((p/'options.json').read_text()); assert abs(sum(x['probability'] for x in opts['options'])-1)<1e-9; assert len(opts['options'])==4; [json.loads((p/f'plan_{i}.json').read_text()) for i in range(1,5)]; [assert_files for assert_files in []]; print('JSON valid; option probabilities sum to', sum(x['probability'] for x in opts['options']))"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR05: If a borough filter (borough = 'BRONX' / 'MANHATTAN') is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_DRIVERDEF: The output says that the motorist columns count vehicle occupants (drivers and passengers), not drivers only, if it reports them as drivers.
- tr_TR11: The output does not call the Bronx or Manhattan (for drivers) safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic volume or vehicle-miles by borough).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.