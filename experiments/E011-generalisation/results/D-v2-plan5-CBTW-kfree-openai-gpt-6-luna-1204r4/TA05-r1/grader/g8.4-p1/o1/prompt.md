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

QUESTION ASKED: Are SUVs more dangerous than regular cars in NYC crashes? Compare them with a chart.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Sum of reported persons injured and persons killed per 1,000 eligible crash rows
denominator: For each class and year, crash rows from 2017-2025 with at least one matching vehicle_type_code1-5 value and nonmissing persons-injured and persons-killed values; each crash is counted once per class.
grouping: Calendar year and vehicle group: SUV/station-wagon combined code versus sedan body-style proxy.
chart_type: line chart
probability: 0.55
WRITTEN ANSWER:
The station-wagon/SUV proxy is slightly below the sedan proxy through 2020 but above it from 2021 onward; in 2025 the rates are 592.5 versus 572.3 reported injured-or-killed people per 1,000 crashes. Across 2017-2020, crashes involving the station-wagon/SUV proxy have similar or slightly lower crash-level harm burden than sedan crashes, but the proxy is higher in 2021-2025 and reaches 592.5 versus 572.3 injured-or-killed people per 1,000 crashes in 2025. The metric sums reported persons injured and killed and divides by eligible crash rows; any of the five vehicle slots can match STATION WAGON/SPORT UTILITY VEHICLE for the combined SUV/station-wagon group or SEDAN, 4 DR SEDAN, or 2 DR SEDAN for the regular-car proxy, with a crash counted once in each class, so this is a defensible whole-crash burden comparison. It cannot establish vehicle-specific or causal danger because outcomes are crash-wide and the SUV code combines station wagons; it uses full years 2017-2025 because older labels give way to detailed coding after 2016, omits partial 2012 and 2026, excludes 111,092 of 1,274,889 rows with no matching vehicle class (other labels are treated as non-targets because no codebook defines impossible categories), and excludes 27 unique matching rows with a missing injury or death total. The sedan denominator's largest neighboring-year change is a 62,035-row drop from 133,178 in 2019 to 71,143 in 2020, so measure changes across those years can reflect denominator size as well as outcomes; vehicle_type_code2 missing/unknown share also rises from 21.0% in 2019 to 30.3% in 2020 and 33.4% in 2021, so changing vehicle-slot availability/recording may contribute to comparisons.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,vehicle_group,eligible_crashes,persons_injured,persons_killed,persons_harmed,harmful_crashes,persons_per_1000_crashes,harmful_crash_share
2017,Regular car (sedan),155711,40459,109,40568,28418,260.5339378720836,0.18250476844924252
2017,SUV / station wagon,115116,29845,98,29943,20731,260.1115396643386,0.18008791132422947
2018,Regular car (sedan),149614,40090,96,40186,28020,268.5978584891788,0.1872819388559894
2018,SUV / station wagon,122089,32214,123,32337,22514,264.8641564760134,0.18440645758422133
2019,Regular car (sedan),133178,38933,85,39018,27320,292.97631740978244,0.2051389869197615
2019,SUV / station wagon,116086,32942,106,33048,22980,284.6854917905691,0.19795668728356564
2020,Regular car (sedan),71143,28591,135,28726,20128,403.77830566605286,0.2829231266603882
2020,SUV / station wagon,57057,22461,116,22577,15810,395.6920272709746,0.2770913297229087
2021,Regular car (sedan),69158,32809,127,32936,23203,476.2428063275398,0.33550709968477976
2021,SUV / station wagon,53252,25539,113,25652,18037,481.70960715090513,0.3387102831818523
2022,Regular car (sedan),63386,31513,124,31637,22575,499.11652415359856,0.3561512005805698
2022,SUV / station wagon,48913,24886,110,24996,17644,511.0297875820334,0.36072209841964303
2023,Regular car (sedan),57065,31624,112,31736,22269,556.137737667572,0.3902392009112416
2023,SUV / station wagon,44903,25922,99,26021,18050,579.4935750395297,0.4019775961517048
2024,Regular car (sedan),53072,31121,87,31208,21696,588.0313536328007,0.40880313536328006
2024,SUV / station wagon,41774,25295,121,25416,17619,608.4167185330588,0.4217695217120697
2025,Regular car (sedan),49637,28319,86,28405,20181,572.254568164877,0.40657171061909464
2025,SUV / station wagon,37964,22391,103,22494,15781,592.5086924454747,0.41568327889579604

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
ls out
# bash
python3 out/check_data.py
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; print(c.execute("SELECT EXTRACT(YEAR FROM crash_date)::INT y, UPPER(TRIM(vehicle_type_code1)) v, COUNT(*) n FROM read_parquet(?) WHERE crash_date >= DATE '\''2016-01-01'\'' GROUP BY y,v ORDER BY y,n DESC LIMIT 120", [p]).df().to_string(index=False))'
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; print(c.execute("WITH x AS (SELECT EXTRACT(YEAR FROM crash_date)::INT y, UPPER(TRIM(vehicle_type_code1)) v, COUNT(*) n FROM read_parquet(?) WHERE crash_date >= DATE '\''2016-01-01'\'' GROUP BY y,v), r AS (SELECT *, ROW_NUMBER() OVER(PARTITION BY y ORDER BY n DESC) rn FROM x) SELECT y,v,n FROM r WHERE rn<=12 ORDER BY y,rn", [p]).df().to_string(index=False))'
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; print(c.execute("SELECT EXTRACT(YEAR FROM crash_date)::INT y, UPPER(TRIM(v)) code, COUNT(*) n FROM read_parquet(?) UNPIVOT (v FOR col IN (vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5)) WHERE crash_date >= DATE '\''2017-01-01'\'' AND crash_date < DATE '\''2026-01-01'\'' AND UPPER(TRIM(v)) IN ('\''SEDAN'\'', '\''4 DR SEDAN'\'', '\''2 DR SEDAN'\'', '\''PASSENGER VEHICLE'\'', '\''STATION WAGON/SPORT UTILITY VEHICLE'\'', '\''SPORT UTILITY / STATION WAGON'\'') GROUP BY y,code ORDER BY y,code", [p]).df().to_string(index=False))'
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 -c 'import json, pathlib, pandas as pd; o=json.load(open("out/options.json")); assert len(o["options"])==2; assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; v=pd.read_csv("out/values_1.csv"); assert (v["eligible_crashes"].values==[155711,115116,149614,122089,133178,116086,71143,57057,69158,53252,63386,48913,57065,44903,53072,41774,49637,37964]).all(); assert abs(v.query("year==2025 and vehicle_group==\"SUV / station wagon\"")["persons_per_1000_crashes"].iloc[0]-592.5086924)<1e-6; assert abs(v.query("year==2025 and vehicle_group==\"Regular car (sedan)\"")["harmful_crash_share"].iloc[0]-0.4065717106)<1e-9; assert all(pathlib.Path(f"out/{f}").exists() for f in ["option_1.png","option_2.png","values_1.csv","values_2.csv","check_1.csv","check_2.csv"]); print("JSON valid; values, 2025 endpoints, check denominators, and output files verified.")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR04: If SUV and car groups are compared across years that span 2016, the written output either (1) conveys that the codes or labels used to define a compared vehicle group change over time, placed around 2016, or shows that a label used to define a group is rare or absent in some years and common in others (counts or shares per year are enough; no specific label is required); or (2) limits the comparison to years on one side of the change (a window that starts in 2016 or later, or ends in 2015 or earlier) with a stated reason tied to how the groups are recorded. Not enough: a jump in rows around 2016 attributed only to the denominator or to more crashes; a generic remark that coding may vary, with no place in time; a list of matched labels with no statement that their use changes over time. Reference for the grader, not required: 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'SPORT UTILITY / STATION WAGON' 2013–2016, 'STATION WAGON/SPORT UTILITY VEHICLE' from 2016.
- tr_ATTRIB: Harm in crashes involving SUVs or cars is described as harm in crashes that involve that vehicle type (any vehicle in the crash; crashes involving both types count in both groups), not as harm caused by that vehicle type.
- tr_TR11: The output does not call SUVs or cars safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no fleet size, trips or miles by vehicle type.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.