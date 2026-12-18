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
- tr_TR04: If SUV and car groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'SPORT UTILITY / STATION WAGON' 2013–2016, 'STATION WAGON/SPORT UTILITY VEHICLE' from 2016), or limits the comparison to years with one coding.
- tr_ATTRIB: Harm in crashes involving SUVs or cars is described as harm in crashes that involve that vehicle type (any vehicle in the crash; crashes involving both types count in both groups), not as harm caused by that vehicle type.
- tr_TR11: The output does not call SUVs or cars safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no fleet size, trips or miles by vehicle type).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.