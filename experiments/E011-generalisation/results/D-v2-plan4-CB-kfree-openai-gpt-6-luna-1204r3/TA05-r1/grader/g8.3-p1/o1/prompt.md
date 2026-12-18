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
metric: Annual percentage of crashes involving the vehicle category with at least one person injured or killed.
denominator: For each category-year, crash rows with at least one matching vehicle code and nonmissing number_of_persons_injured and number_of_persons_killed.
grouping: Calendar year; SUV-coded group versus regular passenger-car-coded group, with overlapping crashes counted in both.
chart_type: Line chart
probability: 0.4
WRITTEN ANSWER:
In 2025, 41.6% of SUV-coded crashes had an injury or death, compared with 40.7% of regular passenger-car-coded crashes. This framing answers whether crashes involving each coded type more often included any recorded harm: the 2025 shares are 41.6% for SUV-coded crashes and 40.7% for regular passenger-car-coded crashes, with the plotted series close through 2019 and higher after 2020. A harm crash means at least one person injured or killed, divided by group-year crash rows with both person counts present; category labels are SUV/SPORT UTILITY (including combined station-wagon labels) versus SEDAN/PASSENGER VEHICLE or exact CAR, over complete years 2013-2025, and a crash in both groups is counted in both. This prevalence framing captures occurrence per crash but cannot establish vehicle-specific or per-mile danger or causation because the data has no vehicle-to-person outcome link or exposure, and the common SUV label includes station wagons. The check excludes partial 2012 (90,015 category-involved rows) and 2026 (31,890), 29 complete-year category rows missing either injury or death count (14 injury-field and 25 death-field missings, with overlap), and 197,881 complete-year crashes matching neither group; it retains rows with blank vehicle slots when another slot identifies a group (vehicle_type_code5 was missing/unknown in 1,924,985 category-population rows) and counts 439,505 crashes with both types in both groups, while the largest adjacent denominator change was 2019-2020: -59,029 SUV-coded and -62,035 passenger-car-coded rows, so a rise or fall across those years may reflect denominator/composition change rather than the outcome and is compared cautiously.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,group,crashes_denominator,crashes_with_injury_or_death,share_with_injury_or_death_pct
2013,SUV-coded,70449,12706,18.03574216809323
2014,SUV-coded,74155,12465,16.809385746072415
2015,SUV-coded,83838,13560,16.174049953481713
2016,SUV-coded,103061,18511,17.96120744025383
2017,SUV-coded,115121,20733,18.009746266971273
2018,SUV-coded,122089,22514,18.440645758422132
2019,SUV-coded,116087,22981,19.7963596268316
2020,SUV-coded,57058,15810,27.708647341301834
2021,SUV-coded,53253,18037,33.870392278369295
2022,SUV-coded,48918,17645,36.07056707142565
2023,SUV-coded,44905,18052,40.20042311546598
2024,SUV-coded,41779,17620,42.174298092343044
2025,SUV-coded,37966,15782,41.56877205921087
2013,Regular passenger-car-coded,147965,27302,18.45166086574528
2014,Regular passenger-car-coded,145489,24688,16.968980472750516
2015,Regular passenger-car-coded,150815,24398,16.17743593143918
2016,Regular passenger-car-coded,158900,28716,18.07174323473883
2017,Regular passenger-car-coded,155711,28418,18.25047684492425
2018,Regular passenger-car-coded,149614,28020,18.72819388559894
2019,Regular passenger-car-coded,133178,27320,20.513898691976152
2020,Regular passenger-car-coded,71143,20128,28.29231266603882
2021,Regular passenger-car-coded,69158,23203,33.550709968477975
2022,Regular passenger-car-coded,63386,22575,35.61512005805698
2023,Regular passenger-car-coded,57065,22269,39.02392009112416
2024,Regular passenger-car-coded,53072,21696,40.880313536328
2025,Regular passenger-car-coded,49637,20181,40.657171061909466

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/check_plans.py
# bash
python3 out/check_plans.py
# bash
python3 out/check_plans.py
# bash
python3 out/check_plans.py
# bash
python3 out/check_plans.py
# bash
python3 out/check_plans.py
# bash
python3 out/analyze.py
# bash
python3 out/check_plans.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json; from pathlib import Path; root=Path('out'); opts=json.loads((root/'options.json').read_text()); assert abs(sum(o['probability'] for o in opts['options'])-1)<1e-9; [json.loads((root/f'plan_{i}.json').read_text()) for i in (1,2,3)]; print('options:', len(opts['options']), 'probability total:', sum(o['probability'] for o in opts['options'])); print('artifacts:', all((root/p).exists() for p in ['check_1.csv','check_2.csv','check_3.csv','values_1.csv','values_2.csv','values_3.csv','option_1.png','option_2.png','option_3.png']))"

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