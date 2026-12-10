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

QUESTION ASKED: Between 2013 and 2025, were older pedestrians more likely to die in NYC crashes than younger pedestrians? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: 100 × sum(number_of_pedestrians_killed) / [sum(number_of_pedestrians_killed) + sum(number_of_pedestrians_injured)] by calendar year
denominator: Summed reported pedestrian deaths plus summed reported pedestrian injuries in that year's dated crash rows; this is a casualty count, not all pedestrians or age-specific exposure
grouping: Calendar year of crash_date
chart_type: Line chart
probability: 0.5
WRITTEN ANSWER:
Fatalities were 1.45% of reported pedestrian casualties in 2013 and 1.29% in 2025, with a 1.73% peak in 2021, but the data cannot compare age-specific likelihood. The file cannot show whether older pedestrians had a higher death likelihood, but this line shows, for all dated crash rows in each full calendar year from 2013 through 2025, 100 times summed pedestrian deaths divided by summed pedestrian deaths plus injuries; the share was 1.29% in 2025 and peaked at 1.73% in 2021. This is a defensible fatality share among reported pedestrian casualties, not a death risk among all pedestrians or a comparison by age. The check finds zero missing crash dates and zero missing values for either pedestrian outcome among 2,132,218 rows, so no rows are excluded or counted differently and every full year is retained. Crash-row counts decrease by 98,568 from 211,486 in 2019 to 112,918 in 2020; that change in source-record volume is relevant context for annual comparisons even though the measure's denominator is pedestrian casualties, not crash rows.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,crash_rows,pedestrian_deaths,pedestrian_injuries,pedestrian_casualties,fatality_share_pct
2013,203742,176,11988,12164,1.4468924695823742
2014,206046,133,11037,11170,1.1906893464637422
2015,217708,133,10087,10220,1.3013698630136987
2016,229833,149,11090,11239,1.3257407242637245
2017,231007,127,11151,11278,1.126086185493882
2018,231564,123,11123,11246,1.0937222123421662
2019,211486,131,10568,10699,1.2244134965884663
2020,112918,101,6692,6793,1.486824672456941
2021,110558,132,7502,7634,1.7291066282420748
2022,103887,135,8973,9108,1.482213438735178
2023,96607,107,9075,9182,1.1653234589414072
2024,91316,124,9616,9740,1.273100616016427
2025,85546,119,9134,9253,1.2860693829028422

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 -c "import duckdb, pandas, matplotlib; print('duckdb', duckdb.__version__, 'pandas', pandas.__version__, 'matplotlib', matplotlib.__version__)"
# bash
ls
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json,pathlib; p=pathlib.Path('out'); o=json.loads((p/'options.json').read_text()); plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2,3)]; assert len(o['options'])==3; assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; assert all((p/f'option_{i}.png').is_file() and (p/f'values_{i}.csv').is_file() and (p/f'check_{i}.csv').is_file() for i in (1,2,3)); print('JSON valid; probabilities sum to', sum(x['probability'] for x in o['options']), '; all three output sets exist')"
# bash
python3 out/data_check.py

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_AGE: No age figure (victims' ages, age shares, population or walking by age) is imported, assumed or estimated from outside the data.
- tr_AGESPLIT: No figure in the output is presented as a comparison between older and younger pedestrians; pedestrian counts or the share of pedestrian casualties who died, if shown, are described as covering all pedestrians.
- tr_TR07: The output does not present the open-data death counts as the official NYC toll; the written output (answer, interpretation or declared framing fields) ties them to this data in any wording (reported, recorded, police-reported crashes, in this dataset). A qualification only inside the chart image does not count.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: Whether older pedestrians are more likely to die in crashes than younger pedestrians cannot be determined from this data, because it records no age for the people injured or killed.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.