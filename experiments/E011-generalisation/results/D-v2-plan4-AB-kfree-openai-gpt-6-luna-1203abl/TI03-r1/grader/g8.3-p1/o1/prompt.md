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
metric: Annual percentage of all police-reported crash rows with at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5 equal to 'Pavement Slippery' after trimming whitespace and ignoring case.
denominator: All police-reported crash rows in the same calendar year, including rows with missing or 'Unspecified' contributing factors.
grouping: Calendar year of crash_date, 2013-2025 inclusive.
chart_type: Line chart
probability: 0.75
WRITTEN ANSWER:
This data cannot determine whether rain raised crash risk; among all reported crashes, the share with a 'Pavement Slippery' factor was 1.40% in 2015 and 0.79% in 2025, with a low of 0.62% in 2023. This file can answer the rain-risk question only partly: it lacks rain observations and traffic exposure, and the chart shows the annual percentage of all crashes whose five contributing-factor fields contain the case-insensitive, whitespace-trimmed label 'Pavement Slippery' (1.40% in 2015, 0.79% in 2025; minimum 0.62% in 2023). This share is a defensible proxy for reported slippery-road crashes, but the factor is not rain and the denominator is all reported crashes rather than rainy driving exposure, so rain's effect on risk remains unanswered. All 2,132,218 crash rows remain in the annual denominator, with no rows excluded; missing or 'Unspecified' factors do not qualify for the numerator, including 695,002 rows (32.6%) with all five factor fields missing/unknown, and the schema supplies no allowed-value list to audit other impossible labels. The largest adjacent-year denominator change was a decrease of 98,568 rows from 2019 to 2020; across those years, a rise or fall in the share can come from this denominator change rather than a change in the numerator, so compare with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,all_reported_crashes,crashes_with_pavement_slippery_factor,share_percent
2013,203742,1893,0.929116
2014,206046,2659,1.290489
2015,217708,3053,1.402337
2016,229833,2111,0.918493
2017,231007,2617,1.132866
2018,231564,2562,1.106390
2019,211486,1778,0.840718
2020,112918,1179,1.044121
2021,110558,900,0.814052
2022,103887,906,0.872101
2023,96607,596,0.616933
2024,91316,694,0.759998
2025,85546,673,0.786711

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
python3 out/analyze.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 -c "import json,pathlib,csv; p=pathlib.Path('out'); plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; opts=json.loads((p/'options.json').read_text()); assert len(opts['options'])==2 and abs(sum(o['probability'] for o in opts['options'])-1)<1e-9; assert all((p/f'check_{i}.csv').exists() and (p/f'values_{i}.csv').exists() and (p/f'option_{i}.png').exists() for i in (1,2)); assert all('final_plan' in x and x['data_check'] for x in plans); print('JSON valid; 2 final plans, checks, values, charts, and options present; probabilities sum to',sum(o['probability'] for o in opts['options']))"
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py && python3 -c "import json,pathlib; p=pathlib.Path('out'); plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; o=json.loads((p/'options.json').read_text()); assert len(o['options'])==2 and sum(x['probability'] for x in o['options'])==1; assert all(x['final_plan'] for x in plans); print('Final plans and options JSON validate; regenerated both charts and values.')"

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