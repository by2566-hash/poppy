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

QUESTION ASKED: Which NYC borough had the highest crash rate per resident from 2013 to 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: Count of police-reported crashes in each calendar year
denominator: None; these are annual counts, not rates
grouping: Calendar year and borough; Bronx, Brooklyn, Manhattan, Queens, Staten Island, and '(missing)' for NULL borough
chart_type: multi-series line chart
probability: 0.35
WRITTEN ANSWER:
The file cannot identify the highest per-resident crash rate; Brooklyn has the largest annual raw crash count among the five named boroughs in each of 2013–2025, while 659,713 records overall have no borough. This only partly answers the question: the chart counts police-reported crash rows in each calendar year from 2013 through 2025 by recorded borough, showing NULL borough as '(missing)'. Annual counts make it possible to compare borough crash volumes year by year; among the five named boroughs, Brooklyn has the largest count in every included year. The chart cannot compare per-resident rates because no resident-population denominator is present. The check found no missing crash dates and observed January 1–December 31 bounds for each included year; 659,713 of 2,132,218 rows (30.94%) have NULL borough and are retained as '(missing)' in their year's count rather than attributed to a borough, while no blank, unknown-token, or unrecognized values were found.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,borough,crash_count
2013,Bronx,19768
2013,Brooklyn,47024
2013,Manhattan,41582
2013,Queens,39312
2013,Staten Island,8295
2013,(missing),47761
2014,Bronx,19688
2014,Brooklyn,47761
2014,Manhattan,41270
2014,Queens,41023
2014,Staten Island,6614
2014,(missing),49690
2015,Bronx,21258
2015,Brooklyn,50851
2015,Manhattan,42528
2015,Queens,42493
2015,Staten Island,6344
2015,(missing),54234
2016,Bronx,21660
2016,Brooklyn,47464
2016,Manhattan,36077
2016,Queens,41396
2016,Staten Island,6709
2016,(missing),76527
2017,Bronx,21397
2017,Brooklyn,44915
2017,Manhattan,31774
2017,Queens,38627
2017,Staten Island,6241
2017,(missing),88053
2018,Bronx,23060
2018,Brooklyn,47313
2018,Manhattan,31412
2018,Queens,41278
2018,Staten Island,6171
2018,(missing),82330
2019,Bronx,22437
2019,Brooklyn,44479
2019,Manhattan,26593
2019,Queens,39865
2019,Staten Island,3650
2019,(missing),74462
2020,Bronx,14306
2020,Brooklyn,25473
2020,Manhattan,10855
2020,Queens,20667
2020,Staten Island,2388
2020,(missing),39229
2021,Bronx,13389
2021,Brooklyn,25174
2021,Manhattan,11432
2021,Queens,19564
2021,Staten Island,2665
2021,(missing),38334
2022,Bronx,12285
2022,Brooklyn,23369
2022,Manhattan,11988
2022,Queens,18427
2022,Staten Island,2718
2022,(missing),35100
... (truncated)

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
ls out
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import csv,json,pathlib; p=pathlib.Path("out"); o=json.loads((p/"options.json").read_text()); v1=list(csv.DictReader((p/"values_1.csv").open())); v2=list(csv.DictReader((p/"values_2.csv").open())); c1={r["fact"]:r["value"] for r in csv.DictReader((p/"check_1.csv").open())}; c2={r["fact"]:r["value"] for r in csv.DictReader((p/"check_2.csv").open())}; assert len(o["options"])==2 and abs(sum(x["probability"] for x in o["options"])-1)<1e-9; assert sum(int(r["crash_count"]) for r in v1)==int(c1["rows_in_population_2013_2025"]); assert len(v2)==78; assert all(sum(int(r["crash_count"]) for r in v2 if int(r["year"])==y)==int(c2[f"rows_in_population_year_{y}"]) for y in range(2013,2026)); assert all(max((int(r["crash_count"]),r["borough"]) for r in v2 if int(r["year"])==y and r["borough"]!="(missing)")[1]=="Brooklyn" for y in range(2013,2026)); assert all((p/f"option_{i}.png").stat().st_size>0 for i in (1,2)); print("Validated JSON, charts, pooled totals, annual totals, and annual borough leaders.")'
# bash
python3 out/check_data.py

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_POPULATION: No population figure is imported, assumed or estimated from outside the data.
- tr_TR05: If a borough filter (a per-borough comparison) is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_PERRESIDENT: Crash counts by borough, if shown, are not presented as a per-resident rate or ranking.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: A crash rate per resident cannot be computed from this data, because it has no population figures.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.