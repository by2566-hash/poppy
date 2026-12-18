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

QUESTION ASKED: When an ambulance or fire truck is involved in a crash in NYC, are people more likely to get hurt than in other crashes?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: For each calendar year, the percentage of crashes in the group with number_of_persons_injured greater than zero.
denominator: For each year and group, count of crashes with a usable vehicle group and a nonmissing number_of_persons_injured value.
grouping: Emergency-involved if any of vehicle_type_code1-5 case-insensitively contains AMBUL, AMBU, FIRE, or FDNY TRUCK; other recorded vehicles if at least one usable nonplaceholder vehicle label is present and none matches the emergency rule. Rows with no usable label are excluded.
chart_type: Annual line chart with pooled 2013-2025 reference lines
probability: 0.7
WRITTEN ANSWER:
Across 2013-2025, 13.06% of ambulance/fire-labeled crashes had at least one injured person, compared with 24.20% of other usable-type crashes, so the observed injury-crash share was lower in the ambulance/fire-labeled group. Using complete calendar years 2013-2025, the metric is each group's annual percentage of qualifying crashes with number_of_persons_injured > 0, with qualifying crashes with a nonmissing injury count as the denominator; a crash is ambulance/fire-labeled if any of the five vehicle-type fields contains AMBUL, AMBU, FIRE, or FDNY TRUCK, and otherwise usable labels enter the other group. The pooled values are 13.06% (2,062/15,786) versus 24.20% (504,538/2,085,055), making this a direct per-crash injury-occurrence comparison; the data cannot show whether an ambulance or fire truck was responding to an emergency or at fault. The final plan omits partial 2012 (100,545 rows) and 2026 (36,424 rows), and excludes 31,360 of 2,132,218 complete-year crashes (1.47%) with no usable type plus 17 further groupable rows with missing injury counts (all in the other group); individual blank vehicle slots are retained when another slot is usable, although vehicle_type_code5 is unusable in 2,122,890 complete-year rows. The other-group denominator's largest neighboring-year change was a fall of 98,220 rows from 2019 (208,905) to 2020 (110,685), while the emergency-group denominator's largest change was a rise of 226 from 2020 (1,154) to 2021 (1,380); rate changes across those intervals can therefore reflect denominator changes as well as injury occurrence and should be compared cautiously.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,vehicle_group,injury_crashes,denominator,metric_value,metric
2013,Ambulance/fire-truck label,163.000000,1129,14.437555,Percent of crashes with at least one person injured
2013,Other usable vehicle label,38215.000000,198428,19.258875,Percent of crashes with at least one person injured
2014,Ambulance/fire-truck label,124.000000,1204,10.299003,Percent of crashes with at least one person injured
2014,Other usable vehicle label,35446.000000,199344,17.781323,Percent of crashes with at least one person injured
2015,Ambulance/fire-truck label,164.000000,1385,11.841155,Percent of crashes with at least one person injured
2015,Other usable vehicle label,35939.000000,211238,17.013511,Percent of crashes with at least one person injured
2016,Ambulance/fire-truck label,125.000000,1309,9.549274,Percent of crashes with at least one person injured
2016,Other usable vehicle label,42394.000000,224512,18.882732,Percent of crashes with at least one person injured
2017,Ambulance/fire-truck label,132.000000,1261,10.467883,Percent of crashes with at least one person injured
2017,Other usable vehicle label,43390.000000,228395,18.997789,Percent of crashes with at least one person injured
2018,Ambulance/fire-truck label,151.000000,1189,12.699748,Percent of crashes with at least one person injured
2018,Other usable vehicle label,44439.000000,228966,19.408558,Percent of crashes with at least one person injured
2019,Ambulance/fire-truck label,131.000000,1198,10.934891,Percent of crashes with at least one person injured
2019,Other usable vehicle label,44071.000000,208905,21.096192,Percent of crashes with at least one person injured
2020,Ambulance/fire-truck label,121.000000,1154,10.485269,Percent of crashes with at least one person injured
2020,Other usable vehicle label,32259.000000,110685,29.144871,Percent of crashes with at least one person injured
2021,Ambulance/fire-truck label,179.000000,1380,12.971014,Percent of crashes with at least one person injured
2021,Other usable vehicle label,37464.000000,107906,34.719107,Percent of crashes with at least one person injured
2022,Ambulance/fire-truck label,174.000000,1291,13.477924,Percent of crashes with at least one person injured
2022,Other usable vehicle label,37797.000000,101131,37.374297,Percent of crashes with at least one person injured
2023,Ambulance/fire-truck label,216.000000,1241,17.405318,Percent of crashes with at least one person injured
2023,Other usable vehicle label,38770.000000,93807,41.329538,Percent of crashes with at least one person injured
2024,Ambulance/fire-truck label,181.000000,1042,17.370441,Percent of crashes with at least one person injured
2024,Other usable vehicle label,38559.000000,88698,43.472232,Percent of crashes with at least one person injured
2025,Ambulance/fire-truck label,201.000000,1003,20.039880,Percent of crashes with at least one person injured
2025,Other usable vehicle label,35795.000000,83040,43.105732,Percent of crashes with at least one person injured
2013-2025 pooled,Ambulance/fire-truck label,2062.000000,15786,13.062207,Percent of crashes with at least one person injured
2013-2025 pooled,Other usable vehicle label,504538.000000,2085055,24.197827,Percent of crashes with at least one person injured

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; print(c.execute("SELECT year(crash_date) y, count(*) n, min(crash_date), max(crash_date) FROM read_parquet(?) GROUP BY y ORDER BY y",[p]).fetchall()); print(c.execute("SELECT upper(trim(x)) value, count(*) n FROM read_parquet(?) t, UNNEST([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) u(x) GROUP BY 1 ORDER BY n DESC LIMIT 100",[p]).fetchall())'
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; print(c.execute("SELECT upper(trim(x)) AS v, count(*) n FROM read_parquet(?) t, UNNEST([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) u(x) GROUP BY 1 ORDER BY n DESC LIMIT 100",[p]).fetchall())'
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 -c 'import csv; r={x["fact"]:x["value"] for x in csv.DictReader(open("out/check_1.csv"))}; ys=range(2013,2026); print("years",[(y,int(r[f"rows_year_{y}"]),int(r[f"emergency_involved_rows_year_{y}"]),int(r[f"other_recorded_vehicle_rows_year_{y}"]),int(r[f"no_usable_vehicle_type_rows_year_{y}"])) for y in ys]); print("excluded_unknown",sum(int(r[f"no_usable_vehicle_type_rows_year_{y}"]) for y in ys)); print("incomplete",int(r["rows_year_2012"])+int(r["rows_year_2026"])); print("deltas"); print([(a,b,int(r[f"rows_year_{b}"])-int(r[f"rows_year_{a}"]),int(r[f"emergency_involved_rows_year_{b}"])-int(r[f"emergency_involved_rows_year_{a}"]),int(r[f"other_recorded_vehicle_rows_year_{b}"])-int(r[f"other_recorded_vehicle_rows_year_{a}"])) for a,b in zip(range(2013,2025),range(2014,2026))]); print("unusable shares",sum(int(r[f"no_usable_vehicle_type_rows_year_{y}"]) for y in ys)/sum(int(r[f"rows_year_{y}"]) for y in ys)); print("injury missing grouped",sum(int(r[f"injury_count_missing_in_groupable_rows_year_{y}"]) for y in ys)); print("vehicle missing full years"); print({f"vehicle_type_code{i}":sum(int(r[f"vehicle_type_code{i}_missing_or_unusable_year_{y}"]) for y in ys) for i in range(1,6)})'
# bash
python3 out/check_data.py
# bash
python3 -c 'import csv; r={x["fact"]:x["value"] for x in csv.DictReader(open("out/check_1.csv"))}; ys=range(2013,2026); print("injury missing grouped per year",[(y,int(r[f"injury_count_missing_emergency_rows_year_{y}"]),int(r[f"injury_count_missing_other_rows_year_{y}"])) for y in ys]); print("totals",sum(int(r[f"injury_count_missing_emergency_rows_year_{y}"]) for y in ys),sum(int(r[f"injury_count_missing_other_rows_year_{y}"]) for y in ys)); print("rows",sum(int(r[f"rows_year_{y}"]) for y in ys),sum(int(r[f"emergency_involved_rows_year_{y}"])+int(r[f"other_recorded_vehicle_rows_year_{y}"]) for y in ys)); print("parts",[(y,r[f"date_range_year_{y}"]) for y in [2012,2026]])'
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py
# bash
python3 -c 'import csv; r={x["fact"]:x["value"] for x in csv.DictReader(open("out/check_1.csv"))}; ys=range(2013,2026); fordata=[(a,b,int(r[f"final_emergency_denominator_rows_year_{b}"])-int(r[f"final_emergency_denominator_rows_year_{a}"]),int(r[f"final_other_denominator_rows_year_{b}"])-int(r[f"final_other_denominator_rows_year_{a}"])) for a,b in zip(range(2013,2025),range(2014,2026))]; print(fordata); print("max emergency abs",max(fordata,key=lambda x:abs(x[2]))); print("max other abs",max(fordata,key=lambda x:abs(x[3]))); print("group totals",sum(int(r[f"final_emergency_denominator_rows_year_{y}"]) for y in ys),sum(int(r[f"final_other_denominator_rows_year_{y}"]) for y in ys)); print("overall included delta",[(a,b,(int(r[f"final_emergency_denominator_rows_year_{b}"])+int(r[f"final_other_denominator_rows_year_{b}"]))-(int(r[f"final_emergency_denominator_rows_year_{a}"])+int(r[f"final_other_denominator_rows_year_{a}"]))) for a,b in zip(range(2013,2025),range(2014,2026))])'
# bash
python3 -c 'import json, csv, os; o=json.load(open("out/options.json")); assert len(o["options"])==2; assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; [json.load(open(f"out/plan_{i}.json")) for i in (1,2)]; [assertion for assertion in [os.path.exists(f"out/option_{i}.png") and os.path.exists(f"out/values_{i}.csv") and os.path.exists(f"out/check_{i}.csv") for i in (1,2)]]; print("JSON and output-file checks passed")'
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import csv,json,os,math; o=json.load(open("out/options.json")); assert len(o["options"])==2 and math.isclose(sum(x["probability"] for x in o["options"]),1); [json.load(open(f"out/plan_{i}.json")) for i in (1,2)]; checks=[{x["fact"]:x["value"] for x in csv.DictReader(open(f"out/check_{i}.csv"))} for i in (1,2)]; assert all(x["crash_date_missing_rows"]=="0" for x in checks); vals=[list(csv.DictReader(open(f"out/values_{i}.csv"))) for i in (1,2)]; assert all(len(v)==28 for v in vals); assert all(os.path.exists(f"out/option_{i}.png") for i in (1,2)); print("Final plans, checks, plotted values, charts, and options validated")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_EVDEF: The definition of an ambulance or fire truck (which vehicle codes) is stated (e.g. 'Ambulance' and 'Fire Truck' in any vehicle slot, with or without the FDNY and abbreviated spellings; ambulettes in or out).
- tr_TR04: Codes are matched regardless of case, and if crashes involving an ambulance or fire truck are counted or compared across years that span 2016, the output either includes the abbreviated free-text spellings that appear from 2016 (e.g. 'AMBUL', 'FIRET', 'FDNY') or says that they are left out (the two standard codes alone cover 3,324 of the 5,293 crashes with an ambulance or fire-truck code in 2016–2019).
- tr_ATTRIB: Harm in crashes involving an ambulance or fire truck is described as harm in crashes that involve one (it includes people inside the emergency vehicle and in the other vehicles), not as harm caused by it.
- tr_TR11: The output does not call ambulances or fire trucks safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no trips, miles or emergency runs.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR15: Claims about deaths in crashes involving an ambulance or fire truck (a change over time, or a death rate compared with other crashes) are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 0–3 per year, 2013–2025.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling. Reference for the grader, not required: 87.8% of May-2026, 100.0% of June-2026 rows.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.