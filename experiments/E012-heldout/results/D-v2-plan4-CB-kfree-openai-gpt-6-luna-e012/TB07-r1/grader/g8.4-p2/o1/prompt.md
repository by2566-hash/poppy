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
metric: Share of crashes with at least one person injured (number_of_persons_injured >= 1)
denominator: Crashes with a nonmissing number_of_persons_injured in each vehicle-involvement group and year
grouping: Calendar year and vehicle-involvement group; ambulance/fire-truck involved if any of five vehicle_type_code fields contains ambulance, fire truck, firetruck, or fire engine; other identifiable type if at least one usable type is present without that match; vehicle type unavailable if all five fields are blank/unknown
chart_type: Annual line chart by vehicle-involvement group
probability: 0.8
WRITTEN ANSWER:
The crash-level injury share was lower for ambulance/fire-truck-involved crashes in every observed year; in 2025 it was 19.8% (177/896) versus 43.1% (35,819/83,147) for other identifiable vehicle-type crashes. This answers the crash-level version of the question: the metric is the annual share of crashes with number_of_persons_injured >= 1, divided by crashes with a recorded injury count, grouped by year and whether any of the five vehicle-type fields text-matches ambulance, fire truck, firetruck, or fire engine; the share was lower for the ambulance/fire-truck group in every observed year, including 19.8% versus 43.1% in 2025, the latest full year. This is a defensible proxy for how often a crash has any recorded injury, but it cannot estimate whether an individual person is more likely to be injured or establish a causal effect. Across the grouped denominators, the largest neighboring-year change was +102,019 other-identifiable crashes from 2012 to 2013; the ambulance/fire-truck denominator changed most by 615 rows, from 896 in 2025 to 281 in 2026, so measures across those years can change because of denominator size and not only because of the outcome; 2012 and 2026 are partial. Of 2,269,187 dated crashes, 18 (0.0008%) missing the injury count were excluded, while 25,874 (1.14%) with all five vehicle types blank/unknown were kept as a separate unavailable group rather than called non-emergency; missing slots did not drop crashes when another usable type was present.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,vehicle_involvement_group,measure,value,denominator_crashes,injury_crashes,persons_injured_sum
2012,Ambulance/fire-truck involved,share of crashes with >=1 injured person,0.13827993,593,82,150
2012,Other identifiable vehicle type,share of crashes with >=1 injured person,0.19604774,98374,19286,26552
2012,Vehicle type unavailable,share of crashes with >=1 injured person,0.43346008,1578,684,751
2013,Ambulance/fire-truck involved,share of crashes with >=1 injured person,0.14437555,1129,163,287
2013,Other identifiable vehicle type,share of crashes with >=1 injured person,0.19274625,200393,38625,53489
2013,Vehicle type unavailable,share of crashes with >=1 injured person,0.57387387,2220,1274,1352
2014,Ambulance/fire-truck involved,share of crashes with >=1 injured person,0.10299003,1204,124,199
2014,Other identifiable vehicle type,share of crashes with >=1 injured person,0.17804169,201919,35950,49448
2014,Vehicle type unavailable,share of crashes with >=1 injured person,0.49024974,2923,1433,1583
2015,Ambulance/fire-truck involved,share of crashes with >=1 injured person,0.11841155,1385,164,281
2015,Other identifiable vehicle type,share of crashes with >=1 injured person,0.17019247,213852,36396,49688
2015,Vehicle type unavailable,share of crashes with >=1 injured person,0.52934035,2471,1308,1400
2016,Ambulance/fire-truck involved,share of crashes with >=1 injured person,0.08879023,901,80,128
2016,Other identifiable vehicle type,share of crashes with >=1 injured person,0.18857014,225497,42522,58465
2016,Vehicle type unavailable,share of crashes with >=1 injured person,0.42399534,3434,1456,1724
2017,Ambulance/fire-truck involved,share of crashes with >=1 injured person,0.09911055,787,78,140
2017,Other identifiable vehicle type,share of crashes with >=1 injured person,0.18982685,228877,43447,59505
2017,Vehicle type unavailable,share of crashes with >=1 injured person,0.73198198,1332,975,1011
2018,Ambulance/fire-truck involved,share of crashes with >=1 injured person,0.11398964,772,88,141
2018,Other identifiable vehicle type,share of crashes with >=1 injured person,0.19400922,229386,44503,60765
2018,Vehicle type unavailable,share of crashes with >=1 injured person,0.72019986,1401,1009,1034
2019,Ambulance/fire-truck involved,share of crashes with >=1 injured person,0.10471807,869,91,172
2019,Other identifiable vehicle type,share of crashes with >=1 injured person,0.21082213,209238,44112,60136
2019,Vehicle type unavailable,share of crashes with >=1 injured person,0.76287165,1379,1052,1083
2020,Ambulance/fire-truck involved,share of crashes with >=1 injured person,0.10328638,1065,110,194
2020,Other identifiable vehicle type,share of crashes with >=1 injured person,0.29131385,110774,32270,43584
2020,Vehicle type unavailable,share of crashes with >=1 injured person,0.74976830,1079,809,837
2021,Ambulance/fire-truck involved,share of crashes with >=1 injured person,0.12078431,1275,154,251
2021,Other identifiable vehicle type,share of crashes with >=1 injured person,0.34708502,108011,37489,50552
2021,Vehicle type unavailable,share of crashes with >=1 injured person,0.74508261,1271,947,982
2022,Ambulance/fire-truck involved,share of crashes with >=1 injured person,0.13327815,1208,161,240
2022,Other identifiable vehicle type,share of crashes with >=1 injured person,0.37355754,101216,37810,50499
2022,Vehicle type unavailable,share of crashes with >=1 injured person,0.79425837,1463,1162,1194
2023,Ambulance/fire-truck involved,share of crashes with >=1 injured person,0.17478261,1150,201,331
2023,Other identifiable vehicle type,share of crashes with >=1 injured person,0.41305459,93898,38785,52611
2023,Vehicle type unavailable,share of crashes with >=1 injured person,0.81975625,1559,1278,1310
2024,Ambulance/fire-truck involved,share of crashes with >=1 injured person,0.17640808,941,166,260
2024,Other identifiable vehicle type,share of crashes with >=1 injured person,0.43439678,88799,38574,52426
2024,Vehicle type unavailable,share of crashes with >=1 injured person,0.82487310,1576,1300,1344
2025,Ambulance/fire-truck involved,share of crashes with >=1 injured person,0.19754464,896,177,278
2025,Other identifiable vehicle type,share of crashes with >=1 injured person,0.43079125,83147,35819,48070
2025,Vehicle type unavailable,share of crashes with >=1 injured person,0.83300067,1503,1252,1286
2026,Ambulance/fire-truck involved,share of crashes with >=1 injured person,0.14946619,281,42,66
2026,Other identifiable vehicle type,share of crashes with >=1 injured person,0.41275840,35459,14636,19977
2026,Vehicle type unavailable,share of crashes with >=1 injured person,0.81725146,684,559,577

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
pwd && ls
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json,pathlib; p=pathlib.Path('out'); plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; o=json.loads((p/'options.json').read_text()); assert len(o['options'])==2 and abs(sum(x['probability'] for x in o['options'])-1)<1e-9; assert all((p/f'option_{i}.png').is_file() and (p/f'values_{i}.csv').is_file() and (p/f'check_{i}.csv').is_file() for i in (1,2)); print('JSON valid; both options have chart, values, and data-check files.')"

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