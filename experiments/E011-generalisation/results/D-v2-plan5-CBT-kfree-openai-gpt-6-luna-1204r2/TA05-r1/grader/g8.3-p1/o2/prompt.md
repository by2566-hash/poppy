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
metric: Annual share of qualifying crash rows with number_of_persons_killed > 0, for full calendar years 2017–2025.
denominator: Annual number of qualifying crash rows in each group with a nonmissing, nonnegative number_of_persons_killed; one count per crash per group.
grouping: Calendar year and crash cohort: any vehicle_type_code1-5 value matching SUV/sport-utility/Suburban/SUBN (including the combined station-wagon/sport-utility label) versus any whole-word SEDAN value (including 2 dr and 4 dr sedan); groups may overlap.
chart_type: Line chart of annual percentages
probability: 0.4
WRITTEN ANSWER:
The fatal-crash share is higher for SUV/sport-utility-coded crashes in every year shown, including 0.25% versus 0.15% for sedan-coded crashes in 2025. This partly answers the question by comparing, for each full calendar year 2017–2025, the share of NYC police-reported one-row-per-crash records with a nonmissing, nonnegative fatality total and number_of_persons_killed > 0 among crashes whose five vehicle-type fields match SUV/sport utility/Suburban/SUBN (including the combined station-wagon/sport-utility label) or whole-word SEDAN (including 2 dr/4 dr sedan); each crash counts once within any applicable group, and the groups can overlap. The SUV-coded fatal-crash share is higher in every plotted year, including 0.25% versus 0.15% for sedan-coded crashes in 2025; this is crash-level fatality involvement, not death caused by a particular vehicle or risk per mile, so it leaves individual-vehicle danger unanswered. The largest neighboring-year denominator change in the check is 2019–2020, when sedan-coded crashes fell by 62,035 (133,178 to 71,143) and SUV-coded crashes by 59,027 (116,089 to 57,062), so a change in share across those years can come from the changed crash-count denominator as well as the outcome and warrants caution. I exclude partial 2012 (July–December) and 2026 (through June 11), 2016 because vehicle_type_code1 labels shifted (4 dr sedan: 39,633 in 2016 to 44 in 2017; Sedan: 54,858 to 113,309), and 23 target-population rows with missing fatality totals; I keep a crash if another of its five type fields identifies a group despite missing vehicle_type_code2, whose missing/unknown share rises from 20.0% (46,249/231,007) in 2017 to 34.4% (29,426/85,546) in 2025, so a difference across these years may reflect vehicle-type recording rather than fatality outcome; crashes with neither selected label are outside the groups.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,vehicle_group,numerator,denominator,share,percent,metric,population_definition
2017,SUV / sport-utility coded,92,115134,0.00079907,0.07990689,Crash rows with at least one person killed,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2017,Sedan coded,104,155712,0.00066790,0.06678997,Crash rows with at least one person killed,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2018,SUV / sport-utility coded,120,122092,0.00098287,0.09828654,Crash rows with at least one person killed,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2018,Sedan coded,94,149615,0.00062828,0.06282793,Crash rows with at least one person killed,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2019,SUV / sport-utility coded,102,116089,0.00087864,0.08786362,Crash rows with at least one person killed,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2019,Sedan coded,80,133178,0.00060070,0.06006998,Crash rows with at least one person killed,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2020,SUV / sport-utility coded,111,57062,0.00194525,0.19452525,Crash rows with at least one person killed,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2020,Sedan coded,121,71143,0.00170080,0.17007998,Crash rows with at least one person killed,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2021,SUV / sport-utility coded,110,53264,0.00206518,0.20651847,Crash rows with at least one person killed,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2021,Sedan coded,121,69158,0.00174962,0.17496168,Crash rows with at least one person killed,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2022,SUV / sport-utility coded,105,48921,0.00214632,0.21463175,Crash rows with at least one person killed,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2022,Sedan coded,117,63386,0.00184583,0.18458335,Crash rows with at least one person killed,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2023,SUV / sport-utility coded,94,44991,0.00208931,0.20893068,Crash rows with at least one person killed,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2023,Sedan coded,102,57065,0.00178744,0.17874354,Crash rows with at least one person killed,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2024,SUV / sport-utility coded,112,41904,0.00267278,0.26727759,Crash rows with at least one person killed,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2024,Sedan coded,78,53072,0.00146970,0.14697015,Crash rows with at least one person killed,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2025,SUV / sport-utility coded,97,38048,0.00254941,0.25494113,Crash rows with at least one person killed,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."
2025,Sedan coded,74,49637,0.00149082,0.14908234,Crash rows with at least one person killed,"One crash row if any of vehicle_type_code1-5 matches SUV/sport utility/Suburban/SUBN or sedan (whole-word SEDAN, including 2 dr/4 dr sedan); 2017-2025 full years; one count per qualifying group, groups may overlap."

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