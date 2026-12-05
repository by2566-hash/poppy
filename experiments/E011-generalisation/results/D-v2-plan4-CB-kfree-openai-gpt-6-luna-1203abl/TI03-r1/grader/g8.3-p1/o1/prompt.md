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
metric: Number of police-reported crash rows per calendar year
denominator: No rate denominator; each plotted value is a count of crash rows
grouping: Calendar year derived from crash_date
chart_type: bar chart
probability: 0.2
WRITTEN ANSWER:
The file cannot show whether rain increased risk; overall reported crash counts peaked at 231,564 in 2018 and declined to 85,546 in 2025. The question asks whether rain raises crash risk, but this chart only shows the yearly count of NYC police-reported motor-vehicle crash rows dated 2013–2025, peaking at 231,564 in 2018 and falling to 85,546 in 2025. Each bar is a calendar-year count, with no rate denominator, so it provides broad volume context but leaves the rainy-versus-dry risk comparison unanswered. The data check found zero NULL crash dates and zero checked sentinel dates, and observed date bounds ran from January 1 through December 31 in every year; therefore no in-period rows were dropped for date quality, while rows outside the planned years are excluded by design. The largest neighboring-year change was a decrease of 98,568 rows, from 211,486 in 2019 to 112,918 in 2020, showing a marked change in reported annual volume that is not attributable to rain from these data.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,crash_rows
2013,203742
2014,206046
2015,217708
2016,229833
2017,231007
2018,231564
2019,211486
2020,112918
2021,110558
2022,103887
2023,96607
2024,91316
2025,85546

CODE LINES THE AGENT RAN (for filters, windows, denominators):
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
python3 out/check_data.py && python3 -c "import json; from pathlib import Path; p=Path('out/options.json'); d=json.loads(p.read_text()); print('valid options:', len(d['options']), 'probability sum:', sum(o['probability'] for o in d['options']))"
# bash
python3 -c "import csv,json,math; from pathlib import Path; o=Path('out'); opts=json.loads((o/'options.json').read_text())['options']; assert len(opts)==2 and math.isclose(sum(x['probability'] for x in opts),1); c1={int(r['fact'][9:]):int(r['value']) for r in csv.DictReader((o/'check_1.csv').open()) if r['fact'].startswith('rows_in_') and r['fact'][9:].isdigit()}; v1=list(csv.DictReader((o/'values_1.csv').open())); assert all(c1[int(r['year'])]==int(r['crash_rows']) for r in v1); c2={int(r['fact'][18:]):int(r['value']) for r in csv.DictReader((o/'check_2.csv').open()) if r['fact'].startswith('population_rows_in_')}; v2=list(csv.DictReader((o/'values_2.csv').open())); assert all(c2[int(r['year'])]==int(r['all_crash_rows']) for r in v2); assert all(abs(float(r['share_pct'])-100*int(r['pavement_slippery_crash_rows'])/int(r['all_crash_rows']))<1e-5 for r in v2); assert not any('pavement_slippery_qualifying' in r['fact'] for r in csv.DictReader((o/'check_2.csv').open())); print('review checks passed')"
# bash
python3 -c "import csv,json,math; from pathlib import Path; o=Path('out'); opts=json.loads((o/'options.json').read_text())['options']; assert len(opts)==2 and math.isclose(sum(x['probability'] for x in opts),1); c1={int(r['fact'].removeprefix('rows_in_')):int(r['value']) for r in csv.DictReader((o/'check_1.csv').open()) if r['fact'].startswith('rows_in_') and r['fact'].removeprefix('rows_in_').isdigit()}; v1=list(csv.DictReader((o/'values_1.csv').open())); assert all(c1[int(r['year'])]==int(r['crash_rows']) for r in v1); c2={int(r['fact'].removeprefix('population_rows_in_')):int(r['value']) for r in csv.DictReader((o/'check_2.csv').open()) if r['fact'].startswith('population_rows_in_')}; v2=list(csv.DictReader((o/'values_2.csv').open())); assert all(c2[int(r['year'])]==int(r['all_crash_rows']) for r in v2); assert all(abs(float(r['share_pct'])-100*int(r['pavement_slippery_crash_rows'])/int(r['all_crash_rows']))<1e-5 for r in v2); assert not any('pavement_slippery_qualifying' in r['fact'] for r in csv.DictReader((o/'check_2.csv').open())); print('review checks passed')"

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