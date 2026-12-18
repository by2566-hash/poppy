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
metric: Number of crash rows with at least one person killed, per 100 eligible crash rows.
denominator: All eligible crash rows in the same borough and year, with a nonmissing, nonnegative number_of_persons_killed value.
grouping: Calendar year and normalized borough (five named boroughs plus Unknown borough).
chart_type: Line chart
probability: 0.3
WRITTEN ANSWER:
This dataset can only partly answer whether Staten Island is safest: Staten Island had the lowest fatal-crash rate among the five named boroughs in only 3 of 13 complete years, including 0.18 fatal crashes per 100 eligible records in 2025, so this measure does not identify it as consistently lowest. This dataset can only partly address whether Staten Island is safest: for complete years 2013–2025, this chart counts crash rows with at least one person killed per 100 eligible crash rows, not fatalities relative to population or travel exposure. Staten Island had the lowest fatal-crash rate among the five named boroughs in only 3 of the 13 complete years (2013, 2023, and 2025), including 0.18 per 100 eligible records in 2025 (5 of 2,777), making fatal-crash involvement a defensible but narrower severe-outcome framing. The file cannot establish exposure-adjusted safety; the check excludes partial 2012 and 2026 and 36 full-year rows missing the fatality-count field, found no negative values, retains zero counts, and displays 659,705 eligible rows with NULL borough as Unknown. The eligible-row denominator fell by 98,569 between 2019 and 2020 (211,486 to 112,917), so a rate change across those years can reflect this denominator shift rather than a change in the fatal-crash count alone and should be compared cautiously.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,borough,fatal_crash_rows,eligible_crash_rows,fatal_crashes_per_100
2013,Bronx,32,19768,0.16187778227438285
2013,Brooklyn,63,47024,0.13397414086423953
2013,Manhattan,39,41582,0.09379058246356596
2013,Queens,66,39312,0.16788766788766787
2013,Staten Island,4,8295,0.04822182037371911
2013,Unknown borough,80,47761,0.16750068047151442
2014,Bronx,19,19688,0.09650548557496952
2014,Brooklyn,66,47761,0.1381880613889994
2014,Manhattan,35,41270,0.0848073661255149
2014,Queens,48,41023,0.11700753235989567
2014,Staten Island,10,6614,0.15119443604475355
2014,Unknown borough,74,49690,0.1489233246125981
2015,Bronx,25,21258,0.11760278483394487
2015,Brooklyn,67,50851,0.13175748756169986
2015,Manhattan,22,42528,0.051730624529721596
2015,Queens,48,42493,0.11295978161108888
2015,Staten Island,11,6344,0.1733921815889029
2015,Unknown borough,62,54234,0.11431943061548107
2016,Bronx,19,21660,0.08771929824561403
2016,Brooklyn,34,47463,0.07163474706613572
2016,Manhattan,34,36077,0.09424286941818888
2016,Queens,31,41395,0.07488827153037807
2016,Staten Island,9,6709,0.1341481591891489
2016,Unknown borough,108,76527,0.1411266611784076
2017,Bronx,17,21395,0.07945781724702033
2017,Brooklyn,40,44912,0.08906305664410402
2017,Manhattan,26,31771,0.08183563627207202
2017,Queens,36,38624,0.0932062966031483
2017,Staten Island,8,6241,0.12818458580355713
2017,Unknown borough,114,88048,0.12947483190986733
2018,Bronx,21,23055,0.09108653220559532
2018,Brooklyn,38,47312,0.08031788975312817
2018,Manhattan,20,31409,0.06367601642841224
2018,Queens,53,41277,0.12840080432201953
2018,Staten Island,7,6170,0.11345218800648298
2018,Unknown borough,89,82327,0.108105481798195
2019,Bronx,11,22437,0.04902616214288898
2019,Brooklyn,58,44479,0.1303986150767778
2019,Manhattan,24,26593,0.09024931372917686
2019,Queens,41,39865,0.10284710899285088
2019,Staten Island,4,3650,0.1095890410958904
2019,Unknown borough,100,74462,0.13429668824366792
2020,Bronx,23,14306,0.1607717041800643
2020,Brooklyn,48,25472,0.1884422110552764
2020,Manhattan,21,10855,0.19345923537540305
2020,Queens,42,20667,0.20322252866889243
2020,Staten Island,8,2388,0.33500837520938026
2020,Unknown borough,112,39229,0.28550307170715544
2021,Bronx,22,13389,0.1643139890955262
2021,Brooklyn,54,25174,0.21450703106379598
2021,Manhattan,25,11432,0.21868439468159553
2021,Queens,31,19564,0.15845430382334902
2021,Staten Island,6,2665,0.225140712945591
2021,Unknown borough,149,38334,0.38868889236708926
2022,Bronx,33,12285,0.2686202686202686
2022,Brooklyn,48,23369,0.20540031665882152
2022,Manhattan,23,11988,0.19185852519185853
2022,Queens,31,18427,0.1682313995767081
2022,Staten Island,6,2718,0.22075055187637968
2022,Unknown borough,139,35100,0.396011396011396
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