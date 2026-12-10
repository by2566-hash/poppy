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
metric: Mean number of persons injured per eligible crash, calculated as the sum of number_of_persons_injured divided by eligible crash rows.
denominator: Eligible crash rows with a nonmissing number_of_persons_injured value, separately for each vehicle-involvement group and year.
grouping: Recorded emergency-vehicle involvement: ambulance/fire truck versus no matching recorded vehicle type.
chart_type: Two-series line chart by year
probability: 0.25
WRITTEN ANSWER:
Mean injured persons per crash was lower in every observed year for crashes with a recorded ambulance/fire-truck type (0.14–0.31) than for crashes without a matching recorded type (0.24–0.59). I classify a crash as ambulance/fire-truck involved when any of vehicle_type_code1 through vehicle_type_code5 contains AMBULANCE or FIRE TRUCK case-insensitively; for each year, the metric is the sum of nonmissing number_of_persons_injured divided by the count of eligible crashes, and the mean was lower for recorded-involvement crashes every year (0.14–0.31 versus 0.24–0.59). This captures injury burden per police-reported NYC crash and gives crashes with multiple injured people greater weight, but does not directly answer the likelihood of any injury or establish emergency response or causation; missing and generic OTHER codes stay in no-match (OTHER occurs 22,973 times in vehicle_type_code1 and 21,697 times in vehicle_type_code2), and the 18 of 2,269,187 dated crashes with missing injury totals are excluded while 2012/2026 are partial. The largest adjacent-year denominator change was 98,764 fewer no-match crashes from 2019 (210,617) to 2020 (111,853), so a change in mean across those years may reflect a denominator shift as well as injury outcomes. Vehicle-type missingness also changed—vehicle_type_code1 was 2.661% in 2015 versus 0.584% in 2017 and vehicle_type_code2 was 21.032% in 2019 versus 33.461% in 2021—so annual differences may partly reflect how types were recorded.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,group,eligible_crashes,crashes_with_injury,total_persons_injured,share_crashes_with_injury,mean_persons_injured_per_crash
2012,No matching recorded type,99952,19970,27303,0.19979590203297584,0.2731611173363214
2012,Recorded ambulance/fire truck,593,82,150,0.13827993254637436,0.25295109612141653
2013,No matching recorded type,202613,39899,54841,0.19692221130924473,0.27066871326124187
2013,Recorded ambulance/fire truck,1129,163,287,0.14437555358724535,0.254207263064659
2014,No matching recorded type,204842,37383,51031,0.18249675359545406,0.24912371486316282
2014,Recorded ambulance/fire truck,1204,124,199,0.10299003322259136,0.16528239202657807
2015,No matching recorded type,216323,37704,51088,0.17429492009633743,0.236165363830938
2015,Recorded ambulance/fire truck,1385,164,281,0.1184115523465704,0.20288808664259927
2016,No matching recorded type,228931,43978,60189,0.1921015502487649,0.26291327954711247
2016,Recorded ambulance/fire truck,901,80,128,0.08879023307436182,0.14206437291897892
2017,No matching recorded type,230209,44422,60516,0.19296378508225134,0.2628741708621296
2017,Recorded ambulance/fire truck,787,78,140,0.09911054637865312,0.17789072426937738
2018,No matching recorded type,230787,45512,61799,0.19720348199855278,0.2677750479879716
2018,Recorded ambulance/fire truck,772,88,141,0.11398963730569948,0.18264248704663213
2019,No matching recorded type,210617,45164,61219,0.2144366314210154,0.29066504603142196
2019,Recorded ambulance/fire truck,869,91,172,0.1047180667433832,0.19792865362485615
2020,No matching recorded type,111853,33079,44421,0.29573636826906746,0.39713731415339776
2020,Recorded ambulance/fire truck,1065,110,194,0.10328638497652583,0.18215962441314554
2021,No matching recorded type,109282,38436,51534,0.35171391445983785,0.4715689683570945
2021,Recorded ambulance/fire truck,1275,154,251,0.1207843137254902,0.19686274509803922
2022,No matching recorded type,102679,38972,51693,0.37955180708810954,0.5034427682388803
2022,Recorded ambulance/fire truck,1208,161,240,0.13327814569536423,0.1986754966887417
2023,No matching recorded type,95457,40063,53921,0.41969682684350024,0.5648721413830311
2023,Recorded ambulance/fire truck,1150,201,331,0.17478260869565218,0.28782608695652173
2024,No matching recorded type,90375,39874,53770,0.4412060857538036,0.5949654218533886
2024,Recorded ambulance/fire truck,941,166,260,0.17640807651434645,0.2763018065887354
2025,No matching recorded type,84651,37071,49356,0.4379274905198994,0.5830527696069745
2025,Recorded ambulance/fire truck,895,177,278,0.19776536312849163,0.3106145251396648
2026,No matching recorded type,36143,15195,20554,0.42041335804996816,0.5686854992668013
2026,Recorded ambulance/fire truck,281,42,66,0.1494661921708185,0.23487544483985764

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py && python3 out/analyze.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 -c 'import json,csv,pathlib; p=pathlib.Path("out"); o=json.loads((p/"options.json").read_text()); assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; assert len(o["options"])==2; assert all(len(x["interpretation"].split(". "))>=3 for x in o["options"]); [(json.loads((p/f"plan_{i}.json").read_text()), list(csv.DictReader((p/f"check_{i}.csv").open())), list(csv.DictReader((p/f"values_{i}.csv").open()))) for i in (1,2)]; print("JSON, check/value CSVs, and option probabilities validated")'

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