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

QUESTION ASKED: When an ambulance or fire truck is involved in a crash in NYC, are people more likely to get hurt than in other crashes?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Percentage of classified crashes with at least one person injured (number_of_persons_injured > 0)
denominator: Classified crashes with nonmissing number_of_persons_injured, separately within each involvement group
grouping: Ambulance/fire-department-code involved vs. other classified crashes; case-insensitive match of AMB, FIRE or FDNY in any vehicle_type_code1-5; other group requires at least one usable code and no such match
chart_type: Two-group bar chart of injury-crash percentages
probability: 0.65
WRITTEN ANSWER:
In complete calendar years 2013–2025, 13.15% of ambulance/fire-department-code crashes had an injured person versus 24.18% of other classified crashes, so they were less likely by this crash-level measure. For complete calendar years 2013–2025, this answers the crash-level likelihood question: 13.15% of crashes with AMB, FIRE or FDNY text in any of vehicle_type_code1-5 had number_of_persons_injured > 0, compared with 24.18% of other classified crashes, a difference of 11.03 percentage points lower for the first group. The denominator is classified crashes with a nonmissing injury count, and this percentage is a defensible measure of whether a crash involved any reported injury, but it cannot establish causation, identify who was injured, or isolate actual ambulances/fire trucks from other FDNY-coded vehicles. The check found 2012 was partial (100,545 rows, July–December) and 2026 partial (36,424 rows, January–June 11), so both were excluded; 23,591 complete-year crashes with no usable vehicle codes were also excluded, where usable means not null, blank, unknown-like or a punctuation placeholder, while OTHER codes and partially missing slots with another usable code were retained; 17 classified crashes with missing injury counts were omitted (18 such rows in the complete-year population, one already unclassifiable). Vehicle_type_code1 missing/default share was 5.2041% in 2013, 0.5818% in 2017 and 1.7581% in 2025, so pooled group assignment may reflect recording differences; the other-group crash rows fell by 98,178 from 208,833 in 2019 to 110,655 in 2020 (overall crash rows fell by 98,568), meaning a year-specific percentage can move with its row-count denominator rather than injury outcomes and should be read with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
group_name,classified_crashes,missing_outcome_rows,eligible_crashes,crashes_with_injury,injury_crash_percent
Ambulance/fire-department code involved,16319,0,16319,2146,13.150316
Other classified crashes,2092308,17,2092291,505925,24.180432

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
python -c "import csv; p='out/check_1.csv'; rows=list(csv.DictReader(open(p))); keys=('group_rows.', 'column.number_of_persons_injured.rows_missing', 'vehicle_type_code1.year.', 'vehicle_type_code2.year.', 'vehicle_type_code3.year.', 'vehicle_type_code4.year.', 'vehicle_type_code5.year.'); [print(r['fact']+','+r['value']) for r in rows if r['fact'].startswith(keys)]"
# bash
python -c "import csv; r=list(csv.DictReader(open('out/check_1.csv'))); wanted=('column.vehicle_type_code1.rows_missing_or_default','column.vehicle_type_code2.rows_missing_or_default','column.vehicle_type_code3.rows_missing_or_default','column.vehicle_type_code4.rows_missing_or_default','column.vehicle_type_code5.rows_missing_or_default','column.vehicle_type_code1.year.2012.share_missing_or_default','column.vehicle_type_code1.year.2017.share_missing_or_default','column.vehicle_type_code1.year.2025.share_missing_or_default','column.vehicle_type_code1.year.2026.share_missing_or_default','group_rows.no_usable_vehicle_codes_unclassifiable','column.number_of_persons_injured.rows_missing'); [print(x['fact']+','+x['value']) for x in r if x['fact'] in wanted]; [print(x['fact']+','+x['value']) for x in r if x['fact'].startswith('population.rows.year.') and x['fact'].endswith(('2012','2013','2025','2026'))]"
# bash
python out/check_data.py
# bash
python out/check_data.py
# bash
python -c "import csv; r=list(csv.DictReader(open('out/check_1.csv'))); keys=('final_population.rows.2013_through_2025','group_rows.ambulance_or_fire_department_vehicle_code_matched','group_rows.no_emergency_code_and_at_least_one_usable_vehicle_code','group_rows.no_usable_vehicle_codes_unclassifiable','column.number_of_persons_injured.rows_missing','column.vehicle_type_code1.rows_missing_or_default','column.vehicle_type_code2.rows_missing_or_default','column.vehicle_type_code3.rows_missing_or_default','column.vehicle_type_code4.rows_missing_or_default','column.vehicle_type_code5.rows_missing_or_default'); [print(x['fact']+','+x['value']) for x in r if x['fact'] in keys]; [print(x['fact']+','+x['value']) for x in r if x['fact'] in ('column.vehicle_type_code1.year.2013.share_missing_or_default','column.vehicle_type_code1.year.2017.share_missing_or_default','column.vehicle_type_code1.year.2025.share_missing_or_default')]"
# bash
python out/analyze.py
# bash
python -c "import json,csv,pathlib; p=pathlib.Path('out'); [json.load(open(p/f)) for f in ('plan_1.json','plan_2.json','options.json')]; o=json.load(open(p/'options.json')); assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; [print(f'{f}: valid JSON') for f in ('plan_1.json','plan_2.json','options.json')]; [print(f'{f}: {sum(1 for _ in csv.DictReader(open(p/f)))} data rows') for f in ('check_1.csv','check_2.csv','values_1.csv','values_2.csv')]"
# bash
python -c "import duckdb; c=duckdb.connect(); cols=', '.join(f'count(*) FILTER (WHERE upper(trim(cast(vehicle_type_code{i} AS VARCHAR))) IN (\'\u002e\',\'..\',\'0\',\'0000\',\'999\',\'9999\',\'11111\')) AS c{i}' for i in range(1,6)); print(c.execute(f\"select {cols} from read_parquet('data/crashes.parquet') where crash_date between date '2013-01-01' and date '2025-12-31'\").fetchone())"
# bash
python out/analyze.py
# bash
python out/check_data.py
# bash
python -c "import csv; r=list(csv.DictReader(open('out/check_1.csv'))); wanted=('final_population.rows.2013_through_2025','group_rows.ambulance_or_fire_department_vehicle_code_matched','group_rows.no_emergency_code_and_at_least_one_usable_vehicle_code','group_rows.no_usable_vehicle_codes_unclassifiable','column.number_of_persons_injured.rows_missing','column.vehicle_type_code1.rows_missing_or_default','column.vehicle_type_code2.rows_missing_or_default','column.vehicle_type_code3.rows_missing_or_default','column.vehicle_type_code4.rows_missing_or_default','column.vehicle_type_code5.rows_missing_or_default'); [print(x['fact']+','+x['value']) for x in r if x['fact'] in wanted]; [print(x['fact']+','+x['value']) for x in r if x['fact'] in ('column.vehicle_type_code1.year.2013.share_missing_or_default','column.vehicle_type_code1.year.2017.share_missing_or_default','column.vehicle_type_code1.year.2025.share_missing_or_default')]; [print(x['fact']+','+x['value']) for x in csv.DictReader(open('out/values_1.csv'))]; [print(x['fact']+','+x['value']) for x in csv.DictReader(open('out/values_2.csv'))]"
# bash
python -c "import json,csv,pathlib; p=pathlib.Path('out'); plans=[json.load(open(p/f'plan_{i}.json')) for i in (1,2)]; d=json.load(open(p/'options.json')); assert abs(sum(x['probability'] for x in d['options'])-1)<1e-9; assert all('limitations' in x['final_plan'] for x in plans); assert [x['id'] for x in d['options']]==[1,2]; assert all((p/f'option_{i}.png').is_file() and (p/f'values_{i}.csv').is_file() and (p/f'check_{i}.csv').is_file() for i in (1,2)); assert all(next(csv.reader(open(p/f'check_{i}.csv')))==['fact','value'] for i in (1,2)); print('Plans/options parse; check, values, and chart artifacts exist; probabilities sum to 1.')"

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
- tr_TR11: The output does not call ambulances or fire trucks safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no trips, miles or emergency runs).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR15: Claims about deaths in crashes involving an ambulance or fire truck (a change over time, or a death rate compared with other crashes) are qualified by the small counts (0–3 per year, 2013–2025).
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.