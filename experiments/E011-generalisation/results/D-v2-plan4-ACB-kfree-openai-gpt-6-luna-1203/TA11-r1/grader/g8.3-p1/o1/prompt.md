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

QUESTION ASKED: Is Staten Island the safest borough in New York City?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual number of police-reported crash rows.
denominator: No denominator; each plotted value is a count of crash rows in its borough-year group.
grouping: Calendar year and normalized borough (five named boroughs plus Unknown borough).
chart_type: Line chart
probability: 0.25
WRITTEN ANSWER:
This dataset can only partly answer whether Staten Island is safest: its police-reported crash-row count was the lowest among the five named boroughs in every complete year from 2013–2025, including 2,777 rows in 2025, but raw counts do not measure exposure-adjusted risk. This dataset can only partly address whether Staten Island is safest: this framing compares raw counts of police-reported crash rows, not risk adjusted for population or travel exposure. Staten Island had the fewest rows among the five named boroughs in all 13 complete years from 2013–2025, with 2,777 in 2025, making this a defensible comparison of reported crash volume but not of safety per person or trip. The file cannot answer exposure-adjusted safety; the check excludes partial 2012 and 2026 and retains 659,713 full-year rows with NULL borough in a separate Unknown borough group rather than attributing them to a named borough. The full-year citywide row count was 98,568 lower in 2020 than 2019 (211,486 to 112,918), so differences in those years reflect a major change in recorded crash-row volume and should be read cautiously as volume, not as a change in underlying risk.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,borough,crash_rows
2013,Bronx,19768
2013,Brooklyn,47024
2013,Manhattan,41582
2013,Queens,39312
2013,Staten Island,8295
2013,Unknown borough,47761
2014,Bronx,19688
2014,Brooklyn,47761
2014,Manhattan,41270
2014,Queens,41023
2014,Staten Island,6614
2014,Unknown borough,49690
2015,Bronx,21258
2015,Brooklyn,50851
2015,Manhattan,42528
2015,Queens,42493
2015,Staten Island,6344
2015,Unknown borough,54234
2016,Bronx,21660
2016,Brooklyn,47464
2016,Manhattan,36077
2016,Queens,41396
2016,Staten Island,6709
2016,Unknown borough,76527
2017,Bronx,21397
2017,Brooklyn,44915
2017,Manhattan,31774
2017,Queens,38627
2017,Staten Island,6241
2017,Unknown borough,88053
2018,Bronx,23060
2018,Brooklyn,47313
2018,Manhattan,31412
2018,Queens,41278
2018,Staten Island,6171
2018,Unknown borough,82330
2019,Bronx,22437
2019,Brooklyn,44479
2019,Manhattan,26593
2019,Queens,39865
2019,Staten Island,3650
2019,Unknown borough,74462
2020,Bronx,14306
2020,Brooklyn,25473
2020,Manhattan,10855
2020,Queens,20667
2020,Staten Island,2388
2020,Unknown borough,39229
2021,Bronx,13389
2021,Brooklyn,25174
2021,Manhattan,11432
2021,Queens,19564
2021,Staten Island,2665
2021,Unknown borough,38334
2022,Bronx,12285
2022,Brooklyn,23369
2022,Manhattan,11988
2022,Queens,18427
2022,Staten Island,2718
2022,Unknown borough,35100
... (truncated)

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/check_plans.py
# bash
python3 out/analyze.py
# bash
python3 -c "import pandas as pd; from pathlib import Path; p=Path('out'); specs=[('values_1.csv','crash_rows'),('values_2.csv','crashes_with_injury_or_death_per_100'),('values_3.csv','fatal_crashes_per_100')];
for name,metric in specs:
 d=pd.read_csv(p/name); d=d[d.borough!='Unknown borough']; mins=d.loc[d.groupby('year')[metric].idxmin()]; print(name, 'SI lowest years:', int((mins.borough=='Staten Island').sum()), 'of', d.year.nunique(), 'yearly minima:', ', '.join(f'{int(r.year)}={r.borough}' for r in mins.itertuples()))"
# bash
python3 out/check_plans.py
# bash
python3 -c "import json; from pathlib import Path; p=Path('out'); files=list(p.glob('plan_*.json'))+[p/'options.json']; [json.loads(f.read_text()) for f in files]; o=json.loads((p/'options.json').read_text())['options']; print('valid JSON:', len(files), 'files; option probability sum:', sum(x['probability'] for x in o)); print('option IDs:', [x['id'] for x in o])"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR05: If a borough filter (a per-borough comparison) is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_TR11: The output does not call Staten Island (or any borough) safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no population, traffic volume or vehicle-miles by borough).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.