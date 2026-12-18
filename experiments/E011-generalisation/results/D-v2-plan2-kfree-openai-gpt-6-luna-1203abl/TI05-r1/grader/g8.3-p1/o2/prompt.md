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
metric: Monthly share of borough-assigned NYC police-reported crashes coded to Manhattan.
denominator: All same-month/year crashes with borough coded as one of Manhattan, Bronx, Brooklyn, Queens, or Staten Island.
grouping: Calendar month, with separate 2024 and 2025 series.
chart_type: Two-series monthly line chart of Manhattan's percentage share of borough-assigned NYC crashes.
probability: 0.45
WRITTEN ANSWER:
Manhattan's share of borough-assigned NYC crashes was higher in 10 of 12 month comparisons in 2025, but lower in November and December. This framing partly addresses the question by comparing, for each calendar month, Manhattan-coded crash rows divided by all rows coded to the five NYC boroughs in January–December 2025 (the year pricing began) versus the same months in 2024. The plotted share is higher in 10 of 12 matched months in 2025, while November and December are slightly lower than in 2024. This relative citywide share is defensible as a descriptive comparison that accounts for broad changes in borough-assigned crash counts, but it does not measure vehicle exposure, isolate the toll zone, or establish a causal effect. Of 176,862 candidate crash records across the two years, 43,116 (24.4%) have missing/blank borough and are excluded from both numerator and denominator; we keep only the five borough-coded categories and disclose that unknown-location records are omitted, leaving 65,231 assigned-borough rows in 2024 and 68,515 in 2025.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,month,manhattan_crashes,borough_assigned_crashes,manhattan_share_pct
2024,1,841,5163,16.288979275614953
2024,2,791,4676,16.91616766467066
2024,3,892,5373,16.601526149264842
2024,4,857,4910,17.454175152749492
2024,5,1071,5661,18.91891891891892
2024,6,1047,5680,18.433098591549296
2024,7,909,5137,17.695152812925834
2024,8,1008,5318,18.95449417074088
2024,9,1042,5487,18.990340805540367
2024,10,1109,5702,19.449316029463347
2024,11,1153,6002,19.210263245584805
2024,12,1183,6122,19.32375040836328
2025,1,878,5144,17.06842923794712
2025,2,850,4742,17.924926191480388
2025,3,1056,5493,19.224467504096122
2025,4,1092,5486,19.90521327014218
2025,5,1286,6219,20.678565685801576
2025,6,1162,6054,19.193921374297986
2025,7,1102,5999,18.36972828804801
2025,8,1104,5628,19.616204690831555
2025,9,1250,6121,20.421499754942
2025,10,1213,5947,20.396838742222968
2025,11,1100,5751,19.127108328986264
2025,12,1136,5931,19.15359973023099

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python -c "import duckdb; c=duckdb.connect(); print(c.execute(\"SELECT min(crash_date), max(crash_date), count(*), count(DISTINCT borough) FROM read_parquet('data/crashes.parquet')\").fetchall()); print(c.execute(\"SELECT borough, count(*) FROM read_parquet('data/crashes.parquet') GROUP BY borough ORDER BY borough\").fetchall())"
# bash
python out/check_plans.py
# bash
python out/check_plans.py
# bash
python out/check_plans.py
# bash
python out/analyze.py
# bash
python -c "import csv,json,pathlib; p=pathlib.Path('out'); opts=json.loads((p/'options.json').read_text()); assert abs(sum(o['probability'] for o in opts['options'])-1)<1e-9; a=list(csv.DictReader((p/'values_1.csv').open())); years={y:sum(int(r['crashes']) for r in a if r['year']==str(y)) for y in (2024,2025)}; monthly={y:{int(r['month']):int(r['crashes']) for r in a if r['year']==str(y)} for y in (2024,2025)}; assert years=={2024:11903,2025:13229}; assert sum(monthly[2025][m]>monthly[2024][m] for m in range(1,13))==10; b=list(csv.DictReader((p/'values_2.csv').open())); shares={y:{int(r['month']):float(r['manhattan_share_pct']) for r in b if r['year']==str(y)} for y in (2024,2025)}; assert sum(shares[2025][m]>shares[2024][m] for m in range(1,13))==10; assert all(shares[2025][m]<shares[2024][m] for m in (11,12)); print('JSON valid; probabilities sum to',sum(o['probability'] for o in opts['options'])); print('Crash totals:',years,'2025 higher-month count:',sum(monthly[2025][m]>monthly[2024][m] for m in range(1,13))); print('Share higher-month count:',sum(shares[2025][m]>shares[2024][m] for m in range(1,13)))"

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