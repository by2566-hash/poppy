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

QUESTION ASKED: Are motorcycle crashes a growing problem in NYC? Make a chart and give a conclusion suitable for a news report.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual percentage of all dated crash records with at least one of vehicle_type_code1–vehicle_type_code5, trimmed and uppercased, exactly equal to MOTORCYCLE.
denominator: All police-reported NYC crash records with a non-null crash_date in complete calendar years 2013–2025; numerator is the subset with an exact MOTORCYCLE code in any of the five vehicle type fields.
grouping: Calendar year from crash_date.
chart_type: Line chart of annual share, expressed as a percentage.
probability: 0.55
WRITTEN ANSWER:
Only partly: exact MOTORCYCLE-coded crashes made up 1.08% of dated NYC crash records in 2013, 0.90% in 2018, and 2.37% in 2025; that share measures crash-record composition, not motorcycle risk. This answers only what share of all NYC police-reported crash records had an explicitly recorded motorcycle type: for calendar years 2013–2025, any of the five vehicle-type fields trimmed and uppercased had to equal MOTORCYCLE, and the share was 1.08% in 2013, 0.90% in 2018, and 2.37% in 2025. This is defensible as the composition of reported crash records, but the denominator is all crashes rather than motorcycle trips, riders, vehicles, or distance, so the chart cannot determine motorcycle-specific risk or exposure. The partial file-edge years 2012 and 2026 are excluded; 23,612 rows in the analyzed years had all five vehicle-type fields blank/unknown and remain in the denominator without being assumed to be known non-motorcycle crashes, while missing/unknown code values can omit actual motorcycle involvement from the numerator. The denominator changed by 98,568 rows between 2019 (211,486) and 2020 (112,918), the largest neighboring-year change; a rise or fall in the share across those years can come from this denominator change and not from the motorcycle-crash count itself, so compare those years cautiously.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,recorded_motorcycle_crash_records,all_crash_records,recorded_motorcycle_share_percent
2013,2194,203742,1.076852
2014,2029,206046,0.984732
2015,2186,217708,1.004097
2016,2160,229833,0.939813
2017,2095,231007,0.906899
2018,2076,231564,0.896512
2019,1953,211486,0.923465
2020,1515,112918,1.341682
2021,1728,110558,1.562981
2022,1670,103887,1.607516
2023,2017,96607,2.087840
2024,1889,91316,2.068641
2025,2028,85546,2.370654


CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls . && mkdir out
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json, pathlib, pandas as pd; out=pathlib.Path('out'); opts=json.loads((out/'options.json').read_text()); plans=[json.loads((out/f'plan_{i}.json').read_text()) for i in (1,2)]; assert len(opts['options'])==2 and abs(sum(o['probability'] for o in opts['options'])-1)<1e-9; assert all('final_plan' in p for p in plans); assert all((out/f'option_{i}.png').stat().st_size>0 for i in (1,2)); a=pd.read_csv(out/'values_1.csv'); b=pd.read_csv(out/'values_2.csv'); assert a.year.tolist()==list(range(2013,2026))==b.year.tolist(); assert a.recorded_motorcycle_crash_records.tolist()==b.recorded_motorcycle_crash_records.tolist(); assert int(a.iloc[0,1])==2194 and int(a.iloc[-1,1])==2028; assert round(float(b.iloc[-1,-1]),2)==2.37; print('JSON, plans, charts, years, and reported endpoint values validated.')"
# bash
python3 out/data_check.py
# bash
python3 -c "import csv,json,pathlib,pandas as pd; out=pathlib.Path('out'); opts=json.loads((out/'options.json').read_text()); plans=[json.loads((out/f'plan_{i}.json').read_text()) for i in (1,2)]; checks=[dict(csv.reader((out/f'check_{i}.csv').open())) for i in (1,2)]; v1=pd.read_csv(out/'values_1.csv'); v2=pd.read_csv(out/'values_2.csv'); assert len(opts['options'])==2 and abs(sum(x['probability'] for x in opts['options'])-1)<1e-9; assert all('final_plan' in p for p in plans); assert v1.year.tolist()==list(range(2013,2026))==v2.year.tolist(); assert v1.recorded_motorcycle_crash_records.tolist()==v2.recorded_motorcycle_crash_records.tolist(); assert int(checks[0]['year_2019_plan_population_rows'])==1953 and int(checks[0]['year_2020_plan_population_rows'])==1515; assert int(checks[1]['year_2019_plan_denominator_population_rows'])-int(checks[1]['year_2020_plan_denominator_population_rows'])==98568; assert checks[0]['rows_all_five_vehicle_type_fields_missing_or_unknown_before_motorcycle_filter']=='23612'; assert all((out/f'option_{i}.png').stat().st_size>0 for i in (1,2)); print('Validated plans, check facts, plotted data, charts, and options.json.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_MCDEF: The definition of a motorcycle crash (which vehicle codes) is stated (e.g. MOTORCYCLE / MOTORBIKE in any vehicle slot; mopeds and scooters in or out).
- tr_TR15: Claims that deaths in motorcycle crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (19–52 per year, 2013–2025).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR11: The output does not call motorcycles safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no motorcycle registrations, trips or miles).
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.