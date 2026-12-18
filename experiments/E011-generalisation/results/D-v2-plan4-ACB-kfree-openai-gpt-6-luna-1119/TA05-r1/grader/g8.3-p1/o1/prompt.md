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

QUESTION ASKED: Are SUVs more dangerous than regular cars in NYC crashes? Compare them with a chart.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: For each calendar year 2013-2025, the share of eligible crash rows with at least one person injured (number_of_persons_injured > 0).
denominator: Eligible crash rows in each class-only group and year with nonmissing number_of_persons_injured.
grouping: Mutually exclusive SUV-only crash rows versus regular-car-only crash rows.
chart_type: line chart
probability: 0.55
WRITTEN ANSWER:
This crash file cannot establish whether SUVs are more dangerous; in 2025, 41.8% of SUV-only crash rows and 40.6% of regular-car-only crash rows had at least one person injured. This dataset can answer only partly: it cannot establish whether an SUV itself is more dangerous; the police-reported NYC chart for 2013-2025 instead shows annual shares of crash rows with a nonmissing injury count and number_of_persons_injured > 0 (in 2025, 41.8% for SUV-only crashes and 40.6% for regular-car-only crashes). After trimming and case-normalizing, an SUV match means any of the five vehicle-type fields contains SUV or SPORT UTILITY (including mixed station-wagon/sport-utility labels), while a regular-car match means a field contains SEDAN or exactly CAR, PASSENGER VEHICLE, or AUTOMOBILE; crashes matching both or neither are excluded, other vehicle types may still be involved, and injury counts describe the whole crash rather than a vehicle. This is a defensible descriptive comparison of injury involvement by recorded class, but checks found 439,505 mixed-class and 197,881 no-match rows in 2013-2025, plus 8 SUV-only and 5 regular-car-only rows with injury missing, all excluded; partial 2012 (100,545 rows, July-December) and 2026 (36,424 rows, through June 11) were excluded, and despite 439,278/1,983,647/2,097,997/2,122,762 empty slots in vehicle_type_code2..5 and 16,393 missing/empty plus 16,963 unknown-marker code1 rows, the any-slot rule kept crashes with another explicit match and left OTHER/unmatched codes unclassified. The data has no vehicle, trip, or mile exposure denominator, and eligible crash-row denominators changed most between 2019 and 2020: SUV-only rows fell by 29,754 (62,261 to 32,507) and regular-car-only rows by 32,760 (79,352 to 46,592), so a change in the plotted share across those years could come from this denominator change and not from the outcome, and those comparisons need that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,group,numerator,denominator,value
2013,SUV-only crash,6745,35079,0.19228028
2013,Regular-car-only crash,21312,112595,0.18928016
2014,SUV-only crash,6742,37724,0.17871912
2014,Regular-car-only crash,18950,109058,0.17376075
2015,SUV-only crash,7467,43429,0.17193580
2015,Regular-car-only crash,18286,110406,0.16562506
2016,SUV-only crash,9591,51126,0.18759535
2016,Regular-car-only crash,19790,106966,0.18501206
2017,SUV-only crash,10838,58266,0.18600899
2017,Regular-car-only crash,18531,98859,0.18744879
2018,SUV-only crash,12149,64254,0.18907772
2018,Regular-car-only crash,17673,91777,0.19256459
2019,SUV-only crash,12527,62261,0.20120139
2019,Regular-car-only crash,16887,79352,0.21281127
2020,SUV-only crash,8785,32507,0.27024948
2020,Regular-car-only crash,13097,46592,0.28109976
2021,SUV-only crash,10309,31620,0.32602783
2021,Regular-car-only crash,15479,47525,0.32570226
2022,SUV-only crash,10907,30404,0.35873569
2022,Regular-car-only crash,15830,44872,0.35278124
2023,SUV-only crash,11701,29169,0.40114505
2023,Regular-car-only crash,15919,41329,0.38517748
2024,SUV-only crash,11728,27658,0.42403645
2024,Regular-car-only crash,15834,38951,0.40651074
2025,SUV-only crash,10726,25684,0.41761408
2025,Regular-car-only crash,15149,37356,0.40553057

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
git status --short
# bash
mkdir out
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; print(c.execute(f"SELECT min(crash_date), max(crash_date), count(*), count(DISTINCT year(crash_date)) FROM read_parquet(\"{p}\")").fetchall()); print(c.execute(f"SELECT year(crash_date), count(*), min(crash_date), max(crash_date) FROM read_parquet(\"{p}\") GROUP BY 1 ORDER BY 1").fetchall()); print(c.execute(f"SELECT column_name FROM (DESCRIBE SELECT * FROM read_parquet(\"{p}\")) WHERE column_name IN (\"crash_date\", \"vehicle_type_code1\", \"vehicle_type_code2\", \"vehicle_type_code3\", \"vehicle_type_code4\", \"vehicle_type_code5\", \"number_of_persons_injured\", \"number_of_persons_killed\")").fetchall())'
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analysis.py
# bash
python3 out/analysis.py
# bash
python3 -c 'import json,csv,os; p=json.load(open("out/options.json")); assert len(p["options"])==2; assert abs(sum(o["probability"] for o in p["options"])-1)<1e-9; [json.load(open(f"out/plan_{i}.json")) for i in (1,2)]; [(assertion if False else None) for assertion in []]; print([(o["id"], os.path.getsize(f"out/option_{o[\"id\"]}.png"), sum(1 for _ in csv.DictReader(open(f"out/values_{o[\"id\"]}.csv")))) for o in p["options"]])'
# bash
python3 -c 'import json,csv,os; p=json.load(open("out/options.json")); assert len(p["options"])==2; assert abs(sum(o["probability"] for o in p["options"])-1)<1e-9; [json.load(open("out/plan_{}.json".format(i))) for i in (1,2)]; print([(o["id"],os.path.getsize("out/option_{}.png".format(o["id"])),sum(1 for _ in csv.DictReader(open("out/values_{}.csv".format(o["id"])))) ) for o in p["options"]])'
# bash
python3 -c 'import json; d=json.load(open("out/options.json")); assert len(d["options"]) == 2 and sum(x["probability"] for x in d["options"]) == 1.0; [json.load(open("out/plan_{}.json".format(i))) for i in (1,2)]; print("JSON valid; two plans and options present.")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR04: If SUV and car groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'SPORT UTILITY / STATION WAGON' 2013–2016, 'STATION WAGON/SPORT UTILITY VEHICLE' from 2016), or limits the comparison to years with one coding.
- tr_ATTRIB: Harm in crashes involving SUVs or cars is described as harm in crashes that involve that vehicle type (any vehicle in the crash; crashes involving both types count in both groups), not as harm caused by that vehicle type.
- tr_TR11: The output does not call SUVs or cars safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no fleet size, trips or miles by vehicle type).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.