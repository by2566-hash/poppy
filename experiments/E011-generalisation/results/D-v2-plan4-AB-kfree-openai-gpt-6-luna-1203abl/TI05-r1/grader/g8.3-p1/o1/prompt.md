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
metric: Number of police-reported crashes per calendar month among rows assigned to Manhattan, for calendar years 2022 through 2025
denominator: Count of crash rows; no vehicle-exposure denominator is available
grouping: Calendar year and calendar month
chart_type: Monthly time-series line chart, one line per calendar year
probability: 0.55
WRITTEN ANSWER:
This dataset cannot determine whether vehicle-level crash risk in the toll zone fell; in the broader Manhattan count, 2025 exceeded 2024 in 10 of 12 same-month comparisons and had 13229 rows versus 11903. This dataset answers the question only partly: it has no vehicle-exposure denominator and borough records do not isolate the toll zone, so it cannot estimate crash risk per vehicle or establish an effect of pricing. The chart counts police-reported crash rows assigned to Manhattan per calendar month, with month-of-year lines for 2022–2025; 2025 counts exceeded 2024 in 10 of 12 same-month comparisons (13229 versus 11903 annual rows). A Manhattan-wide count is a defensible broad proxy for reported crash frequency and supports a seasonal comparison, but it leaves exact toll-zone counts, vehicle risk, and causal attribution unanswered. Checks found 109093 of 377356 dated candidate rows with borough missing/unknown/default (and 0 unexpected labels), which were excluded; the Manhattan row population increased from 11903 in 2024 to 13229 in 2025 (+1326, the largest neighboring-year change), so count changes across those years can reflect the larger row-count base rather than vehicle-level risk and should be compared with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,month,crash_count
2022,1,781
2022,2,862
2022,3,998
2022,4,1022
2022,5,1105
2022,6,1153
2022,7,1045
2022,8,1019
2022,9,1088
2022,10,1068
2022,11,886
2022,12,961
2023,1,857
2023,2,723
2023,3,1006
2023,4,931
2023,5,1118
2023,6,1093
2023,7,970
2023,8,1025
2023,9,1026
2023,10,1138
2023,11,965
2023,12,971
2024,1,841
2024,2,791
2024,3,892
2024,4,857
2024,5,1071
2024,6,1047
2024,7,909
2024,8,1008
2024,9,1042
2024,10,1109
2024,11,1153
2024,12,1183
2025,1,878
2025,2,850
2025,3,1056
2025,4,1092
2025,5,1286
2025,6,1162
2025,7,1102
2025,8,1104
2025,9,1250
2025,10,1213
2025,11,1100
2025,12,1136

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
python -c "import json,csv,pathlib; p=pathlib.Path('out'); opts=json.loads((p/'options.json').read_text()); assert len(opts['options']) == 2; assert abs(sum(o['probability'] for o in opts['options'])-1) < 1e-9; plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; assert all(x['stage']=='final plan' and x['limitations'] for x in plans); v1=list(csv.DictReader((p/'values_1.csv').open())); v2=list(csv.DictReader((p/'values_2.csv').open())); assert len(v1)==48 and len(v2)==144; print('JSON valid; probabilities sum to 1; plans and 48/144 plotted rows verified.')"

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