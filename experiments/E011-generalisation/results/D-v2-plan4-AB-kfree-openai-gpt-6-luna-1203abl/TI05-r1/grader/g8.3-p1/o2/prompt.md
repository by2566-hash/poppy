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
metric: Number of Manhattan police-reported crash rows per calendar month, grouped by latitude class: below 40.77°N, at/north of 40.77°N, or location unavailable/invalid
denominator: Count of crash rows in each latitude class; no vehicle-exposure denominator is available
grouping: Calendar year, calendar month, and latitude class; latitude below 40.77°N is a rough south-Manhattan proxy, latitude at/north is the comparison class, and missing/zero/impossible latitude is unavailable/invalid
chart_type: Monthly time-series small multiples by calendar year, with separate lines for the three latitude classes
probability: 0.45
WRITTEN ANSWER:
The data cannot establish whether toll-zone vehicle risk fell; under the latitude-below-40.77°N south-Manhattan proxy, 2025 monthly crash-row counts exceeded same-month 2024 counts in 8 of 12 months. This dataset answers the question only partly: it has no vehicle-exposure denominator and the file cannot delineate the toll-zone boundary, so it cannot estimate toll-zone crash risk per vehicle or establish an effect of pricing. The chart counts Manhattan police-reported crash rows per calendar month for 2022–2025, separating latitude below 40.77°N (rough south-Manhattan proxy), latitude at/north of 40.77°N, and location unavailable/invalid (missing, zero, or impossible latitude); the south-proxy 2025 count exceeded the same-month 2024 count in 8 of 12 months. This spatial framing is defensible as a rough comparison of where reported crashes are recorded, but it leaves the exact toll zone, exposure-adjusted risk, and causal attribution unanswered. Checks found 109093 of 377356 dated candidate rows with borough missing/unknown/default (and 0 unexpected labels), which were excluded; among the 48943 Manhattan rows, 891 missing and 877 zero latitudes (0 impossible latitudes) were kept in the unavailable/invalid class. Manhattan row population increased from 11903 in 2024 to 13229 in 2025 (+1326, the largest neighboring-year change), so count changes across those years can reflect the larger row-count base rather than vehicle-level risk and should be compared with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,month,latitude_class,crash_count
2022,1,South-Manhattan latitude proxy,399
2022,1,At/north of latitude cutoff,362
2022,1,Location unavailable/invalid,20
2022,2,South-Manhattan latitude proxy,439
2022,2,At/north of latitude cutoff,353
2022,2,Location unavailable/invalid,70
2022,3,South-Manhattan latitude proxy,577
2022,3,At/north of latitude cutoff,381
2022,3,Location unavailable/invalid,40
2022,4,South-Manhattan latitude proxy,551
2022,4,At/north of latitude cutoff,362
2022,4,Location unavailable/invalid,109
2022,5,South-Manhattan latitude proxy,543
2022,5,At/north of latitude cutoff,402
2022,5,Location unavailable/invalid,160
2022,6,South-Manhattan latitude proxy,602
2022,6,At/north of latitude cutoff,490
2022,6,Location unavailable/invalid,61
2022,7,South-Manhattan latitude proxy,563
2022,7,At/north of latitude cutoff,448
2022,7,Location unavailable/invalid,34
2022,8,South-Manhattan latitude proxy,577
2022,8,At/north of latitude cutoff,411
2022,8,Location unavailable/invalid,31
2022,9,South-Manhattan latitude proxy,640
2022,9,At/north of latitude cutoff,412
2022,9,Location unavailable/invalid,36
2022,10,South-Manhattan latitude proxy,606
2022,10,At/north of latitude cutoff,423
2022,10,Location unavailable/invalid,39
2022,11,South-Manhattan latitude proxy,511
2022,11,At/north of latitude cutoff,355
2022,11,Location unavailable/invalid,20
2022,12,South-Manhattan latitude proxy,526
2022,12,At/north of latitude cutoff,395
2022,12,Location unavailable/invalid,40
2023,1,South-Manhattan latitude proxy,471
2023,1,At/north of latitude cutoff,357
2023,1,Location unavailable/invalid,29
2023,2,South-Manhattan latitude proxy,424
2023,2,At/north of latitude cutoff,286
2023,2,Location unavailable/invalid,13
2023,3,South-Manhattan latitude proxy,569
2023,3,At/north of latitude cutoff,405
2023,3,Location unavailable/invalid,32
2023,4,South-Manhattan latitude proxy,538
2023,4,At/north of latitude cutoff,369
2023,4,Location unavailable/invalid,24
2023,5,South-Manhattan latitude proxy,604
2023,5,At/north of latitude cutoff,463
2023,5,Location unavailable/invalid,51
2023,6,South-Manhattan latitude proxy,606
2023,6,At/north of latitude cutoff,473
2023,6,Location unavailable/invalid,14
2023,7,South-Manhattan latitude proxy,543
2023,7,At/north of latitude cutoff,407
2023,7,Location unavailable/invalid,20
2023,8,South-Manhattan latitude proxy,554
2023,8,At/north of latitude cutoff,449
2023,8,Location unavailable/invalid,22
... (truncated)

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