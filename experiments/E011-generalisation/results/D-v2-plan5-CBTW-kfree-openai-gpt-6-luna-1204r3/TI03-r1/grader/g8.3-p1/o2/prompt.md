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
metric: Number of persons injured per 100 police-reported crashes
denominator: Count of crash rows with known, nonnegative number_of_persons_injured in each calendar year, multiplied by 100; numerator is the sum of number_of_persons_injured over those rows
grouping: Calendar year of crash_date, 2013–2025
chart_type: line chart
probability: 0.5
WRITTEN ANSWER:
Injuries per 100 crashes increased from 27.1 in 2013 to 58.0 in 2025, peaking at 59.2 in 2024, but this is not evidence that rain raised risk because weather and exposure are not recorded. For each calendar year 2013–2025, this metric sums persons injured and divides by the number of police-reported crash rows with a known, nonnegative injury count, then multiplies by 100; it rises from 27.1 in 2013 to 59.2 in 2024 before reaching 58.0 in 2025. This is a defensible description of injury burden per recorded crash, but it does not answer whether rain raises crash or injury risk per trip because the file has no weather or exposure data. The check found 18 missing or impossible injury counts among 2,132,218 rows (0.000844%): 1 in 2016, 11 in 2017, 5 in 2018, and 1 in 2021; these were excluded from both numerator and denominator, and each year spans January 1 through December 31. The largest neighboring-year denominator change was 98,568 fewer rows from 2019 (211,486) to 2020 (112,918); across those years a rise or fall in the per-100 measure can partly come from this change in denominator and not a change in the outcome, so compare with caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,crashes_with_known_injury_count,persons_injured,injuries_per_100_crashes
2013,203742,55128.0,27.057749506729103
2014,206046,51230.0,24.863380021936848
2015,217708,51369.0,23.595366270417255
2016,229832,60317.0,26.243952104145635
2017,230996,60656.0,26.258463350014722
2018,231559,61940.0,26.7491222539396
2019,211486,61391.0,29.028399042962654
2020,112918,44615.0,39.510972564161605
2021,110557,51785.0,46.84009153649249
2022,103887,51933.0,49.98989286436224
2023,96607,54252.0,56.15742130487439
2024,91316,54030.0,59.16816330106444
2025,85546,49634.0,58.020246417132306

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json,csv,pathlib; p=pathlib.Path('out'); o=json.loads((p/'options.json').read_text()); assert len(o['options'])==2 and abs(sum(x['probability'] for x in o['options'])-1)<1e-9; [json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; [(list(csv.DictReader((p/f'values_{i}.csv').open()))) for i in (1,2)]; print('JSON valid; both plans and values files readable; probabilities sum to',sum(x['probability'] for x in o['options']))"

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