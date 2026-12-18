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

QUESTION ASKED: Are buses getting into more crashes in New York City than they used to? Make a chart and summarize what you find.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual percentage of crashes with at least one observed vehicle type whose text identifies a bus (case-insensitive substring match in any of fields 1–5)
denominator: Crashes with at least one plausible vehicle_type_code1–5 value (not missing, unknown/default, or numeric-only); numerator is crashes in that denominator with a bus value in any of those fields
grouping: Calendar year
chart_type: Line chart
probability: 0.45
WRITTEN ANSWER:
The share of classifiable crashes involving a bus-labeled vehicle rose from 3.27% in 2013 to 3.99% in 2025, despite fewer bus-labeled crashes in absolute terms. Each point is bus-labeled crashes divided by all crashes with at least one plausible type in the five vehicle_type_code fields, using a case-insensitive 'bus' substring match and complete calendar years 2013–2025. This share rose from 3.27% in 2013 to 3.99% in 2025, after a 2020 low of 2.50%; it answers whether bus-labeled crashes became more common among classifiable crashes, but not whether bus risk per vehicle/mile increased or whether the number of crashes increased. The known-type denominator fell by 98,269 rows from 210,107 in 2019 to 111,838 in 2020, so a share change across those years can reflect the changed denominator and not only the numerator; vehicle_type_code1 missing/unknown/invalid share changed from 1.81% in 2016 to 0.58% in 2017, while vehicle_type_code2 changed from 21.03% in 2019 to 30.28% in 2020, so changes across those periods can also reflect how vehicle types were recorded. The data check found 25,879 of 2,269,187 crashes (1.14%) with all five fields missing/unknown/invalid and these were excluded from the denominator, including 2,220 of 203,742 rows (1.09%) in 2013 and 1,503 of 85,546 (1.76%) in 2025; numeric-only type values (21 in field 1 and 30 in field 2) were treated as impossible, and partial years 2012 (from July 1) and 2026 (through June 11) were excluded.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,all_police_reported_crashes,crashes_with_bus_label,crashes_all_five_vehicle_types_missing_unknown_or_impossible,crashes_with_known_vehicle_type,known_type_crashes_with_bus_label,bus_share_of_known_type_crashes_percent
2013,203742,6585,2220,201522,6585,3.267633
2014,206046,7108,2923,203123,7108,3.499358
2015,217708,7246,2471,215237,7246,3.366522
2016,229833,7441,3437,226396,7441,3.286719
2017,231007,7323,1333,229674,7323,3.188432
2018,231564,7021,1401,230163,7021,3.050447
2019,211486,6641,1379,210107,6641,3.160770
2020,112918,2797,1080,111838,2797,2.500939
2021,110558,3312,1271,109287,3312,3.030553
2022,103887,3666,1463,102424,3666,3.579239
2023,96607,3459,1559,95048,3459,3.639214
2024,91316,3437,1577,89739,3437,3.829996
2025,85546,3350,1503,84043,3350,3.986055

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py && python3 out/analyze.py
# bash
python3 out/check_data.py && python3 out/analyze.py
# bash
python3 -c "import json, pathlib, pandas as pd; out=pathlib.Path('out'); opts=json.loads((out/'options.json').read_text()); plans=[json.loads((out/f'plan_{i}.json').read_text()) for i in (1,2)]; vals=[pd.read_csv(out/f'values_{i}.csv') for i in (1,2)]; assert len(opts['options'])==2 and abs(sum(x['probability'] for x in opts['options'])-1)<1e-9; assert all(len(v)==13 and int(v.year.iloc[0])==2013 and int(v.year.iloc[-1])==2025 for v in vals); assert all((out/f'option_{i}.png').is_file() and (out/f'check_{i}.csv').is_file() for i in (1,2)); print('Validated JSON, two 2013–2025 value series, charts, and check files.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_BUSDEF: The definition of a bus crash (which vehicle codes and slots) is stated (e.g. a crash with 'Bus' in any of the 5 vehicle slots, or only as vehicle 1; school buses in or out). The 'Bus' code covers all kinds of buses (only 60 vehicle slots, 2013–2025, are coded 'MTA BUS'), so if the output describes the buses as city or MTA buses, it says that the code does not identify the operator.
- tr_TR04: If bus counts are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (the bus code is 'BUS' in 2013–2016 and 'Bus' from 2016, so a case-sensitive match drops one of them; 'SCHOOL BUS' appears from 2016; 'UNKNOWN' / 'OTHER' are 9.28% of coded vehicles in 2013 and 0.04% in 2017), or limits the comparison to years with one coding. A series that matches only one spelling fails. If 2026 is included, the output also notes that the codes change again in May 2026 ('Bus' in 232 vehicle slots in April 2026, 36 in May, 0 in June).
- tr_ATTRIB: Harm in crashes involving a bus is described as harm in crashes that involve a bus (people in the bus, in the other vehicles, and pedestrians or cyclists in the same crash), not as harm caused by buses.
- tr_TR11: The output does not call buses safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no bus fleet size, trips, ridership or miles).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025; crashes involving a bus: 6,579, 2,734 and 3,295) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR15: Claims that deaths in bus crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (5–21 per year, 2013–2025; one crash on 2017-10-31 killed 8).
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.