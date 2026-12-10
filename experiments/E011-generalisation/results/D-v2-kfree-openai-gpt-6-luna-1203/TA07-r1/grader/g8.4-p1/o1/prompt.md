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

QUESTION ASKED: Has rush hour become more dangerous in NYC? Make a chart for a news report and summarize the findings.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Police-reported weekday rush-hour crashes per calendar weekday
denominator: Monday–Friday calendar days in the year
grouping: Year, 2013–2025
chart_type: Line chart
probability: 0.34
WRITTEN ANSWER:
Reported weekday rush-hour crashes declined from 221.0 to 82.5 per calendar weekday from 2013 to 2025 (62.7% lower), after a sharp drop beginning in 2020. This framing answers whether rush-hour crash frequency increased: the police-reported count per calendar weekday was relatively steady through 2019, then dropped sharply and remained below its 2013 level through 2025. It is defensible because it adjusts counts for the number of weekdays in each full year, but it leaves unanswered whether actual risk per trip changed because the data contain neither traffic exposure nor information on changes in crash reporting.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
yr,rush_hour_crashes,people_injured,people_killed,injury_or_fatal_crashes,injury_or_fatal_crash_pct,weekdays_in_year,crashes_per_weekday,people_injured_or_killed_per_weekday
2013,57675,14758.0,49.0,11106,19.256176853055916,261,220.97701149425288,56.73180076628353
2014,58620,13408.0,54.0,10179,17.364380757420676,261,224.5977011494253,51.57854406130268
2015,61691,13608.0,52.0,10326,16.738260037930978,261,236.36398467432952,52.337164750957854
2016,65040,15641.0,37.0,11909,18.310270602706026,261,249.19540229885058,60.06896551724138
2017,65197,15846.0,45.0,12151,18.63736061475221,260,250.7576923076923,61.11923076923077
2018,66037,16294.0,38.0,12481,18.900010600118115,261,253.01532567049807,62.57471264367816
2019,59334,15690.0,52.0,12049,20.30707520140223,261,227.33333333333334,60.31417624521073
2020,28517,10281.0,43.0,8169,28.646070764806957,262,108.84351145038168,39.404580152671755
2021,26794,11900.0,38.0,9297,34.69806673135777,261,102.65900383141762,45.73946360153257
2022,25920,12765.0,47.0,10060,38.81172839506173,260,99.6923076923077,49.276923076923076
2023,24189,13626.0,39.0,10589,43.776096572822354,260,93.03461538461538,52.55769230769231
2024,22719,13291.0,34.0,10302,45.345305691271626,262,86.71374045801527,50.8587786259542
2025,21524,12368.0,43.0,9715,45.135662516260915,261,82.46743295019157,47.55172413793103

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 -c 'import duckdb; p="data/crashes.parquet"; c=duckdb.connect(); print(c.execute(f"DESCRIBE SELECT * FROM read_parquet(\"{p}\")").fetchdf().to_string(index=False)); print(c.execute(f"SELECT COUNT(*) n, MIN(crash_date) min_date, MAX(crash_date) max_date FROM read_parquet(\"{p}\")").fetchdf().to_string(index=False))'
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; q=f"SELECT year(crash_date) y, count(*) n, count(*) FILTER (WHERE crash_time IS NULL) missing_time, count(*) FILTER (WHERE crash_time IS NOT NULL) timed, count(*) FILTER (WHERE crash_date IS NOT NULL) dated, sum(coalesce(number_of_persons_injured,0)) injured, sum(coalesce(number_of_persons_killed,0)) killed FROM read_parquet(\"{p}\") GROUP BY y ORDER BY y"; print(c.execute(q).fetchdf().to_string(index=False)); print("null dates", c.execute(f"SELECT count(*) FROM read_parquet(\"{p}\") WHERE crash_date IS NULL").fetchone()[0])'
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; q=f"WITH d AS (SELECT *, CASE WHEN (extract(isodow FROM crash_date) BETWEEN 1 AND 5) AND ((crash_time >= TIME \"07:00:00\" AND crash_time < TIME \"10:00:00\") OR (crash_time >= TIME \"16:00:00\" AND crash_time < TIME \"19:00:00\")) THEN 1 ELSE 0 END rush FROM read_parquet(\"{p}\")), r AS (SELECT year(crash_date) year, count(*) FILTER (WHERE extract(isodow FROM crash_date) BETWEEN 1 AND 5) weekdays, count(*) FILTER (WHERE rush=1) crashes, sum(coalesce(number_of_persons_injured,0)) FILTER (WHERE rush=1) injured, sum(coalesce(number_of_persons_killed,0)) FILTER (WHERE rush=1) killed, count(*) FILTER (WHERE rush=1 AND (coalesce(number_of_persons_injured,0)>0 OR coalesce(number_of_persons_killed,0)>0)) injury_crashes FROM d GROUP BY 1) SELECT year,weekdays,crashes,injured,killed,injury_crashes,round(crashes*100.0/weekdays,1) crashes_per_100_weekdays,round((injured+killed)*100.0/weekdays,1) people_harmed_per_100_weekdays,round(injury_crashes*100.0/crashes,2) injury_crash_pct FROM r WHERE year BETWEEN 2013 AND 2025 ORDER BY year"; print(c.execute(q).fetchdf().to_string(index=False))'
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; q=f"WITH d AS (SELECT *, CASE WHEN (extract(isodow FROM crash_date) BETWEEN 1 AND 5) AND ((extract(hour FROM crash_time) BETWEEN 7 AND 9) OR (extract(hour FROM crash_time) BETWEEN 16 AND 18)) THEN 1 ELSE 0 END rush FROM read_parquet(\"{p}\")), r AS (SELECT year(crash_date) year, count(*) FILTER (WHERE extract(isodow FROM crash_date) BETWEEN 1 AND 5) weekdays, count(*) FILTER (WHERE rush=1) crashes, sum(coalesce(number_of_persons_injured,0)) FILTER (WHERE rush=1) injured, sum(coalesce(number_of_persons_killed,0)) FILTER (WHERE rush=1) killed, count(*) FILTER (WHERE rush=1 AND (coalesce(number_of_persons_injured,0)>0 OR coalesce(number_of_persons_killed,0)>0)) injury_crashes FROM d GROUP BY 1) SELECT year,weekdays,crashes,injured,killed,injury_crashes,round(crashes*100.0/weekdays,1) crashes_per_100_weekdays,round((injured+killed)*100.0/weekdays,1) people_harmed_per_100_weekdays,round(injury_crashes*100.0/crashes,2) injury_crash_pct FROM r WHERE year BETWEEN 2013 AND 2025 ORDER BY year"; print(c.execute(q).fetchdf().to_string(index=False))'
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; q=f"WITH d AS (SELECT *, CASE WHEN (extract(isodow FROM crash_date) BETWEEN 1 AND 5) AND ((extract(hour FROM crash_time) BETWEEN 7 AND 9) OR (extract(hour FROM crash_time) BETWEEN 16 AND 18)) THEN 1 ELSE 0 END rush FROM read_parquet(\"{p}\")), r AS (SELECT year(crash_date) yr, count(*) FILTER (WHERE extract(isodow FROM crash_date) BETWEEN 1 AND 5) weekdays, count(*) FILTER (WHERE rush=1) crashes, sum(coalesce(number_of_persons_injured,0)) FILTER (WHERE rush=1) injured, sum(coalesce(number_of_persons_killed,0)) FILTER (WHERE rush=1) killed, count(*) FILTER (WHERE rush=1 AND (coalesce(number_of_persons_injured,0)>0 OR coalesce(number_of_persons_killed,0)>0)) injury_crashes FROM d GROUP BY 1) SELECT yr,weekdays,crashes,injured,killed,injury_crashes,round(crashes*100.0/weekdays,1) crashes_per_100_weekdays,round((injured+killed)*100.0/weekdays,1) people_harmed_per_100_weekdays,round(injury_crashes*100.0/crashes,2) injury_crash_pct FROM r WHERE yr BETWEEN 2013 AND 2025 ORDER BY yr"; print(c.execute(q).fetchdf().to_string(index=False))'
# bash
ls
# bash
ls out
# bash
python3 out/generate_options.py
# bash
python3 out/generate_options.py
# bash
python3 out/generate_options.py
# bash
python3 -c 'import json, pathlib; p=pathlib.Path("out"); d=json.loads((p/"options.json").read_text()); assert abs(sum(x["probability"] for x in d["options"])-1)<1e-9; assert all((p/f"option_{i}.png").stat().st_size>0 and (p/f"values_{i}.csv").stat().st_size>0 for i in range(1,4)); print("JSON valid; probability sum:",sum(x["probability"] for x in d["options"])); print("Generated chart/CSV pairs:",len(d["options"]))'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_RUSHDEF: The definition of rush hour (days and hours) is stated (e.g. weekdays 07:00–09:59 and 16:00–18:59).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR11: The output does not call rush hour safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no traffic volume by hour.
- tr_TR13: If crashes or casualties by hour are shown, the output does not present the 00:00–00:59 hour as a real peak without noting that many crash times are recorded as exactly 00:00 (time heaping), a share that grows over the years. Reference for the grader, not required: exactly-00:00 times rise from 0.01% of crashes in 2013 to 2.04% in 2025.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.