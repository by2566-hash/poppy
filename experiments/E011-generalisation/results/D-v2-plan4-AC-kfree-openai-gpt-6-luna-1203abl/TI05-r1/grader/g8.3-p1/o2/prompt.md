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

QUESTION ASKED: Did congestion pricing, which started in January 2025, lower the crash risk per vehicle in Manhattan's toll zone? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: Number of police-reported crash records with number_of_persons_injured greater than zero per calendar month
denominator: No exposure denominator; raw count of crash records with a reported positive injury count
grouping: Calendar year and calendar month
chart_type: Line chart of monthly injury-involved crash counts by year
probability: 0.35
WRITTEN ANSWER:
Partly: Manhattan-borough crashes with at least one reported injury average 457.4 records per month in 2025 versus 406.3 in 2024, but the data cannot determine per-vehicle risk in the toll zone. This only partly addresses the question: for the complete 2024 and 2025 calendar years, it counts by calendar month Manhattan-borough crash records with a reported number_of_persons_injured value greater than zero; the monthly average is 406.3 records in 2024 and 457.4 in 2025. This is a defensible measure of injury-involved reported crash volume, but it has no vehicle-exposure denominator and borough-level Manhattan is broader than the toll zone, so it cannot establish per-vehicle toll-zone crash risk. The check found 43,116 of 176,862 planned-year records (24.38%) with missing, unknown, or nonstandard borough values; the final plan excludes them because they cannot be assigned to Manhattan, while the injury field is missing on 0 Manhattan records in the analysis base. Records span January 1 through December 31 and all 12 months are represented in each year.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,month,crash_count
2024,1,293
2024,2,332
2024,3,328
2024,4,343
2024,5,437
2024,6,436
2024,7,403
2024,8,457
2024,9,413
2024,10,496
2024,11,460
2024,12,477
2025,1,320
2025,2,325
2025,3,426
2025,4,440
2025,5,537
2025,6,483
2025,7,491
2025,8,495
2025,9,551
2025,10,532
2025,11,457
2025,12,432

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analysis.py
# bash
python3 -c "import csv, pathlib, collections; p=pathlib.Path('out'); [(lambda d: print(f'{f}:', {y: (sum(v), sum(v)/len(v)) for y,v in d.items()}))({y:[int(r['crash_count']) for r in csv.DictReader(open(p/f)) if int(r['year'])==y] for y in (2024,2025)}) for f in ('values_1.csv','values_2.csv')]"
# bash
python3 -c "import json,pathlib; p=pathlib.Path('out'); [json.load(open(p/f)) for f in ('plan_1.json','plan_2.json','options.json')]; required=['plan_1.json','plan_2.json','check_1.csv','check_2.csv','option_1.png','option_2.png','values_1.csv','values_2.csv','options.json']; print({name:(p/name).exists() for name in required}); o=json.load(open(p/'options.json'))['options']; print('probability_sum=',sum(x['probability'] for x in o))"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_PERVEHICLE: No traffic volume, vehicle count or entries to the zone is imported or assumed, and crash counts are not presented as risk per vehicle.
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_ZONEDEF: The output says how the area is defined (all of Manhattan, or a coordinate box) and that the borough field or coordinates do not identify the toll zone exactly.
- tr_TR05: If a borough filter (borough = 'MANHATTAN') is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: Whether congestion pricing lowered crash risk per vehicle cannot be determined from this data, because it has no traffic volume, and a before/after difference alone does not establish cause.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.