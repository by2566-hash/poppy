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
metric: Annual percentage of qualifying crashes with at least one person killed (number_of_persons_killed > 0)
denominator: Qualifying SUV-only or sedan-only crashes in that calendar year with a nonmissing number_of_persons_killed value
grouping: Exclusive SUV-only crash involvement versus exclusive sedan-only crash involvement (sedan labels are the available proxy for regular cars), inferred from clear text in vehicle_type_code1-5
chart_type: line chart
probability: 0.45
WRITTEN ANSWER:
SUV-only crashes had a higher fatal-crash share than sedan-only crashes in every year shown, including 0.296% versus 0.142% in 2025, but this does not establish per-vehicle danger. For each complete year 2016-2025, the chart shows crashes with number_of_persons_killed > 0 divided by exclusive-group crashes with a nonmissing death count; SUV-only means any of vehicle_type_code1-5 contains SUV or SPORT UTILITY and none contains SEDAN, while sedan-only (the available proxy for regular cars) is the converse, and SUV-only crashes had a higher share every year, including 0.296% versus 0.142% in 2025. This is a defensible comparison of crash-level fatal involvement, but it cannot assign a death to a particular vehicle or measure risk per mile, trip, or vehicle. The final scope excludes partial 2012 and 2026 and 2012-2015 because clear sedan-only labels numbered just 8, 25, 66, and 76 versus 31,932, 70,441, 74,133, and 83,800 SUV-only crashes; all ten selected years are complete and no crash dates are missing. In 2016-2025, 319,579 crashes identifying both types and 151,203 with neither type clear are excluded, and 24 qualifying crashes with missing death counts are excluded rather than treated as nonfatal; the largest neighboring-year denominator change was 32,760 fewer sedan-only crashes from 2019 to 2020 (SUV-only fell by 29,754), so a rise or fall in the share can result from the denominator change even without a change in fatal-crash outcomes and should be compared with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,group,outcome_crashes,eligible_crashes,percent
2016,SUV-only,69,58842,0.117263
2016,sedan-only,61,86648,0.070400
2017,SUV-only,64,58265,0.109843
2017,sedan-only,76,98856,0.076880
2018,SUV-only,87,64251,0.135406
2018,sedan-only,61,91776,0.066466
2019,SUV-only,83,62261,0.133310
2019,sedan-only,61,79352,0.076873
2020,SUV-only,67,32507,0.206109
2020,sedan-only,77,46592,0.165264
2021,SUV-only,81,31621,0.256159
2021,sedan-only,92,47525,0.193582
2022,SUV-only,80,30404,0.263123
2022,sedan-only,92,44872,0.205028
2023,SUV-only,68,29169,0.233124
2023,sedan-only,76,41329,0.183890
2024,SUV-only,84,27658,0.303710
2024,sedan-only,50,38951,0.128366
2025,SUV-only,76,25683,0.295916
2025,sedan-only,53,37354,0.141886


CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python out/check_data.py
# bash
python out/check_data.py
# bash
python out/check_data.py
# bash
python out/analyze.py
# bash
python out/analyze.py
# bash
python out/analyze.py
# bash
python -c "import json,pandas as pd; from pathlib import Path; root=Path('out'); options=json.loads((root/'options.json').read_text()); assert len(options['options'])==2 and abs(sum(x['probability'] for x in options['options'])-1)<1e-9; [json.loads((root/f'plan_{i}.json').read_text()) for i in (1,2)]; checks={i:dict(zip((d:=pd.read_csv(root/f'check_{i}.csv')).fact,d.value)) for i in (1,2)}; [(lambda v,i: [(_ for _ in ()).throw(AssertionError((i,row.year,row.group,row.eligible_crashes))) for row in v.itertuples() if int(checks[i][f'year_{row.year}_{row.group}_usable_denominator_rows_after_missing_outcome_exclusion']) != row.eligible_crashes])(pd.read_csv(root/f'values_{i}.csv'),i) for i in (1,2)]; assert all((root/f'option_{i}.png').stat().st_size>0 for i in (1,2)); print('JSON valid; values denominators match checks; chart files present; probabilities sum to 1.')"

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