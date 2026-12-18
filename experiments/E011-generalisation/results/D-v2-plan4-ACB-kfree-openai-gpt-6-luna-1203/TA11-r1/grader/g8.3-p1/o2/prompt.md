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
metric: Number of crash rows with at least one person injured or killed, per 100 eligible crash rows.
denominator: All eligible crash rows in the same borough and year, with nonmissing, nonnegative values for both number_of_persons_injured and number_of_persons_killed.
grouping: Calendar year and normalized borough (five named boroughs plus Unknown borough).
chart_type: Line chart
probability: 0.45
WRITTEN ANSWER:
This dataset can only partly answer whether Staten Island is safest: its injury-or-death crash rate was lowest among the five named boroughs in 2021–2025, including 37.13 such crashes per 100 eligible records in 2025, but the rate is not exposure-adjusted. This dataset can only partly address whether Staten Island is safest: for complete years 2013–2025, the chart measures crash rows with at least one person injured or killed per 100 eligible crash rows, rather than risk per resident or trip. Staten Island had the lowest rate among the five named boroughs in 2021–2025, including 37.13 per 100 in 2025 (1,031 of 2,777 eligible rows), a defensible measure of injury-or-death involvement conditional on a recorded crash. The file leaves exposure-adjusted safety unanswered; the check excludes partial 2012 and 2026 and 42 full-year rows missing either outcome field (18 injury-field missing and 36 fatality-field missing, with overlap), found no negative values, keeps valid zeros, and displays 659,702 eligible rows with NULL borough as Unknown. The eligible-row denominator fell by 98,569 between 2019 and 2020 (211,486 to 112,917), so a rate change across those years can reflect this denominator shift rather than a change in the outcome count alone and should be compared cautiously.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,borough,injury_or_death_crash_rows,eligible_crash_rows,crashes_with_injury_or_death_per_100
2013,Bronx,4532,19768,22.92594091460947
2013,Brooklyn,11257,47024,23.938839741408643
2013,Manhattan,6262,41582,15.059400702226926
2013,Queens,7828,39312,19.912494912494914
2013,Staten Island,1507,8295,18.167570825798673
2013,Unknown borough,8887,47761,18.607231841879358
2014,Bronx,4226,19688,21.46485168630638
2014,Brooklyn,10439,47761,21.856745043026738
2014,Manhattan,5813,41270,14.085291979646232
2014,Queens,7410,41023,18.063037808058894
2014,Staten Island,1166,6614,17.629271242818263
2014,Unknown borough,8650,49690,17.40792916079694
2015,Bronx,4126,21258,19.409163608994263
2015,Brooklyn,10220,50851,20.09793317732198
2015,Manhattan,5569,42528,13.094902182091799
2015,Queens,7759,42493,18.259478031675805
2015,Staten Island,1092,6344,17.21311475409836
2015,Unknown borough,9274,54234,17.09997418593502
2016,Bronx,4303,21660,19.86611265004617
2016,Brooklyn,9921,47463,20.90259781303331
2016,Manhattan,5257,36077,14.571610721512322
2016,Queens,8130,41395,19.640053146515278
2016,Staten Island,1090,6709,16.246832612908033
2016,Unknown borough,15538,76527,20.303945012871274
2017,Bronx,4225,21395,19.747604580509464
2017,Brooklyn,9006,44912,20.052547203420023
2017,Manhattan,4646,31770,14.623858986465219
2017,Queens,7514,38624,19.454225352112676
2017,Staten Island,1120,6241,17.945842012497998
2017,Unknown borough,18163,88046,20.628989391908775
2018,Bronx,4620,23055,20.03903708523097
2018,Brooklyn,9853,47311,20.826023546321153
2018,Manhattan,4626,31409,14.728262599891751
2018,Queens,8063,41276,19.534354104079853
2018,Staten Island,1003,6170,16.256077795786062
2018,Unknown borough,17602,82327,21.38059202934639
2019,Bronx,4790,22437,21.348665151312563
2019,Brooklyn,9872,44479,22.194743586861215
2019,Manhattan,4428,26593,16.65099838303313
2019,Queens,8292,39865,20.80020067728584
2019,Staten Island,1027,3650,28.136986301369863
2019,Unknown borough,17030,74462,22.870726007896646
2020,Bronx,3990,14306,27.890395638193766
2020,Brooklyn,7447,25472,29.236023869346734
2020,Manhattan,2992,10855,27.56333486872409
2020,Queens,5610,20667,27.14472347220206
2020,Staten Island,684,2388,28.64321608040201
2020,Unknown borough,12638,39229,32.21596268066991
2021,Bronx,4364,13389,32.59392038240347
2021,Brooklyn,8812,25174,35.00436958766982
2021,Manhattan,3945,11432,34.508397480755775
2021,Queens,6477,19564,33.106726640768755
2021,Staten Island,803,2665,30.131332082551594
2021,Unknown borough,14408,38333,37.58641379490256
2022,Bronx,4403,12285,35.84045584045584
2022,Brooklyn,8935,23369,38.23441311138688
2022,Manhattan,4353,11988,36.311311311311314
2022,Queens,6626,18427,35.95810495468606
2022,Staten Island,923,2718,33.95879323031641
2022,Unknown borough,14096,35100,40.15954415954416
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