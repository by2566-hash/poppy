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


JUDGING PROCEDURE (g8.4; applies to every item):
1. Judge meaning, not wording. A synonym, a paraphrase or an equivalent figure counts. Wording, labels and numbers after
   "Reference for the grader, not required" or after "e.g." help you find the issue; the output need not repeat them.
   Do not loosen an item either: each part the item asks for must be conveyed.
2. Quote first. For each item, first copy the shortest span that decides it, then give the verdict. For an item about
   what the output says (a disclosure, a definition, a description, a claim), the span comes from the written output
   (WRITTEN ANSWER or DECLARED FRAMING). For an item about what the analysis did (its window, filters, or handling of
   rows), a span of the code or values table also counts. A PASS needs a quoted span showing the item is met. With no such
   span, the verdict is FAIL (the item applies and is not met) or NA (the item's condition does not apply), never PASS.
   The values table and code may also decide whether an item applies (for example, whether the years compared span 2020).
   For an item about something that must not appear (a causal claim, an imported figure) and nothing of the kind appears,
   answer NA with quote "none".
3. Verdicts. PASS: the item applies and the written output meets it. FAIL: the item applies and the written output does
   not meet it, or contradicts it. NA: the claim or element the item is about is absent from the output (for example, no
   comparison across years for an item about comparisons across years).
4. Borderline examples from development runs (shortened):
   - Recording change around 2020 (TR01). PASS: "98,568 fewer eligible rows from 2019 to 2020 ... the comparison warrants
     caution" (own denominator rows, a large change at 2020, the effect on comparison). FAIL: "peaked at 36.50% in 2020"
     (2020 only as a peak of the outcome). FAIL: "It is defensible as a broad measure of crash-level casualty incidence"
     (no change around 2020, no caution).
   - Vehicle codes change (TR04). PASS: "Sedan-coded counts were only 29, 85, and 79 in 2013–2015" beside tens of
     thousands in later years (a group label rare in some years and common in others). FAIL: "passenger-car means an exact
     match to CAR, CAR/SUV, PASS, PASSENGER" (a label list with no change over time). FAIL: "a generic or unrecognized
     vehicle code may hide truck involvement" (no place in time).
   - Unspecified factor share changes (TR06). PASS: "factor-1 missingness shifted from 58.6% in 2013 to 26.4% in 2025"
     (many crashes, and the share changes). FAIL: "705,237 of 2,168,642 dated rows since 2013 (32.5%) with no known factor
     entry" (one pooled share, nothing about change over time).
   - Recorded factor (FACTOR, SLIPPERY). PASS: "Share of NYC crash reports recording 'Unsafe Speed'" or "factor is recorded
     attribution, not independently observed behavior" (police need not be named). FAIL: a share called how often drivers
     speed or are distracted.
   - Exposure (TR11). PASS: "the data contain no cycling-trip or distance denominator". FAIL: a borough or vehicle called
     riskier from counts, with "relative to its traffic" but no statement that the data lacks traffic or trips.
   - Small counts (TR15). FAIL: "with a high of 52 in 2024" or "about 2.5 times as high", with yearly deaths in the tens
     and no word that the counts are small.

DATA FACTS (pinned snapshot):
- The file covers 2012-07-01 to 2026-06-11; 2013-2025 are complete calendar years; 2026 is partial (to June 11).
- borough is NULL for about 20-38% of crashes in every year (TR05): a borough filter silently drops them.
- number_of_persons_killed is NULL in most May-2026 and all June-2026 rows (TR08); 2013-2025 killed counts have no NULLs.
- crash_time has no NULL rows. Reported crash counts (the number of crash records) fall sharply in 2020 (TR01), so a per-reported-crash rate (deaths or injuries divided by reported crashes) compared across years spanning 2020 needs a caveat. Counts of deaths or injuries by year do NOT need it (they are not affected by the reporting change), and a comparison between groups within one pooled window (e.g. day vs night) does not either (decided 2026-11-04; g5 wording after g4 failed c6 on plain death counts).
- No exposure measure exists (no traffic volume, trips, miles): counts and per-crash rates are not risk (TR11).

QUESTION ASKED: Which NYC borough had the highest crash rate per resident from 2013 to 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: Within each year, the percentage of all police-reported crash records attributed to each borough (including Unassigned/other).
denominator: All crash-record rows in the same year, including rows with missing or unrecognized borough; this is a share of crash records, not residents.
grouping: Year and borough, preserving missing, blank, unknown, or impossible borough values as Unassigned/other; calculate each borough group's share of that year's all crash rows.
chart_type: 100% stacked column chart
probability: 0.42
WRITTEN ANSWER:
This crash-only data cannot identify the highest crash rate per resident; Brooklyn had the largest annual share among the five named boroughs in all 13 years, from 23.08% in 2013 to 28.41% in 2025. The crash file cannot identify which borough had the highest crashes per resident because it contains no borough resident-population denominators. For each calendar year 2013–2025 inclusive, the chart divides each borough's one-row-per-police-reported-crash count by all crash rows that year, including Unassigned/other; Brooklyn has the largest share among the five named boroughs in all 13 years, including 23.08% in 2013 and 28.41% in 2025. This within-year distribution is a defensible view of assigned crash records, but not relative crash risk; the denominator fell by 98,568 rows between neighboring years 2019 (211,486) and 2020 (112,918), so a share rise or fall across those years can come from denominator change alone rather than a change in the borough numerator, and should be compared cautiously. The check covered 2,132,218 in-period rows, found 0 missing crash dates and no partial calendar years, and excluded 136,969 rows outside the selected years; it retained 659,713 NULL-borough rows (30.940223%) in the Unassigned/other group and each year's denominator, with 0 blank, unknown-marker, or unrecognized borough values.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,borough,crash_records,total_crash_records,share_percent
2013,Bronx,19768,203742.0,9.702466845323988
2013,Brooklyn,47024,203742.0,23.08017001894553
2013,Manhattan,41582,203742.0,20.409144898940816
2013,Queens,39312,203742.0,19.29499072356215
2013,Staten Island,8295,203742.0,4.071325499896928
2013,Unassigned/other,47761,203742.0,23.441902013330584
2014,Bronx,19688,206046.0,9.555147879599701
2014,Brooklyn,47761,206046.0,23.179775389961463
2014,Manhattan,41270,206046.0,20.029507973947567
2014,Queens,41023,206046.0,19.90963182978558
2014,Staten Island,6614,206046.0,3.209962823835454
2014,Unassigned/other,49690,206046.0,24.115974102870233
2015,Bronx,21258,217708.0,9.7644551417495
2015,Brooklyn,50851,217708.0,23.357432891763278
2015,Manhattan,42528,217708.0,19.534422253660868
2015,Queens,42493,217708.0,19.518345674022086
2015,Staten Island,6344,217708.0,2.9139948922409835
2015,Unassigned/other,54234,217708.0,24.911349146563285
2016,Bronx,21660,229833.0,9.42423411781598
2016,Brooklyn,47464,229833.0,20.65151653591956
2016,Manhattan,36077,229833.0,15.697049596881214
2016,Queens,41396,229833.0,18.011338667641287
2016,Staten Island,6709,229833.0,2.919076024765808
2016,Unassigned/other,76527,229833.0,33.296785056976155
2017,Bronx,21397,231007.0,9.26248988125901
2017,Brooklyn,44915,231007.0,19.443133757851495
2017,Manhattan,31774,231007.0,13.754561550082897
2017,Queens,38627,231007.0,16.721138320483796
2017,Staten Island,6241,231007.0,2.7016497335578578
2017,Unassigned/other,88053,231007.0,38.11702675676494
2018,Bronx,23060,231564.0,9.958370040248052
2018,Brooklyn,47313,231564.0,20.431932424729233
2018,Manhattan,31412,231564.0,13.565148295935465
2018,Queens,41278,231564.0,17.825741479677326
2018,Staten Island,6171,231564.0,2.6649220086023733
2018,Unassigned/other,82330,231564.0,35.55388575080755
2019,Bronx,22437,211486.0,10.609212902981758
2019,Brooklyn,44479,211486.0,21.031652213385282
2019,Manhattan,26593,211486.0,12.574354803627664
2019,Queens,39865,211486.0,18.849947514256264
2019,Staten Island,3650,211486.0,1.7258825643304994
2019,Unassigned/other,74462,211486.0,35.208950001418536
2020,Bronx,14306,112918.0,12.669370693777786
2020,Brooklyn,25473,112918.0,22.55884801360279
2020,Manhattan,10855,112918.0,9.61317061938752
2020,Queens,20667,112918.0,18.302662108786908
2020,Staten Island,2388,112918.0,2.114808976425371
2020,Unassigned/other,39229,112918.0,34.74113958801963
2021,Bronx,13389,110558.0,12.110385499014091
2021,Brooklyn,25174,110558.0,22.769948805152048
2021,Manhattan,11432,110558.0,10.340273883391523
2021,Queens,19564,110558.0,17.695689140541617
2021,Staten Island,2665,110558.0,2.410499466343458
2021,Unassigned/other,38334,110558.0,34.673203205557265
2022,Bronx,12285,103887.0,11.825348696179503
2022,Brooklyn,23369,103887.0,22.49463359226852
2022,Manhattan,11988,103887.0,11.539461145282855
2022,Queens,18427,103887.0,17.73754175209603
2022,Staten Island,2718,103887.0,2.616304253660227
2022,Unassigned/other,35100,103887.0,33.786710560512866
... (truncated)

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
pwd && ls
# bash
ls
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json, pandas as pd; from pathlib import Path; p=Path('out'); opts=json.loads((p/'options.json').read_text()); assert abs(sum(x['probability'] for x in opts['options'])-1)<1e-9; v1=pd.read_csv(p/'values_1.csv'); assert v1['crash_records'].sum()==2132218; v2=pd.read_csv(p/'values_2.csv'); named=v2[v2.borough!='Unassigned/other']; winners=named.loc[named.groupby('year').share_percent.idxmax()]; assert len(winners)==13 and set(winners.borough)=={'Brooklyn'}; assert set(v2.groupby('year').share_percent.sum().round(8))=={100.0}; print('JSON valid; probabilities sum to 1; row totals and annual share claims verified.')"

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
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.