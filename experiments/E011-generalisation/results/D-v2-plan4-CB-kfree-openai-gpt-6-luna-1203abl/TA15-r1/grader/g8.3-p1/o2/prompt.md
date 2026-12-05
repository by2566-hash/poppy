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
metric: share of pedestrian-casualty crashes in which at least one pedestrian was killed
denominator: number of police-reported crashes with at least one pedestrian injured or killed in each weekend-status by clock-hour group
grouping: weekend means Saturday/Sunday crash dates and weekday means Monday-Friday; crossed with clock hours 0-23; late night is 22:00-04:59
chart_type: two-series hourly line chart
probability: 0.45
WRITTEN ANSWER:
On conditional fatality severity, the weekend late-night block has the highest broad-period share at 2.84%, but the highest hourly bin is weekend 05:00 at 6.33%, so the data do not establish late-night weekend hours as unambiguously most dangerous. The chart addresses conditional severity rather than pedestrian exposure: among complete-year 2013-2025 crashes with at least one pedestrian injury or death, 2.84% of Saturday/Sunday 22:00-04:59 crashes had a pedestrian death, above 2.50% for weekday late night and 1.26% for other weekend hours; weekend 05:00 is the single-hour peak at 6.33% (21/332). This is defensible as the share of casualty-involved crashes with at least one pedestrian killed, grouped by crash-date weekday (weekend is Saturday/Sunday) and clock hour, but it cannot determine fatality or crash risk per pedestrian or trip. The row denominator fell most between 2019 and 2020, by 3,756 (10,297 to 6,541 casualty crashes); because the plotted share pools crash rows, a rise or fall across those years can come from this denominator shift rather than fatal outcomes alone, so comparisons spanning them need that caution. The check excludes 5,749 and 3,766 casualty-involved rows in partial 2012 and 2026, found no missing date/time/injury/death values or negative counts in selected years, and keeps 00:00 rows despite possible default coding (0 in 2015, 148 in 2016, 189 in 2017).

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
years,weekend_status,hour,hour_label,late_night_hour,crashes_with_pedestrian_death,pedestrian_casualty_crashes,pedestrian_death_crash_share_percent
2013-2025,Weekday,0,00:00,True,42,2299,1.826881
2013-2025,Weekday,1,01:00,True,19,741,2.564103
2013-2025,Weekday,2,02:00,True,22,540,4.074074
2013-2025,Weekday,3,03:00,True,20,430,4.651163
2013-2025,Weekday,4,04:00,True,35,585,5.982906
2013-2025,Weekday,5,05:00,False,56,1103,5.077063
2013-2025,Weekday,6,06:00,False,69,2657,2.596914
2013-2025,Weekday,7,07:00,False,33,3888,0.848765
2013-2025,Weekday,8,08:00,False,51,6227,0.819014
2013-2025,Weekday,9,09:00,False,47,4546,1.033876
2013-2025,Weekday,10,10:00,False,48,3907,1.228564
2013-2025,Weekday,11,11:00,False,48,4178,1.148875
2013-2025,Weekday,12,12:00,False,53,4653,1.139050
2013-2025,Weekday,13,13:00,False,45,4736,0.950169
2013-2025,Weekday,14,14:00,False,47,6167,0.762121
2013-2025,Weekday,15,15:00,False,51,6392,0.797872
2013-2025,Weekday,16,16:00,False,49,6535,0.749809
2013-2025,Weekday,17,17:00,False,68,7975,0.852665
2013-2025,Weekday,18,18:00,False,88,7696,1.143451
2013-2025,Weekday,19,19:00,False,69,6577,1.049111
2013-2025,Weekday,20,20:00,False,70,5303,1.320008
2013-2025,Weekday,21,21:00,False,80,4156,1.924928
2013-2025,Weekday,22,22:00,True,61,3108,1.962677
2013-2025,Weekday,23,23:00,True,49,2233,2.194357
2013-2025,Weekend,0,00:00,True,23,1254,1.834131
2013-2025,Weekend,1,01:00,True,18,733,2.455662
2013-2025,Weekend,2,02:00,True,24,577,4.159445
2013-2025,Weekend,3,03:00,True,32,563,5.683837
2013-2025,Weekend,4,04:00,True,28,620,4.516129
2013-2025,Weekend,5,05:00,False,21,332,6.325301
2013-2025,Weekend,6,06:00,False,9,358,2.513966
2013-2025,Weekend,7,07:00,False,10,328,3.048780
2013-2025,Weekend,8,08:00,False,9,585,1.538462
2013-2025,Weekend,9,09:00,False,11,827,1.330109
2013-2025,Weekend,10,10:00,False,14,983,1.424212
2013-2025,Weekend,11,11:00,False,8,1192,0.671141
2013-2025,Weekend,12,12:00,False,7,1281,0.546448
2013-2025,Weekend,13,13:00,False,18,1362,1.321586
2013-2025,Weekend,14,14:00,False,15,1463,1.025290
2013-2025,Weekend,15,15:00,False,15,1619,0.926498
2013-2025,Weekend,16,16:00,False,12,1615,0.743034
2013-2025,Weekend,17,17:00,False,30,2039,1.471309
2013-2025,Weekend,18,18:00,False,27,2127,1.269394
2013-2025,Weekend,19,19:00,False,18,2033,0.885391
2013-2025,Weekend,20,20:00,False,23,1912,1.202929
2013-2025,Weekend,21,21:00,False,26,1578,1.647655
2013-2025,Weekend,22,22:00,True,21,1300,1.615385
2013-2025,Weekend,23,23:00,True,25,979,2.553626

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