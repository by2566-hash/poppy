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
metric: For each calendar year 2013-2025, the sum of number_of_persons_injured and number_of_persons_killed divided by eligible crash rows
denominator: For each year and involvement group, crash rows with both person injury and death counts observed
grouping: Calendar year and vehicle involvement group (SUV; regular passenger car proxy); groups overlap
chart_type: line chart
probability: 0.18
WRITTEN ANSWER:
This data can answer only partly: in 2025, eligible SUV-coded crashes averaged 0.593 reported people injured or killed per crash versus 0.572 for regular-car-coded crashes. This answers the average crash-level injury burden part: in 2025 the mean was 0.593 people injured or killed per SUV-coded crash and 0.572 per regular-car-coded crash. The line chart sums number_of_persons_injured and number_of_persons_killed and divides by group crash rows with both counts observed for complete years 2013-2025; SUV means any of five vehicle-type codes contains SUV or SPORT UTILITY, and regular car means any contains SEDAN, PASSENGER CAR, or PASSENGER VEHICLE, with mixed crashes counted in both groups. This is a defensible measure of average total reported harm per crash, but cannot attribute casualties to an SUV or estimate per-occupant or per-mile risk because outcomes are crash-level totals and no vehicle/mileage exposure is provided. Checks exclude partial 2012 (100,545 rows, July-December) and 2026 (36,424 rows, January 1-June 11), retain rows when any type slot matches, exclude 10,223 of 85,546 unmatched 2025 crashes, and count 12,283 mixed 2025 crashes in both groups; memberships with either outcome missing are excluded (2013-2025 missing injury entries: 9 SUV/6 car and death entries: 13/13, potentially overlapping), while the largest denominator drops were 59,029 SUV rows and 62,035 car rows from 2019 to 2020, so the mean's change across those years can reflect changing crash counts rather than only outcome severity and warrants caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,vehicle_group,persons_injured_plus_killed,eligible_crashes,mean_people_injured_or_killed_per_crash
2013,SUV,18865.00000000,70449,0.26778237
2014,SUV,18291.00000000,74155,0.24665903
2015,SUV,19664.00000000,83838,0.23454758
2016,SUV,27102.00000000,103061,0.26297047
2017,SUV,29945.00000000,115121,0.26011762
2018,SUV,32337.00000000,122089,0.26486416
2019,SUV,33049.00000000,116087,0.28469165
2020,SUV,22577.00000000,57058,0.39568509
2021,SUV,25652.00000000,53253,0.48170056
2022,SUV,24997.00000000,48918,0.51099800
2023,SUV,26023.00000000,44905,0.57951230
2024,SUV,25417.00000000,41779,0.60836784
2025,SUV,22495.00000000,37966,0.59250382
2013,Regular car code,39447.00000000,147965,0.26659683
2014,Regular car code,35404.00000000,145489,0.24334486
2015,Regular car code,34979.00000000,150815,0.23193316
2016,Regular car code,41311.00000000,158900,0.25998112
2017,Regular car code,40568.00000000,155711,0.26053394
2018,Regular car code,40186.00000000,149614,0.26859786
2019,Regular car code,39018.00000000,133178,0.29297632
2020,Regular car code,28726.00000000,71143,0.40377831
2021,Regular car code,32936.00000000,69158,0.47624281
2022,Regular car code,31637.00000000,63386,0.49911652
2023,Regular car code,31736.00000000,57065,0.55613774
2024,Regular car code,31208.00000000,53072,0.58803135
2025,Regular car code,28405.00000000,49637,0.57225457

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python out/check_data.py 2
# bash
python out/check_data.py 3
# bash
python out/check_data.py 1
# bash
python out/check_data.py 2
# bash
python out/check_data.py 1
# bash
python out/check_data.py 3
# bash
python -c 'import pandas as pd; from pathlib import Path; p=Path("out/check_1.csv"); d=pd.read_csv(p).set_index("fact")["value"]; years=range(2016,2026);
for group in ["SUV","regular_car"]:
 vals={y:int(d[f"year_{y}_{group}_crash_rows_before_outcome_missingness"]) for y in years}; changes=[(abs(vals[b]-vals[a]),a,b,vals[b]-vals[a]) for a,b in zip(years,range(2017,2026))]; print(group, "counts",vals,"largest",max(changes));
for outcome in ["number_of_persons_injured","number_of_persons_killed"]:
 for group in ["SUV","regular_car"]:
  total=sum(int(d[f"year_{y}_{outcome}_missing_rows_in_{group}_group"]) for y in years); print(outcome,group,"missing eligible group-rows",total)
'
# bash
python -c 'import pandas as pd; d=pd.read_csv("out/check_1.csv").set_index("fact")["value"]; years=range(2013,2026);
for y in [2013,2016,2019,2020,2025]:
 for key in ["all_crash_rows","SUV_crash_rows_before_outcome_missingness","regular_car_crash_rows_before_outcome_missingness","SUV_and_car_overlap_rows","SUV_or_regular_car_union_rows"]: print(y,key,d[f"year_{y}_{key}"])
for col in ["number_of_persons_injured","number_of_persons_killed"]:
 for g in ["SUV","regular_car"]: print(col,g,sum(int(d[f"year_{y}_{col}_missing_rows_in_{g}_group"]) for y in years))
print("partial",d["partial_calendar_years_by_first_last_dates"])
for g in ["SUV","regular_car"]:
 vals={y:int(d[f"year_{y}_{g}_crash_rows_before_outcome_missingness"]) for y in years}; print(g,"2013-25 total raw group memberships",sum(vals.values()))
'
# bash
python out/analyze.py
# bash
python -c 'import json; from pathlib import Path; o=Path("out"); data=json.loads((o/"options.json").read_text()); assert [x["id"] for x in data["options"]]==[1,2,3]; assert abs(sum(x["probability"] for x in data["options"])-1)<1e-9; [json.loads((o/f"plan_{i}.json").read_text()) for i in (1,2,3)]; print("options/plans valid JSON; probabilities sum to",sum(x["probability"] for x in data["options"])); print("required files:"); [print(p.name, p.stat().st_size) for p in sorted(o.glob("option_*.png"))+sorted(o.glob("values_*.csv"))+sorted(o.glob("check_*.csv"))]'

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