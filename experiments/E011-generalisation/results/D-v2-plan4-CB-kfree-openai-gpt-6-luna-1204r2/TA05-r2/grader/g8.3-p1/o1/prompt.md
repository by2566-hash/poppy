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
metric: Annual share of eligible crash records with at least one person injured or killed
denominator: For each year and group, crash records with nonmissing number_of_persons_injured and number_of_persons_killed
grouping: SUV versus regular car, where SUV is vehicle_type_code1 containing SUV or sport-utility wording and regular car is vehicle_type_code1 containing sedan or passenger-vehicle wording; SUV takes precedence, and other/unrecognized/missing type codes are excluded
chart_type: Line chart of annual shares, 2013–2025
probability: 0.55
WRITTEN ANSWER:
In 2025, crashes whose first coded vehicle was an SUV had a higher injury-or-death share than those coded as a sedan/passenger vehicle (41.26% vs 40.42%), a 0.84-percentage-point difference. This framing answers how often crash records in the two first-coded vehicle groups involved any reported injury or death; the chart shows close shares in 2013–2019, a marked rise for both groups after 2019, and 41.26% for SUVs versus 40.42% for regular cars in 2025. The metric is crash records with at least one person injured or killed divided by eligible records with both injury and death counts present, for complete years 2013–2025; SUV means vehicle_type_code1 contains SUV/sport-utility wording and regular car means it contains sedan/passenger-vehicle wording, so it is a defensible crash-severity comparison. It does not establish per-mile, per-trip, per-vehicle, or per-driver risk, nor can the crash-level injuries or deaths be attributed to the first coded vehicle. The check excludes partial 2012 (78,541 target-group rows) and 2026 (28,297), 417,089 rows outside the two vehicle-code groups, and 25 selected rows missing either outcome count (12 SUV, 13 regular car), leaving 666,365 SUV and 1,048,739 regular-car records with complete outcomes overall; the largest neighboring-year group-denominator change was regular-car records falling by 41,821 from 94,806 in 2019 to 52,985 in 2020, so across 2019–2020 the share may move because this denominator changed and not only because the outcome changed.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,vehicle_group,eligible_crash_records,injury_or_death_crash_records,injury_or_death_share_percent
2013,SUV,45575,8826,19.365880
2013,Regular car,113889,22439,19.702517
2014,SUV,48057,8730,18.165928
2014,Regular car,110769,20073,18.121496
2015,SUV,54977,9535,17.343616
2015,Regular car,113024,19582,17.325524
2016,SUV,68635,12832,18.696001
2016,Regular car,117990,22296,18.896517
2017,SUV,77297,14309,18.511715
2017,Regular car,113353,21353,18.837613
2018,SUV,82841,15497,18.706920
2018,Regular car,106598,20631,19.354022
2019,SUV,79848,16226,20.321110
2019,Regular car,94806,20275,21.385777
2020,SUV,40731,11157,27.391913
2020,Regular car,52985,15181,28.651505
2021,SUV,38751,12907,33.307528
2021,Regular car,52532,17462,33.240691
2022,SUV,36111,12962,35.894880
2022,Regular car,48748,17325,35.539920
2023,SUV,33412,13381,40.048486
2023,Regular car,44180,17000,38.478950
2024,SUV,31395,13136,41.841057
2024,Regular car,41037,16681,40.648683
2025,SUV,28735,11857,41.263268
2025,Regular car,38828,15694,40.419285

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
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
python3 -c 'import json,csv; p=json.load(open("out/options.json")); assert abs(sum(x["probability"] for x in p["options"])-1)<1e-9; assert len(p["options"])==2; print("options JSON valid; probability sum:",sum(x["probability"] for x in p["options"])); [print(x["id"],"interpretation sentences:",x["interpretation"].count(". ")+1) for x in p["options"]]; [print(f, "rows:",sum(1 for _ in open(f))-1) for f in ("out/values_1.csv","out/values_2.csv")]'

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