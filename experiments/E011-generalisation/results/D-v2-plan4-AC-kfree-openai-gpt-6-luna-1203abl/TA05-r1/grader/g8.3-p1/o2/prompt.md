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
metric: Mean number of persons killed per crash involving at least one coded SUV or at least one coded regular passenger car.
denominator: Crashes with a nonmissing persons-killed value and at least one matching vehicle-type code for that category; one crash counts once per category, and may count in both categories.
grouping: SUV-involving crashes versus regular-passenger-car-involving crashes, using vehicle_type_code1 through vehicle_type_code5: SUV codes contain SUV or SPORT UTILITY, or identify SUBN/SUBURBAN (including observed misspelling SURBURBAN); regular passenger-car codes identify PASSENGER VEHICLE, SEDAN, COUPE, CONVERTIBLE, SMART CAR, or CAR.
chart_type: bar chart
probability: 0.4
WRITTEN ANSWER:
Partly: in complete 2013–2025 years, SUV-involving crashes averaged 0.001369 persons killed per crash (969,022 crashes), versus 0.001034 (1,409,708 crashes) for regular-car-involving crashes. Only partly: this is mean persons killed across a whole crash, per crash, for complete calendar years 2013–2025, where an SUV code contains SUV or SPORT UTILITY or identifies SUBN/SUBURBAN (including observed misspelling SURBURBAN) and a regular-car code identifies PASSENGER VEHICLE, SEDAN, COUPE, CONVERTIBLE, SMART CAR or CAR; the chart shows 0.001369 (969,022 crashes) versus 0.001034 (1,409,708). This is a defensible measure of crash-level fatality burden, with each crash counted once in any matching category, although a crash can appear in both and its deaths cannot be assigned to a particular vehicle. It leaves unanswered whether an SUV itself is more dangerous or has a higher risk per mile or trip, because neither vehicle-level casualty attribution nor driving exposure is available. Checks covered all 2,269,187 file rows: the five type slots respectively had 37,168, 545,407, 2,114,664, 2,233,541 and 2,259,294 missing/unknown/impossible entries and 22,979, 21,714, 1,045, 189 and 49 default/placeholder entries; rows were retained if any slot matched, the check found 8,913 missing fatality values and such rows were excluded if present in the final subsets, and partial 2012 (100,545 rows) and 2026 (36,424 rows) were excluded.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
crash_group,mean_number_of_persons_killed_per_crash,crashes_in_denominator
SUV-involving crashes,0.0013694220,969022
Regular-car-involving crashes,0.0010335474,1409708

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/data_checks.py
# bash
python3 out/data_checks.py
# bash
python3 -c "import duckdb; c=duckdb.connect(); print(c.execute(\"SELECT DISTINCT UPPER(TRIM(CAST(v AS VARCHAR))) FROM read_parquet('data/crashes.parquet'), UNNEST([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) t(v) WHERE v IS NOT NULL ORDER BY 1\").fetchall())"
# bash
python3 out/data_checks.py
# bash
python3 out/data_checks.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json, pathlib; p=pathlib.Path('out'); d=json.loads((p/'options.json').read_text()); assert abs(sum(o['probability'] for o in d['options'])-1)<1e-12; assert len(d['options'])==2; [(json.loads((p/f'plan_{i}.json').read_text()), list((p/f'check_{i}.csv').open()), (p/f'option_{i}.png').stat().st_size, list((p/f'values_{i}.csv').open())) for i in (1,2)]; print('options.json valid; probability sum:', sum(o['probability'] for o in d['options'])); print('plans, checks, charts and values files present')"
# bash
python3 -c "import csv,json,pathlib,re; p=pathlib.Path('out'); o=json.loads((p/'options.json').read_text())['options']; assert len(o)==2 and abs(sum(x['probability'] for x in o)-1)<1e-12; [(lambda v,x: (print(x['id'], v[0]['crash_group'], v[0][[k for k in v[0] if k.startswith('mean_')][0]], v[0]['crashes_in_denominator']), print(x['id'], v[1]['crash_group'], v[1][[k for k in v[1] if k.startswith('mean_')][0]], v[1]['crashes_in_denominator'])))(list(csv.DictReader((p/f'values_{x[\"id\"]}.csv').open())),x) for x in o]; assert all((p/f'option_{x[\"id\"]}.png').exists() for x in o); print('validated JSON, probabilities, plotted values, and chart files')"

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