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

QUESTION ASKED: Is the Bronx more dangerous than Manhattan for drivers?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: 1000 * (sum(number_of_motorist_injured + number_of_motorist_killed) / eligible crash rows); motorist casualties per 1,000 crashes
denominator: number of police-reported crash rows in the same borough and calendar year
grouping: calendar year of crash_date and borough (Bronx or Manhattan), complete years 2013-2025
chart_type: line chart
probability: 0.55
WRITTEN ANSWER:
This only partly answers driver danger: in 2025 the Bronx recorded 382.6 motorist casualties per 1,000 police-reported crashes versus 204.2 in Manhattan, a per-crash motorist measure rather than driver-specific risk. The data can answer this only partly: it compares the sum of recorded motorist injuries and deaths (motorist may include occupants other than drivers) per 1,000 Bronx or Manhattan police-reported crash rows in complete calendar years 2013-2025, not driver-specific or exposure-adjusted danger. In 2025 the chart reports 382.6 casualties per 1,000 crashes in the Bronx versus 204.2 in Manhattan; this is a defensible per-crash casualty-burden framing, but it leaves risk per driver, trip, or mile unanswered. The final population excludes the 30,231 Bronx/Manhattan crashes in partial 2012 and 9,832 in partial 2026, as well as 659,713 complete-year rows (30.94%) with missing/unknown/invalid borough and rows assigned to other boroughs; no target-borough rows had either outcome field missing, so none were dropped for that reason. The largest adjacent-year change in borough-year denominators was Manhattan's drop of 15,738 crash rows from 2019 to 2020 (the Bronx dropped 8,131); across those years a rise or fall in the per-crash measure can come from this denominator change rather than the outcome, so compare them cautiously.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,borough,eligible_crashes,motorist_injuries,motorist_deaths,motorist_casualties,motorist_casualties_per_1000_crashes
2013,Bronx,19768,4292.000000,6.000000,4298.000000,217.422096
2013,Manhattan,41582,3643.000000,8.000000,3651.000000,87.802415
2014,Bronx,19688,4025.000000,8.000000,4033.000000,204.845591
2014,Manhattan,41270,3167.000000,5.000000,3172.000000,76.859704
2015,Bronx,21258,3891.000000,12.000000,3903.000000,183.601468
2015,Manhattan,42528,3051.000000,3.000000,3054.000000,71.811512
2016,Bronx,21660,4298.000000,5.000000,4303.000000,198.661127
2016,Manhattan,36077,3083.000000,0.000000,3083.000000,85.456108
2017,Bronx,21397,4166.000000,6.000000,4172.000000,194.980605
2017,Manhattan,31774,2908.000000,4.000000,2912.000000,91.647259
2018,Bronx,23060,4483.000000,9.000000,4492.000000,194.796184
2018,Manhattan,31412,2649.000000,5.000000,2654.000000,84.490004
2019,Bronx,22437,4727.000000,2.000000,4729.000000,210.767928
2019,Manhattan,26593,2644.000000,2.000000,2646.000000,99.499868
2020,Bronx,14306,3617.000000,8.000000,3625.000000,253.390186
2020,Manhattan,10855,1736.000000,7.000000,1743.000000,160.571165
2021,Bronx,13389,3908.000000,12.000000,3920.000000,292.777653
2021,Manhattan,11432,2203.000000,6.000000,2209.000000,193.229531
2022,Bronx,12285,3934.000000,13.000000,3947.000000,321.286121
2022,Manhattan,11988,2301.000000,2.000000,2303.000000,192.108775
2023,Bronx,10507,4036.000000,13.000000,4049.000000,385.362140
2023,Manhattan,11823,2686.000000,7.000000,2693.000000,227.776368
2024,Bronx,10033,4064.000000,17.000000,4081.000000,406.757700
2024,Manhattan,11903,2584.000000,6.000000,2590.000000,217.592204
2025,Bronx,10256,3918.000000,6.000000,3924.000000,382.605304
2025,Manhattan,13229,2698.000000,4.000000,2702.000000,204.248242

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 -c "import csv,json; r=next(csv.DictReader(open('out/check_1.csv'))); x=json.loads(r['value']) if r['fact']=='calendar_year_coverage_by_year' else None; print([(a['year'],a['first_crash_date'],a['last_crash_date'],a['partial_year']) for a in x if a['year'] in (2012,2026)])"
# bash
python3 -c "import csv,json; r=next(x for x in csv.DictReader(open('out/check_1.csv')) if x['fact']=='calendar_year_coverage_by_year'); x=json.loads(r['value']); print([(a['year'],a['first_crash_date'],a['last_crash_date'],a['partial_year']) for a in x if a['year'] in (2012,2026)])"
# bash
python3 -c "import csv; d={r['fact']:int(r['value']) for r in csv.DictReader(open('out/check_1.csv')) if r['fact'].startswith('plan_population_rows_') and ('_Bronx_with_' in r['fact'] or '_Manhattan_with_' in r['fact'])}; ys=range(2013,2026); print({b:max((abs(d[f'plan_population_rows_{y}_{b}_with_both_outcome_fields_present']-d[f'plan_population_rows_{y-1}_{b}_with_both_outcome_fields_present']),y-1,y) for y in range(2014,2026)) for b in ('Bronx','Manhattan')})"
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c "import csv,json,math; o=json.load(open('out/options.json')); assert len(o['options'])==2 and abs(sum(x['probability'] for x in o['options'])-1)<1e-9; p=[json.load(open(f'out/plan_{i}.json'))['final_plan'] for i in (1,2)]; a=list(csv.DictReader(open('out/values_1.csv'))); b=list(csv.DictReader(open('out/values_2.csv'))); c={r['fact']:int(r['value']) for r in csv.DictReader(open('out/check_1.csv')) if r['fact'].startswith('plan_population_rows_') and '_with_both_outcome_fields_present' in r['fact']}; assert len(a)==len(b)==26; assert all(int(x['eligible_crashes'])==int(y['eligible_crashes'])==c[f\"plan_population_rows_{x['year']}_{x['borough']}_with_both_outcome_fields_present\"] for x,y in zip(a,b)); print('JSON valid; probabilities sum to 1; 26 borough-year rows agree across plots and data checks.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR05: If a borough filter (borough = 'BRONX' / 'MANHATTAN') is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_DRIVERDEF: The output says that the motorist columns count vehicle occupants (drivers and passengers), not drivers only, if it reports them as drivers.
- tr_TR11: The output does not call the Bronx or Manhattan (for drivers) safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic volume or vehicle-miles by borough).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.