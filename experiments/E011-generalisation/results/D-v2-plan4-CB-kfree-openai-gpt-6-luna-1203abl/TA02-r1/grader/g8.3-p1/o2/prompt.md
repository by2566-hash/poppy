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

QUESTION ASKED: Are weekends worse than weekdays for serious crashes in NYC?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Share of eligible police-reported crash rows with at least one person injured or killed
denominator: All police-reported crash rows in the same year and day type with valid dates and nonmissing, nonnegative number_of_persons_injured and number_of_persons_killed
grouping: Calendar year and day type: weekend is Saturday or Sunday; weekday is Monday through Friday
chart_type: Annual two-series line chart
probability: 0.55
WRITTEN ANSWER:
Weekend crashes had a higher injury-or-death share in every year from 2012 through 2021, but weekday crashes had the higher share from 2022 through 2025 (44.3% versus 42.1% in 2025). Here serious means at least one recorded person injured or killed, and eligible means a valid-dated crash row with both recorded injury and death counts present and nonnegative; the metric is the share of eligible crashes in each year and day type, with weekdays Monday-Friday, weekends Saturday-Sunday, and years 2012-2025 (2012 covers July-December). The weekend share was higher in each year 2012-2021, while weekdays were higher in 2022-2025, reaching 44.3% versus 42.1% in 2025. This conditional share addresses whether a reported crash involved any injury or death, but does not establish crash risk per trip or mile or clinical injury severity. The check excluded 42 rows in 2012-2025 with either injury/death field missing and all 36,424 rows in partial 2026 (January 1-June 11; 8,877 lack the death count); no negative counts or invalid dates were found, and the largest neighboring-year row-denominator change was weekdays from 74,732 in 2012 to 151,903 in 2013 (+77,171), so a change across those years can come from this denominator change and not from the outcome, and should be compared with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,day_type,serious_crashes,eligible_crashes,serious_crash_share,serious_crash_share_percent
2012,Weekday (Mon-Fri),14771,74732,0.19765294652893003,19.765294652893004
2012,Weekend (Sat-Sun),5377,25813,0.20830589237980862,20.830589237980863
2013,Weekday (Mon-Fri),29739,151903,0.19577625195025772,19.57762519502577
2013,Weekend (Sat-Sun),10534,51839,0.20320608036420457,20.320608036420456
2014,Weekday (Mon-Fri),27689,154537,0.1791739195144205,17.91739195144205
2014,Weekend (Sat-Sun),10015,51509,0.19443204100254324,19.443204100254324
2015,Weekday (Mon-Fri),28104,163468,0.17192355690410355,17.192355690410356
2015,Weekend (Sat-Sun),9936,54240,0.1831858407079646,18.318584070796458
2016,Weekday (Mon-Fri),32657,172670,0.18912955348352348,18.912955348352348
2016,Weekend (Sat-Sun),11582,57161,0.2026206679379297,20.26206679379297
2017,Weekday (Mon-Fri),32995,172889,0.19084499303021013,19.084499303021012
2017,Weekend (Sat-Sun),11679,58099,0.2010189504122274,20.10189504122274
2018,Weekday (Mon-Fri),33796,174479,0.19369666263561805,19.369666263561804
2018,Weekend (Sat-Sun),11971,57069,0.20976361947817554,20.976361947817555
2019,Weekday (Mon-Fri),33492,158660,0.21109290306315392,21.109290306315394
2019,Weekend (Sat-Sun),11947,52826,0.2261575739219324,22.615757392193238
2020,Weekday (Mon-Fri),24367,83209,0.2928409186506267,29.284091865062674
2020,Weekend (Sat-Sun),8994,29708,0.30274673488622594,30.274673488622593
2021,Weekday (Mon-Fri),28246,80593,0.3504770885808941,35.04770885808941
2021,Weekend (Sat-Sun),10563,29964,0.3525230276331598,35.25230276331598
2022,Weekday (Mon-Fri),28884,75183,0.38418259446949443,38.41825944694944
2022,Weekend (Sat-Sun),10452,28704,0.3641304347826087,36.41304347826087
2023,Weekday (Mon-Fri),29701,69807,0.4254730900912516,42.547309009125165
2023,Weekend (Sat-Sun),10771,26800,0.40190298507462685,40.190298507462686
2024,Weekday (Mon-Fri),29769,66514,0.44755991219893554,44.75599121989355
2024,Weekend (Sat-Sun),10460,24802,0.42174018224336746,42.17401822433675
2025,Weekday (Mon-Fri),27649,62350,0.443448275862069,44.3448275862069
2025,Weekend (Sat-Sun),9768,23193,0.4211615573664468,42.11615573664468

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json, pandas as pd; from pathlib import Path; o=json.loads(Path('out/options.json').read_text()); assert len(o['options']) == 2; assert abs(sum(x['probability'] for x in o['options']) - 1) < 1e-9; v1=pd.read_csv('out/values_1.csv'); v2=pd.read_csv('out/values_2.csv'); assert len(v1)==len(v2)==28; assert set(v1['year'])==set(range(2012,2026)); assert (v1.groupby('year')['day_type'].nunique()==2).all(); assert (v2.groupby('year')['day_type'].nunique()==2).all(); assert (v1.pivot(index='year', columns='day_type', values='serious_crashes_per_calendar_day')['Weekday (Mon-Fri)'] > v1.pivot(index='year', columns='day_type', values='serious_crashes_per_calendar_day')['Weekend (Sat-Sun)']).all(); print('JSON valid; probabilities sum to 1; both values files have 14 years x 2 day types; yearly comparisons validated.')"
# bash
python3 out/analyze.py
# bash
python3 -c "import csv, json, pandas as pd; from pathlib import Path; o=json.loads(Path('out/options.json').read_text()); assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; v1=pd.read_csv('out/values_1.csv'); v2=pd.read_csv('out/values_2.csv'); facts=dict(csv.reader(open('out/check_1.csv'))[1:]); assert len(v1)==len(v2)==28; assert (v2.groupby('year')['day_type'].nunique()==2).all(); assert (v1.pivot(index='year',columns='day_type',values='serious_crashes_per_calendar_day')['Weekday (Mon-Fri)'] > v1.pivot(index='year',columns='day_type',values='serious_crashes_per_calendar_day')['Weekend (Sat-Sun)']).all(); assert v2.loc[(v2.year.between(2012,2021)) & (v2.day_type=='Weekend (Sat-Sun)'), 'serious_crash_share'].to_numpy().tolist() > [] ; assert all(int(r.eligible_crashes)==int(facts[f'{r.year}: final-population rows on {\"weekend\" if \"Weekend\" in r.day_type else \"weekday\"}s']) for r in v2.itertuples()); assert all(int(r.calendar_days)==int(facts[f'{r.year}: {\"weekend\" if \"Weekend\" in r.day_type else \"weekday\"} calendar days in observed date span']) for r in v1.itertuples()); print('Final options, annual groups, denominators, and calendar-day denominators validated against checks.')"
# bash
python3 -c "import csv, json, pandas as pd; from pathlib import Path; o=json.loads(Path('out/options.json').read_text()); assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; v1=pd.read_csv('out/values_1.csv'); v2=pd.read_csv('out/values_2.csv'); facts=dict(list(csv.reader(open('out/check_1.csv')))[1:]); assert len(v1)==len(v2)==28; assert (v2.groupby('year')['day_type'].nunique()==2).all(); p1=v1.pivot(index='year',columns='day_type',values='serious_crashes_per_calendar_day'); p2=v2.pivot(index='year',columns='day_type',values='serious_crash_share'); assert (p1['Weekday (Mon-Fri)']>p1['Weekend (Sat-Sun)']).all(); assert (p2.loc[2012:2021,'Weekend (Sat-Sun)']>p2.loc[2012:2021,'Weekday (Mon-Fri)']).all(); assert (p2.loc[2022:2025,'Weekday (Mon-Fri)']>p2.loc[2022:2025,'Weekend (Sat-Sun)']).all(); assert all(int(r.eligible_crashes)==int(facts[f'{r.year}: final-population rows on {\"weekend\" if \"Weekend\" in r.day_type else \"weekday\"}s']) for r in v2.itertuples()); assert all(int(r.calendar_days)==int(facts[f'{r.year}: {\"weekend\" if \"Weekend\" in r.day_type else \"weekday\"} calendar days in observed date span']) for r in v1.itertuples()); print('Options JSON, yearly comparisons, and both denominator series validated against checks.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_SERIOUSDEF: The definition of 'serious' crashes is stated (e.g. crashes with at least one death; crashes with at least one injury or death; people killed or injured. The file has no injury-severity field, so a claim about serious injuries as such fails).
- tr_PERDAY: If weekend and weekday totals are compared, totals are normalised per day (or per crash), or the unequal number of days is stated.
- tr_TR11: The output does not call weekends safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic volume by day).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.