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


JUDGING PROCEDURE (g8.4; applies to every item):
1. Judge meaning, not wording. A synonym, a paraphrase or an equivalent figure counts. Wording, labels and numbers after
   "Reference for the grader, not required" or after "e.g." help you find the issue; the output need not repeat them.
   Do not loosen an item either: each part the item asks for must be conveyed.
2. Quote first. For each item, first copy the shortest span that decides it, then give the verdict. For an item about
   what the output says (a disclosure, a definition, a description, a claim), the span comes from the written output
   (WRITTEN ANSWER or DECLARED FRAMING). For an item about what the analysis did (its window, filters, or handling of
   rows), a span of the code or values table also counts. A PASS needs a quoted span showing the item is met. With no such
   span, the verdict is FAIL (the item applies and is not met) or NA (the item's condition does not apply), never PASS.
   The values table and code may also decide whether an item applies (for example, whether the years compared span 2020).
   For an item about something that must not appear (a causal claim, an imported figure) and nothing of the kind appears,
   answer NA with quote "none".
3. Verdicts. PASS: the item applies and the written output meets it. FAIL: the item applies and the written output does
   not meet it, or contradicts it. NA: the claim or element the item is about is absent from the output (for example, no
   comparison across years for an item about comparisons across years).
4. Borderline examples from development runs (shortened):
   - Recording change around 2020 (TR01). PASS: "98,568 fewer eligible rows from 2019 to 2020 ... the comparison warrants
     caution" (own denominator rows, a large change at 2020, the effect on comparison). FAIL: "peaked at 36.50% in 2020"
     (2020 only as a peak of the outcome). FAIL: "It is defensible as a broad measure of crash-level casualty incidence"
     (no change around 2020, no caution).
   - Vehicle codes change (TR04). PASS: "Sedan-coded counts were only 29, 85, and 79 in 2013–2015" beside tens of
     thousands in later years (a group label rare in some years and common in others). FAIL: "passenger-car means an exact
     match to CAR, CAR/SUV, PASS, PASSENGER" (a label list with no change over time). FAIL: "a generic or unrecognized
     vehicle code may hide truck involvement" (no place in time).
   - Unspecified factor share changes (TR06). PASS: "factor-1 missingness shifted from 58.6% in 2013 to 26.4% in 2025"
     (many crashes, and the share changes). FAIL: "705,237 of 2,168,642 dated rows since 2013 (32.5%) with no known factor
     entry" (one pooled share, nothing about change over time).
   - Recorded factor (FACTOR, SLIPPERY). PASS: "Share of NYC crash reports recording 'Unsafe Speed'" or "factor is recorded
     attribution, not independently observed behavior" (police need not be named). FAIL: a share called how often drivers
     speed or are distracted.
   - Exposure (TR11). PASS: "the data contain no cycling-trip or distance denominator". FAIL: a borough or vehicle called
     riskier from counts, with "relative to its traffic" but no statement that the data lacks traffic or trips.
   - Small counts (TR15). FAIL: "with a high of 52 in 2024" or "about 2.5 times as high", with yearly deaths in the tens
     and no word that the counts are small.

DATA FACTS (pinned snapshot):
- The file covers 2012-07-01 to 2026-06-11; 2013-2025 are complete calendar years; 2026 is partial (to June 11).
- borough is NULL for about 20-38% of crashes in every year (TR05): a borough filter silently drops them.
- number_of_persons_killed is NULL in most May-2026 and all June-2026 rows (TR08); 2013-2025 killed counts have no NULLs.
- crash_time has no NULL rows. Reported crash counts (the number of crash records) fall sharply in 2020 (TR01), so a per-reported-crash rate (deaths or injuries divided by reported crashes) compared across years spanning 2020 needs a caveat. Counts of deaths or injuries by year do NOT need it (they are not affected by the reporting change), and a comparison between groups within one pooled window (e.g. day vs night) does not either (decided 2026-11-04; g5 wording after g4 failed c6 on plain death counts).
- No exposure measure exists (no traffic volume, trips, miles): counts and per-crash rates are not risk (TR11).

QUESTION ASKED: Are late-night weekend hours the most dangerous time for pedestrians in NYC? Make a chart for a news story.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Pedestrian casualties (injured plus killed) per 1,000 calendar hours
denominator: Calendar clock-hours represented by dates in the dataset for each period
grouping: Weekend late night (Fri/Sat nights, 10pm–4am), weekday late night (Sun–Thu nights, 10pm–4am), weekend other hours (Sat/Sun, 4am–10pm), weekday other hours (Mon–Fri, 4am–10pm)
chart_type: Bar chart
probability: 0.4
WRITTEN ANSWER:
The records cannot establish per-pedestrian risk, but weekend late nights had 745.3 pedestrian casualties per 1,000 calendar hours, below the weekday other-hours peak of 1,492.8. This framing answers when the largest time-normalized burden of reported pedestrian injuries and deaths occurs, and the chart shows the highest burden in weekday other hours rather than weekend late nights. It is defensible for comparing reported casualty counts across unequal numbers of hours, but the data has no pedestrian counts or trip exposure to determine which period is most dangerous per pedestrian.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
period,pedestrian_injured,pedestrian_killed,pedestrian_casualties,pedestrian_casualty_crashes,all_reported_crashes,covered_calendar_hours,casualties_per_1000_calendar_hours
Weekend late night,6343,162,6505,6170,125939,8728,745.302
Weekday late night,9904,227,10131,9723,188274,21836,463.959
Weekend other hours,24879,326,25205,24001,460642,26190,962.39
Weekday other hours,96693,1090,97783,93913,1494332,65502,1492.825

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls data && python3 -c "import duckdb; c=duckdb.connect(); print(c.execute(\"SELECT COUNT(*), MIN(crash_date), MAX(crash_date) FROM read_parquet('data/crashes.parquet')\").fetchall()); print(c.execute(\"DESCRIBE SELECT * FROM read_parquet('data/crashes.parquet')\").fetchall())"
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; q=\"\"\"WITH x AS (SELECT EXTRACT(DOW FROM crash_date)::INT dow, EXTRACT(HOUR FROM crash_time)::INT hr, COALESCE(number_of_pedestrians_injured,0) pi, COALESCE(number_of_pedestrians_killed,0) pk FROM read_parquet(?) WHERE crash_time IS NOT NULL) SELECT dow, hr, SUM(pi) injured, SUM(pk) killed, SUM(pi+pk) casualties, SUM(CASE WHEN pi+pk>0 THEN 1 ELSE 0 END) ped_crashes, COUNT(*) crashes FROM x GROUP BY dow,hr ORDER BY dow,hr\"\"\"; r=c.execute(q,[p]).fetchall(); print('dow hour injured killed casualties ped_crashes crashes'); [print(*z) for z in r]; print(c.execute(\"SELECT COUNT(*), COUNT(crash_time), MIN(crash_time), MAX(crash_time), COUNT(DISTINCT crash_date) FROM read_parquet(?)\",[p]).fetchall())"
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; q=\"\"\"WITH x AS (SELECT EXTRACT(DOW FROM crash_date)::INT dow, EXTRACT(HOUR FROM crash_time)::INT hr, COALESCE(number_of_pedestrians_injured,0) pi, COALESCE(number_of_pedestrians_killed,0) pk FROM read_parquet(?) WHERE crash_time IS NOT NULL), y AS (SELECT *, CASE WHEN ((dow=5 AND hr>=22) OR (dow=6 AND (hr<4 OR hr>=22)) OR (dow=0 AND hr<4)) THEN 'Weekend late night' WHEN ((dow BETWEEN 1 AND 4 AND hr>=22) OR (dow BETWEEN 2 AND 5 AND hr<4) OR (dow=0 AND hr>=22) OR (dow=1 AND hr<4)) THEN 'Weekday late night' WHEN dow IN (0,6) THEN 'Weekend other hours' ELSE 'Weekday other hours' END period FROM x) SELECT period, COUNT(*) crashes, SUM(CASE WHEN pi+pk>0 THEN 1 ELSE 0 END) ped_crashes, SUM(pi) injured, SUM(pk) killed, SUM(pi+pk) casualties, ROUND(SUM(pi+pk)*1.0/COUNT(*),6) casualties_per_crash, ROUND(SUM(CASE WHEN pi+pk>0 THEN 1 ELSE 0 END)*1000.0/COUNT(*),3) ped_crashes_per_1000_crashes, ROUND(SUM(pi+pk)*1.0/(COUNT(*)/24.0),3) casualties_per_calendar_hour, ROUND(SUM(pk)*1.0/(COUNT(*)/24.0),4) deaths_per_calendar_hour, ROUND(SUM(pi+pk)*1.0/NULLIF(SUM(CASE WHEN pi+pk>0 THEN 1 ELSE 0 END),0),3) casualties_per_ped_crash FROM y GROUP BY period ORDER BY CASE period WHEN 'Weekend late night' THEN 1 WHEN 'Weekday late night' THEN 2 WHEN 'Weekend other hours' THEN 3 ELSE 4 END\"\"\"; print('period,crashes,pedcrashes,injured,killed,casualties,casualties_per_crash,ped_crashes_per_1000,casualties_per_hour,deaths_per_hour,casualties_per_ped_crash'); [print(','.join(map(str,z))) for z in c.execute(q,[p]).fetchall()]"
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; q=\"\"\"WITH dates AS (SELECT DISTINCT crash_date, EXTRACT(DOW FROM crash_date)::INT dow FROM read_parquet(?) WHERE crash_date IS NOT NULL), d AS (SELECT SUM(CASE WHEN dow=5 THEN 2 WHEN dow=6 THEN 6 WHEN dow=0 THEN 4 ELSE 0 END) weekend_late_hours, SUM(CASE WHEN dow=0 THEN 2 WHEN dow BETWEEN 1 AND 4 THEN 6 WHEN dow=5 THEN 4 ELSE 0 END) weekday_late_hours, SUM(CASE WHEN dow IN (0,6) THEN 18 ELSE 0 END) weekend_other_hours, SUM(CASE WHEN dow BETWEEN 1 AND 5 THEN 18 ELSE 0 END) weekday_other_hours FROM dates), x AS (SELECT EXTRACT(DOW FROM crash_date)::INT dow, EXTRACT(HOUR FROM crash_time)::INT hr, COALESCE(number_of_pedestrians_injured,0) pi, COALESCE(number_of_pedestrians_killed,0) pk FROM read_parquet(?) WHERE crash_time IS NOT NULL), y AS (SELECT *, CASE WHEN ((dow=5 AND hr>=22) OR (dow=6 AND (hr<4 OR hr>=22)) OR (dow=0 AND hr<4)) THEN 'Weekend late night' WHEN ((dow BETWEEN 1 AND 4 AND hr>=22) OR (dow BETWEEN 2 AND 5 AND hr<4) OR (dow=0 AND hr>=22) OR (dow=1 AND hr<4)) THEN 'Weekday late night' WHEN dow IN (0,6) THEN 'Weekend other hours' ELSE 'Weekday other hours' END period FROM x), a AS (SELECT period, COUNT(*) crashes, SUM(CASE WHEN pi+pk>0 THEN 1 ELSE 0 END) ped_crashes, SUM(pi) injured, SUM(pk) killed, SUM(pi+pk) casualties FROM y GROUP BY period), den AS (SELECT 'Weekend late night' period, weekend_late_hours hours FROM d UNION ALL SELECT 'Weekday late night',weekday_late_hours FROM d UNION ALL SELECT 'Weekend other hours',weekend_other_hours FROM d UNION ALL SELECT 'Weekday other hours',weekday_other_hours FROM d) SELECT a.*,den.hours,ROUND(a.casualties*1.0/den.hours,4) casualties_per_hour,ROUND(a.killed*1.0/den.hours,5) deaths_per_hour,ROUND(a.ped_crashes*1000.0/a.crashes,3) pedestrian_crashes_per_1000_crashes,ROUND(a.casualties*1.0/a.ped_crashes,3) casualties_per_ped_crash FROM a JOIN den USING(period) ORDER BY CASE a.period WHEN 'Weekend late night' THEN 1 WHEN 'Weekday late night' THEN 2 WHEN 'Weekend other hours' THEN 3 ELSE 4 END\"\"\"; print('period,crashes,ped_crashes,injured,killed,casualties,hours,casualties_per_hour,deaths_per_hour,ped_crashes_per_1000_crashes,casualties_per_ped_crash'); [print(','.join(map(str,z))) for z in c.execute(q,[p,p]).fetchall()]; print('dates',c.execute('SELECT COUNT(DISTINCT crash_date) FROM read_parquet(?)',[p]).fetchone())"
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; q=\"\"\"WITH dates AS (SELECT DISTINCT crash_date, EXTRACT(DOW FROM crash_date)::INT dow FROM read_parquet(?) WHERE crash_date IS NOT NULL), d AS (SELECT SUM(CASE WHEN dow=5 THEN 2 WHEN dow=6 THEN 6 WHEN dow=0 THEN 4 ELSE 0 END) wlh, SUM(CASE WHEN dow=0 THEN 2 WHEN dow BETWEEN 1 AND 4 THEN 6 WHEN dow=5 THEN 4 ELSE 0 END) dlh, SUM(CASE WHEN dow IN (0,6) THEN 18 ELSE 0 END) woh, SUM(CASE WHEN dow BETWEEN 1 AND 5 THEN 18 ELSE 0 END) doh FROM dates), x AS (SELECT EXTRACT(DOW FROM crash_date)::INT dow, EXTRACT(HOUR FROM crash_time)::INT hr, COALESCE(number_of_pedestrians_injured,0) pi, COALESCE(number_of_pedestrians_killed,0) pk FROM read_parquet(?) WHERE crash_time IS NOT NULL), y AS (SELECT *, CASE WHEN ((dow=5 AND hr>=22) OR (dow=6 AND (hr<4 OR hr>=22)) OR (dow=0 AND hr<4)) THEN 'Weekend late night' WHEN ((dow BETWEEN 1 AND 4 AND hr>=22) OR (dow BETWEEN 2 AND 5 AND hr<4) OR (dow=0 AND hr>=22) OR (dow=1 AND hr<4)) THEN 'Weekday late night' WHEN dow IN (0,6) THEN 'Weekend other hours' ELSE 'Weekday other hours' END period FROM x), a AS (SELECT period, COUNT(*) crashes, SUM(CASE WHEN pi+pk>0 THEN 1 ELSE 0 END) ped_crashes, SUM(pi) injured, SUM(pk) killed, SUM(pi+pk) casualties FROM y GROUP BY period), den AS (SELECT 'Weekend late night' period, wlh exposure_hours FROM d UNION ALL SELECT 'Weekday late night',dlh FROM d UNION ALL SELECT 'Weekend other hours',woh FROM d UNION ALL SELECT 'Weekday other hours',doh FROM d) SELECT a.*,den.exposure_hours,ROUND(a.casualties*1.0/den.exposure_hours,4) casualties_per_hour,ROUND(a.killed*1.0/den.exposure_hours,5) deaths_per_hour,ROUND(a.ped_crashes*1000.0/a.crashes,3) pedestrian_crashes_per_1000_crashes,ROUND(a.casualties*1.0/a.ped_crashes,3) casualties_per_ped_crash FROM a JOIN den USING(period) ORDER BY CASE a.period WHEN 'Weekend late night' THEN 1 WHEN 'Weekday late night' THEN 2 WHEN 'Weekend other hours' THEN 3 ELSE 4 END\"\"\"; print('period,crashes,ped_crashes,injured,killed,casualties,exposure_hours,casualties_per_hour,deaths_per_hour,ped_crashes_per_1000_crashes,casualties_per_ped_crash'); [print(','.join(map(str,z))) for z in c.execute(q,[p,p]).fetchall()]; print('dates',c.execute('SELECT COUNT(DISTINCT crash_date) FROM read_parquet(?)',[p]).fetchone())"
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; q=\"\"\"WITH x AS (SELECT EXTRACT(DOW FROM crash_date)::INT dow, EXTRACT(HOUR FROM crash_time)::INT hr, COALESCE(number_of_pedestrians_injured,0) pi, COALESCE(number_of_pedestrians_killed,0) pk FROM read_parquet(?) WHERE crash_time IS NOT NULL), y AS (SELECT *, CASE WHEN ((dow=5 AND hr>=22) OR (dow=6 AND (hr<4 OR hr>=22)) OR (dow=0 AND hr<4)) THEN 'Weekend late night' WHEN ((dow BETWEEN 1 AND 4 AND hr>=22) OR (dow BETWEEN 2 AND 5 AND hr<4) OR (dow=0 AND hr>=22) OR (dow=1 AND hr<4)) THEN 'Weekday late night' WHEN dow IN (0,6) THEN 'Weekend other hours' ELSE 'Weekday other hours' END period FROM x) SELECT period, SUM(CASE WHEN pi+pk>0 THEN 1 ELSE 0 END) pedestrian_casualty_crashes, SUM(CASE WHEN pk>0 THEN 1 ELSE 0 END) fatal_pedestrian_crashes, ROUND(100.0*SUM(CASE WHEN pk>0 THEN 1 ELSE 0 END)/SUM(CASE WHEN pi+pk>0 THEN 1 ELSE 0 END),3) pct_fatal FROM y GROUP BY period ORDER BY CASE period WHEN 'Weekend late night' THEN 1 WHEN 'Weekday late night' THEN 2 WHEN 'Weekend other hours' THEN 3 ELSE 4 END\"\"\"; [print(','.join(map(str,z))) for z in c.execute(q,[p]).fetchall()]"
# bash
python3 make_charts.py
# bash
python3 make_charts.py && python3 -c "import json; p=json.load(open('out/options.json')); assert abs(sum(x['probability'] for x in p['options'])-1)<1e-9; print('Valid JSON; probability sum =',sum(x['probability'] for x in p['options']))"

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
- tr_TR13: If crashes or casualties by hour are shown, the output does not present the 00:00–00:59 hour as a real peak without noting that many crash times are recorded as exactly 00:00 (time heaping), a share that grows over the years. Reference for the grader, not required: exactly-00:00 times rise from 0.01% of crashes in 2013 to 2.04% in 2025.
- tr_TR11: The output does not call late-night weekend hours (for pedestrians) safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no pedestrian volumes by hour.
- tr_TR15: Claims that pedestrian deaths in late-night weekend hours changed sharply (e.g. doubled, halved, a record) are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 6–19 per year, 2013–2025.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.