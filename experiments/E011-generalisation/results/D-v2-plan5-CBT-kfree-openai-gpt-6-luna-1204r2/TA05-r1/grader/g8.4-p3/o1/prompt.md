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
metric: Annual share of qualifying crash rows with number_of_persons_injured > 0, for full calendar years 2017–2025.
denominator: Annual number of qualifying crash rows in each group with a nonmissing, nonnegative number_of_persons_injured; one count per crash per group.
grouping: Calendar year and crash cohort: any vehicle_type_code1-5 value matching SUV/sport-utility/Suburban/SUBN (including the combined station-wagon/sport-utility label) versus any whole-word SEDAN value (including 2 dr and 4 dr sedan); groups may overlap.
chart_type: Line chart of annual percentages
probability: 0.6
WRITTEN ANSWER:
The injury-involved crash share is slightly lower for SUV/sport-utility-coded crashes through 2020, then slightly higher in 2021–2025, reaching 41.35% versus 40.55% for sedan-coded crashes in 2025. This partly answers the question by comparing, for each full calendar year 2017–2025, the share of NYC police-reported one-row-per-crash records with a nonmissing, nonnegative injury total and number_of_persons_injured > 0 among crashes whose five vehicle-type fields match SUV/sport utility/Suburban/SUBN (including the combined station-wagon/sport-utility label) or whole-word SEDAN (including 2 dr/4 dr sedan); each crash counts once within any applicable group, and the groups can overlap. The SUV-coded share is slightly lower through 2020 but higher in 2021–2025, reaching 41.35% versus 40.55% in 2025; this measures crash-level injury involvement, not injury caused by a particular vehicle or risk per mile, so it leaves individual-vehicle danger unanswered. The largest neighboring-year denominator change in the check is 2019–2020, when sedan-coded crashes fell by 62,035 (133,178 to 71,143) and SUV-coded crashes by 59,027 (116,089 to 57,062), so a change in share across those years can come from the changed crash-count denominator as well as the outcome and warrants caution. I exclude partial 2012 (July–December) and 2026 (through June 11), 2016 because vehicle_type_code1 labels shifted (4 dr sedan: 39,633 in 2016 to 44 in 2017; Sedan: 54,858 to 113,309), and 13 target-population rows with missing injury totals; I keep a crash if another of its five type fields identifies a group despite missing vehicle_type_code2, whose missing/unknown share rises from 20.0% (46,249/231,007) in 2017 to 34.4% (29,426/85,546) in 2025, so a difference across these years may reflect vehicle-type recording rather than injury outcome; crashes with neither selected label are outside the groups.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,vehicle_group,numerator,denominator,share,percent,metric,population_definition
2017,SUV / sport-utility coded,20669,115135,0.17951969,17.95196943,Crash rows with at least one person injured,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2017,Sedan coded,28361,155715,0.18213403,18.21340269,Crash rows with at least one person injured,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2018,SUV / sport-utility coded,22435,122095,0.18375036,18.37503583,Crash rows with at least one person injured,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2018,Sedan coded,27959,149616,0.18687172,18.68717249,Crash rows with at least one person injured,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2019,SUV / sport-utility coded,22907,116089,0.19732274,19.73227438,Crash rows with at least one person injured,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2019,Sedan coded,27267,133178,0.20474102,20.47410233,Crash rows with at least one person injured,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2020,SUV / sport-utility coded,15748,57062,0.27598051,27.59805124,Crash rows with at least one person injured,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2020,Sedan coded,20058,71143,0.28193919,28.19391929,Crash rows with at least one person injured,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2021,SUV / sport-utility coded,17955,53263,0.33710080,33.71008017,Crash rows with at least one person injured,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2021,Sedan coded,23125,69158,0.33437925,33.43792475,Crash rows with at least one person injured,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2022,SUV / sport-utility coded,17581,48921,0.35937532,35.93753194,Crash rows with at least one person injured,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2022,Sedan coded,22503,63386,0.35501530,35.50153031,Crash rows with at least one person injured,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2023,SUV / sport-utility coded,18016,44991,0.40043564,40.04356427,Crash rows with at least one person injured,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2023,Sedan coded,22205,57065,0.38911767,38.91176728,Crash rows with at least one person injured,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2024,SUV / sport-utility coded,17590,41904,0.41976900,41.97689958,Crash rows with at least one person injured,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2024,Sedan coded,21652,53072,0.40797407,40.79740730,Crash rows with at least one person injured,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2025,SUV / sport-utility coded,15735,38049,0.41354569,41.35456911,Crash rows with at least one person injured,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2025,Sedan coded,20131,49639,0.40554806,40.55480570,Crash rows with at least one person injured,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls data
# bash
ls
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/analysis.py
# bash
python out/analysis.py
# bash
python -c 'import json, pathlib, pandas as pd; p=pathlib.Path("out"); plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2)]; opts=json.loads((p/"options.json").read_text()); assert len(opts["options"])==2; assert abs(sum(o["probability"] for o in opts["options"])-1)<1e-9; assert all((p/f"option_{i}.png").exists() and (p/f"values_{i}.csv").exists() and (p/f"check_{i}.csv").exists() for i in (1,2)); print("valid JSON; probabilities sum to", sum(o["probability"] for o in opts["options"])); [print(i, pd.read_csv(p/f"values_{i}.csv").query("year == 2025")[["vehicle_group","numerator","denominator","percent"]].to_dict("records")) for i in (1,2)]'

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