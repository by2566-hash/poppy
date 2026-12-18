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
metric: Mean number of persons injured plus persons killed per eligible crash
denominator: Count of eligible crashes in each exclusive vehicle group with nonmissing overall injury and death counts
grouping: 2017-2025 crashes with an SUV/sport-utility type code and no sedan code versus a sedan code and no SUV/sport-utility code, searching vehicle_type_code1 through vehicle_type_code5
chart_type: horizontal bar chart
probability: 0.45
WRITTEN ANSWER:
Eligible SUV/station-wagon-proxy crashes averaged 0.360 injured or killed people per crash, compared with 0.365 in sedan-proxy crashes. For complete calendar years 2017-2025, among NYC police-reported crashes with nonmissing overall injury and death counts, each eligible crash is counted once as SUV/station-wagon proxy when any of vehicle_type_code1-5 contains SUV or sport utility and no sedan code, or sedan proxy when any contains sedan and no SUV/sport-utility code; the chart shows total injured plus killed people divided by eligible crashes: 0.360 (130,394/361,817) versus 0.365 (192,322/526,605). This is a defensible comparison of crash-level harm burden per crash, but it cannot establish vehicle-specific danger or risk per mile because outcomes cover the whole crash, and the SUV/sport-utility labels combine station wagons; crashes with both or neither target group are excluded. The denominator is crash rows: sedan-proxy crashes fell by 32,760 between 2019 (79,352) and 2020 (46,592), the largest adjacent-year change in either group, so an annual shift across those years could come from the denominator change rather than the outcome; these values pool years and are not a trend. The check led us to exclude 2012-2016 (957,874 crashes, with partial 2012 and a vehicle-label transition) and partial 2026 (36,424 crashes, including 8,877/36,424 missing death counts), filter missing 2017-2025 outcomes (17/1,274,889 injury counts and 34/1,274,889 death counts), and omit crashes with both target classes (275,360) or neither (111,081); we retain a target-group crash when a known type appears in any slot, although code1 was unclassified in 25/361,817 SUV-proxy and 37/526,605 sedan-proxy crashes, code2 was unfilled in 31.36% and 30.38% of those groups, and whole-file code2 missingness rose from 20.04% in 2017 to 34.45% in 2025, so unfilled slots can conceal a vehicle type.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
vehicle_group,eligible_crashes,persons_injured,persons_killed,persons_injured_or_killed,measure
Sedan proxy,526605,191645.0,677.0,192322.0,0.3652111164914879
SUV / station-wagon proxy,361817,129689.0,705.0,130394.0,0.3603866042778532

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 -c "import duckdb, pandas, matplotlib; print('duckdb', duckdb.__version__)"
# bash
ls -ld .
# bash
mkdir out
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 -c "import csv,json,pathlib; p=pathlib.Path('out'); o=json.loads((p/'options.json').read_text()); assert len(o['options'])==2 and abs(sum(x['probability'] for x in o['options'])-1)<1e-9; plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; assert all(x['final_plan']['years']=='2017-2025 inclusive; complete calendar years' for x in plans); checks=[]; exec(\"for i in (1,2):\\n with open(p/f'check_{i}.csv', newline='') as f: checks.append(list(csv.DictReader(f)))\"); assert checks[0]==checks[1]; vals=[]; exec(\"for i in (1,2):\\n with open(p/f'values_{i}.csv', newline='') as f: vals.append(list(csv.DictReader(f)))\"); assert [r['vehicle_group'] for r in vals[0]]==['Sedan proxy','SUV / station-wagon proxy']; assert int(vals[0][0]['eligible_crashes'])==526605 and int(vals[0][1]['eligible_crashes'])==361817; assert int(vals[0][0]['crashes_with_injury_or_death'])==144849 and int(vals[0][1]['crashes_with_injury_or_death'])==100213; assert int(vals[1][0]['persons_injured_or_killed'])==192322 and int(vals[1][1]['persons_injured_or_killed'])==130394; assert all((p/f'option_{i}.png').stat().st_size>0 for i in (1,2)); print('JSON, plans, check files, chart files, and plotted data validated; probabilities sum to', sum(x['probability'] for x in o['options']))"
# bash
python3 -c "import csv,json,pathlib; p=pathlib.Path('out'); o=json.loads((p/'options.json').read_text()); assert len(o['options'])==2 and abs(sum(x['probability'] for x in o['options'])-1)<1e-9; plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; assert all(x['final_plan']['years']=='2017-2025 inclusive; complete calendar years' for x in plans); checks=[]; exec(\"for i in (1,2):\\n with open(p/f'check_{i}.csv', newline='') as f: checks.append(list(csv.DictReader(f)))\"); assert checks[0]==checks[1]; vals=[]; exec(\"for i in (1,2):\\n with open(p/f'values_{i}.csv', newline='') as f: vals.append(list(csv.DictReader(f)))\"); assert [r['vehicle_group'] for r in vals[0]]==['Sedan proxy','SUV / station-wagon proxy']; assert int(vals[0][0]['eligible_crashes'])==526605 and int(vals[0][1]['eligible_crashes'])==361817; assert int(vals[0][0]['crashes_with_injury_or_death'])==144849 and int(vals[0][1]['crashes_with_injury_or_death'])==100213; assert float(vals[1][0]['persons_injured_or_killed'])==192322 and float(vals[1][1]['persons_injured_or_killed'])==130394; assert all((p/f'option_{i}.png').stat().st_size>0 for i in (1,2)); print('JSON, plans, check files, chart files, and plotted data validated; probabilities sum to', sum(x['probability'] for x in o['options']))"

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