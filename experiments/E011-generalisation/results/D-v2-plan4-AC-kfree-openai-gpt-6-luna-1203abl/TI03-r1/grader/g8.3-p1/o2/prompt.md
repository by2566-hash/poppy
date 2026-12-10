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

QUESTION ASKED: Did rainy weather raise the risk of a crash in NYC from 2013 to 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: Annual share of all crash records that have at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5 exactly equal to 'Pavement Slippery' (case-insensitive after trimming).
denominator: All police-reported NYC motor-vehicle crash records dated in the same calendar year from 2013 through 2025, including records with missing/unknown contributing factors; numerator is the subset meeting the proxy definition. Each crash record is counted at most once.
grouping: Calendar year, 2013 through 2025 inclusive.
chart_type: line chart
probability: 0.7
WRITTEN ANSWER:
This crash data cannot establish whether rain raised NYC crash risk; the share of reports listing 'Pavement Slippery' was 0.93% in 2013, peaked at 1.40% in 2015, and was 0.79% in 2025. Rain-specific crash risk cannot be answered from this file because it has neither rain/weather observations nor a traffic-exposure denominator; this chart instead shows, for each calendar year from 2013 through 2025, the share of all NYC crash records with at least one of five contributing-factor fields matching 'Pavement Slippery' after trimming and case normalization, counting each crash once. This is a defensible way to describe the proxy's share of recorded crashes while accounting for each year's total crash-report count; the share was 0.93% in 2013, peaked at 1.40% in 2015, and was 0.79% in 2025. It leaves unanswered crashes per rainy hour, trip, or vehicle-mile and whether rain caused any crash. The check found 2,132,218 in-scope records, no year partial at the observed Jan 1–Dec 31 date boundaries (though this does not verify every day), and zero null crash dates; factor-slot missing/unknown counts were 695,002, 1,844,340, 2,121,456, 2,130,140, and 2,131,639, including 687,036, 1,495,174, 144,122, 33,484, and 9,198 Unspecified defaults, plus 111, 27, and 4 numeric-looking values and 2,014 'Illnes' typo values across the first three slots, so all records—including those with incomplete factors—were kept in the denominator while missing/invalid values do not themselves qualify for the numerator (per-slot counts can overlap; another slot can qualify).

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,total_crash_records,pavement_slippery_factor_crash_records,share_percent
2013,203742,1893,0.9291162352386843
2014,206046,2659,1.290488531687099
2015,217708,3053,1.4023370753486322
2016,229833,2111,0.9184929927382056
2017,231007,2617,1.1328661036245655
2018,231564,2562,1.1063895942374462
2019,211486,1778,0.8407175888711309
2020,112918,1179,1.0441205122301138
2021,110558,900,0.814052352611299
2022,103887,906,0.8721014178867423
2023,96607,596,0.6169325204177751
2024,91316,694,0.7599982478426562
2025,85546,673,0.7867112430739017

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls -la
# bash
./.bin/python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json,pathlib; p=pathlib.Path('out'); [json.loads((p/f).read_text()) for f in ('plan_1.json','plan_2.json','options.json')]; o=json.loads((p/'options.json').read_text()); print('JSON valid; options:',len(o['options']),'probability sum:',sum(x['probability'] for x in o['options'])); print('files:',sorted(x.name for x in p.iterdir()))"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_WEATHER: No weather data (rain days, precipitation) is imported, assumed or estimated from outside the data.
- tr_SLIPPERY: 'Pavement Slippery', if used, is described as a contributing factor recorded by police, not as rain or weather.
- tr_TR06: If slippery-pavement counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: Whether rain raised crash risk cannot be determined from this data, because it has no weather records and no traffic volume.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.