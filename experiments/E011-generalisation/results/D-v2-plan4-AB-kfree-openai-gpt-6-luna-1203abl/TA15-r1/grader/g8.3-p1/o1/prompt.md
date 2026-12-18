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
metric: total pedestrian casualties, defined as the sum of reported pedestrian injuries and deaths
denominator: none; aggregate count of people reported injured or killed
grouping: weekday by recorded crash hour; weekend means Saturday or Sunday by calendar date; late night means 22:00–05:59 by recorded hour, with the day assigned by the crash date
chart_type: weekday-by-hour heatmap of aggregate pedestrian casualty counts
probability: 0.46
WRITTEN ANSWER:
The data cannot establish pedestrian risk, but reported pedestrian casualties peak at Tuesday 17:00 (1,738), while the defined Saturday/Sunday 22:00–05:59 cells total 6,707. This file answers only part of the question: without pedestrian exposure, it cannot establish whether risk per person or walking trip is highest during late-night weekend hours. Across complete 2013–2025 years, each heatmap cell counts reported pedestrian injuries plus deaths by crash-date weekday and recorded hour (weekend is Saturday/Sunday; late night is 22:00–05:59); the largest cell is Tuesday 17:00 with 1,738 casualties, and the outlined weekend-late-night cells total 6,707 versus 123,019 in all other cells. These counts are defensible for locating reported harm burden, but leave exposure-adjusted danger unanswered. The plan excludes partial years 2012 (July 1–December 31) and 2026 (January 1–June 11); among complete-year rows, 0 dates are null or checked sentinels and 0 times or required pedestrian counts are missing, so none are dropped for those fields, while 23,787 midnight-time rows (1.1%) are retained as valid although they may be defaulted.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
weekday_name,weekday,hour,hour_label,pedestrian_injuries,pedestrian_deaths,pedestrian_casualties
Monday,0,0,00:00,441.0,13.0,454.0
Monday,0,1,01:00,170.0,6.0,176.0
Monday,0,2,02:00,129.0,8.0,137.0
Monday,0,3,03:00,89.0,2.0,91.0
Monday,0,4,04:00,134.0,9.0,143.0
Monday,0,5,05:00,230.0,8.0,238.0
Monday,0,6,06:00,586.0,14.0,600.0
Monday,0,7,07:00,760.0,8.0,768.0
Monday,0,8,08:00,1193.0,10.0,1203.0
Monday,0,9,09:00,884.0,9.0,893.0
Monday,0,10,10:00,786.0,10.0,796.0
Monday,0,11,11:00,780.0,8.0,788.0
Monday,0,12,12:00,888.0,16.0,904.0
Monday,0,13,13:00,937.0,12.0,949.0
Monday,0,14,14:00,1182.0,8.0,1190.0
Monday,0,15,15:00,1315.0,7.0,1322.0
Monday,0,16,16:00,1309.0,13.0,1322.0
Monday,0,17,17:00,1585.0,16.0,1601.0
Monday,0,18,18:00,1475.0,15.0,1490.0
Monday,0,19,19:00,1233.0,15.0,1248.0
Monday,0,20,20:00,1004.0,9.0,1013.0
Monday,0,21,21:00,740.0,16.0,756.0
Monday,0,22,22:00,547.0,14.0,561.0
Monday,0,23,23:00,376.0,8.0,384.0
Tuesday,1,0,00:00,398.0,7.0,405.0
Tuesday,1,1,01:00,115.0,7.0,122.0
Tuesday,1,2,02:00,73.0,2.0,75.0
Tuesday,1,3,03:00,60.0,3.0,63.0
Tuesday,1,4,04:00,95.0,5.0,100.0
Tuesday,1,5,05:00,211.0,11.0,222.0
Tuesday,1,6,06:00,534.0,23.0,557.0
Tuesday,1,7,07:00,800.0,3.0,803.0
Tuesday,1,8,08:00,1326.0,13.0,1339.0
Tuesday,1,9,09:00,1002.0,14.0,1016.0
Tuesday,1,10,10:00,801.0,10.0,811.0
Tuesday,1,11,11:00,890.0,10.0,900.0
Tuesday,1,12,12:00,920.0,9.0,929.0
Tuesday,1,13,13:00,916.0,7.0,923.0
Tuesday,1,14,14:00,1242.0,13.0,1255.0
Tuesday,1,15,15:00,1285.0,14.0,1299.0
Tuesday,1,16,16:00,1387.0,7.0,1394.0
Tuesday,1,17,17:00,1721.0,17.0,1738.0
Tuesday,1,18,18:00,1707.0,15.0,1722.0
Tuesday,1,19,19:00,1455.0,10.0,1465.0
Tuesday,1,20,20:00,1192.0,14.0,1206.0
Tuesday,1,21,21:00,880.0,16.0,896.0
Tuesday,1,22,22:00,561.0,10.0,571.0
Tuesday,1,23,23:00,411.0,10.0,421.0
Wednesday,2,0,00:00,479.0,9.0,488.0
Wednesday,2,1,01:00,144.0,2.0,146.0
Wednesday,2,2,02:00,91.0,6.0,97.0
Wednesday,2,3,03:00,81.0,3.0,84.0
Wednesday,2,4,04:00,89.0,7.0,96.0
Wednesday,2,5,05:00,206.0,8.0,214.0
Wednesday,2,6,06:00,502.0,11.0,513.0
Wednesday,2,7,07:00,806.0,6.0,812.0
Wednesday,2,8,08:00,1361.0,7.0,1368.0
Wednesday,2,9,09:00,885.0,7.0,892.0
Wednesday,2,10,10:00,782.0,9.0,791.0
Wednesday,2,11,11:00,877.0,8.0,885.0
... (truncated)

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py && python3 out/analyze.py
# bash
python3 -c 'import csv,json,pathlib; p=pathlib.Path("out"); o=json.loads((p/"options.json").read_text()); assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; [json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2,3)]; [(lambda r: (len(r)==168, r[0]))(list(csv.DictReader((p/f"values_{i}.csv").open()))) for i in (1,2,3)]; print("JSON valid; three value files each contain 168 weekday-hour cells; probabilities sum to 1.")'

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