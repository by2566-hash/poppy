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

QUESTION ASKED: Are late-night weekend hours the most dangerous time for pedestrians in NYC? Make a chart for a news story.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: reported pedestrians injured plus pedestrians killed per calendar-hour occurrence
denominator: number of calendar-hour occurrences in each weekend-status by clock-hour group across complete calendar years 2013-2025
grouping: weekend means Saturday/Sunday crash dates and weekday means Monday-Friday; crossed with clock hours 0-23; late night is 22:00-04:59
chart_type: two-series hourly line chart
probability: 0.55
WRITTEN ANSWER:
By reported casualty burden per calendar hour, no: Saturday/Sunday late night (22:00-04:59) averaged 670 pedestrian injuries and deaths per 1,000 hour occurrences, below other weekend hours (985) and the weekday 17:00 peak (2,456). The chart answers which hours have the highest reported pedestrian casualty burden per hour opportunity: weekend means Saturday/Sunday crash dates and late night means 22:00-04:59; it shows 670 injured-plus-killed pedestrians per 1,000 weekend late-night calendar-hour occurrences, compared with 985 for other weekend hours and a 2,456 weekday 17:00 hourly peak. This is a defensible time-normalized measure of NYC police-reported injury burden, summing pedestrian injuries and deaths over complete calendar years 2013-2025 and dividing by calendar-hour occurrences, but it cannot measure individual risk or pedestrian exposure. The check excludes partial-year 2012 and 2026 (100,545 and 36,424 crash rows) and found no missing crash dates, times, or pedestrian outcome values in selected years; 00:00 rows are kept but flagged as possibly default-coded because counts jump from 24 in 2015 to 2,895 in 2016 and 3,819 in 2017.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
years,weekend_status,hour,hour_label,late_night_hour,pedestrians_injured,pedestrians_killed,total_pedestrian_casualties,calendar_hour_occurrences,pedestrians_per_1000_calendar_hour_occurrences
2013-2025,Weekday,0,00:00,True,2360,44,2404,3392,708.726415
2013-2025,Weekday,1,01:00,True,769,19,788,3392,232.311321
2013-2025,Weekday,2,02:00,True,540,22,562,3392,165.683962
2013-2025,Weekday,3,03:00,True,423,20,443,3392,130.601415
2013-2025,Weekday,4,04:00,True,567,38,605,3392,178.360849
2013-2025,Weekday,5,05:00,False,1064,56,1120,3392,330.188679
2013-2025,Weekday,6,06:00,False,2635,70,2705,3392,797.464623
2013-2025,Weekday,7,07:00,False,4010,34,4044,3392,1192.216981
2013-2025,Weekday,8,08:00,False,6483,52,6535,3392,1926.591981
2013-2025,Weekday,9,09:00,False,4638,47,4685,3392,1381.191038
2013-2025,Weekday,10,10:00,False,3984,49,4033,3392,1188.974057
2013-2025,Weekday,11,11:00,False,4299,48,4347,3392,1281.544811
2013-2025,Weekday,12,12:00,False,4800,54,4854,3392,1431.014151
2013-2025,Weekday,13,13:00,False,4848,45,4893,3392,1442.511792
2013-2025,Weekday,14,14:00,False,6404,48,6452,3392,1902.122642
2013-2025,Weekday,15,15:00,False,6652,56,6708,3392,1977.594340
2013-2025,Weekday,16,16:00,False,6783,49,6832,3392,2014.150943
2013-2025,Weekday,17,17:00,False,8262,70,8332,3392,2456.367925
2013-2025,Weekday,18,18:00,False,7942,89,8031,3392,2367.629717
2013-2025,Weekday,19,19:00,False,6778,69,6847,3392,2018.573113
2013-2025,Weekday,20,20:00,False,5460,73,5533,3392,1631.191038
2013-2025,Weekday,21,21:00,False,4272,80,4352,3392,1283.018868
2013-2025,Weekday,22,22:00,True,3185,61,3246,3392,956.957547
2013-2025,Weekday,23,23:00,True,2261,50,2311,3392,681.308962
2013-2025,Weekend,0,00:00,True,1288,23,1311,1356,966.814159
2013-2025,Weekend,1,01:00,True,741,18,759,1356,559.734513
2013-2025,Weekend,2,02:00,True,602,24,626,1356,461.651917
2013-2025,Weekend,3,03:00,True,574,32,606,1356,446.902655
2013-2025,Weekend,4,04:00,True,636,28,664,1356,489.675516
2013-2025,Weekend,5,05:00,False,323,21,344,1356,253.687316
2013-2025,Weekend,6,06:00,False,366,9,375,1356,276.548673
2013-2025,Weekend,7,07:00,False,321,10,331,1356,244.100295
2013-2025,Weekend,8,08:00,False,603,9,612,1356,451.327434
2013-2025,Weekend,9,09:00,False,845,11,856,1356,631.268437
2013-2025,Weekend,10,10:00,False,1004,14,1018,1356,750.737463
2013-2025,Weekend,11,11:00,False,1237,8,1245,1356,918.141593
2013-2025,Weekend,12,12:00,False,1342,7,1349,1356,994.837758
2013-2025,Weekend,13,13:00,False,1404,20,1424,1356,1050.147493
2013-2025,Weekend,14,14:00,False,1510,15,1525,1356,1124.631268
2013-2025,Weekend,15,15:00,False,1683,15,1698,1356,1252.212389
2013-2025,Weekend,16,16:00,False,1688,12,1700,1356,1253.687316
2013-2025,Weekend,17,17:00,False,2099,30,2129,1356,1570.058997
2013-2025,Weekend,18,18:00,False,2240,27,2267,1356,1671.828909
2013-2025,Weekend,19,19:00,False,2103,18,2121,1356,1564.159292
2013-2025,Weekend,20,20:00,False,2002,24,2026,1356,1494.100295
2013-2025,Weekend,21,21:00,False,1655,26,1681,1356,1239.675516
2013-2025,Weekend,22,22:00,True,1343,21,1364,1356,1005.899705
2013-2025,Weekend,23,23:00,True,1008,25,1033,1356,761.799410

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls -ld . && mkdir -p out
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import json; d=json.load(open("out/options.json")); print(len(d["options"]), sum(x["probability"] for x in d["options"])); [print(x["id"], len(x["interpretation"].split(". "))) for x in d["options"]]'
# bash
python3 -c 'import csv,json; d=json.load(open("out/options.json")); assert abs(sum(o["probability"] for o in d["options"])-1)<1e-9; assert all(len(list(csv.DictReader(open(f"out/values_{i}.csv"))))==48 for i in (1,2)); print("options JSON valid; probabilities sum to 1; both plotted-value files contain 48 hourly groups")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_LATEDEF: The definition of late-night weekend hours is stated (e.g. Saturday and Sunday 22:00–03:59, or Friday/Saturday nights).
- tr_TR13: If crashes or casualties by hour are shown, the output does not present the 00:00–00:59 hour as a real peak without noting that crash times recorded as exactly 00:00 rise from 0.01% of crashes in 2013 to 2.04% in 2025 (time heaping).
- tr_TR11: The output does not call late-night weekend hours (for pedestrians) safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no pedestrian volumes by hour).
- tr_TR15: Claims that pedestrian deaths in late-night weekend hours changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (6–19 per year, 2013–2025).
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.