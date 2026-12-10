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

QUESTION ASKED: Has alcohol-related crashing gone down in NYC?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual percentage of crash rows in which at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5, after trimming outer spaces and ignoring letter case, equals 'Alcohol Involvement'.
denominator: All police-reported NYC crash rows dated in the same complete calendar year; numerator is the subset matching the normalized alcohol label.
grouping: Calendar year of crash_date, complete calendar years 2013 through 2025 inclusive.
chart_type: Line chart of annual percentages
probability: 0.55
WRITTEN ANSWER:
The alcohol-labeled share rose from 0.78% of crashes in 2013 to 1.99% in 2025, rather than going down. This share answers whether crashes carrying a recorded alcohol factor became less common among all reported crashes; it increased from 0.78% in 2013 to 1.99% in 2025 (peaking at 2.03% in 2024). For each complete year from 2013 through 2025, the numerator is crash rows with any of the five factor fields, after trimming outer spaces and ignoring case, equal to 'Alcohol Involvement', and the denominator is all police-reported crash rows that year; this framing adjusts for annual crash volume. It cannot establish alcohol causation or capture unrecorded involvement; factor 2 had 349,166 null/empty and 1,495,174 'Unspecified' rows in the checked years, and those rows were retained in the denominator but only enter the numerator if another slot records the alcohol label. The 100,545 rows in partial 2012 and 36,424 rows in partial 2026 were excluded; the denominator fell by 98,568 rows from 2019 to 2020, so a share rise or fall across those years can result from the denominator change rather than from a change in alcohol-labeled crashes, warranting caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,total_crashes,alcohol_labeled_crashes,alcohol_share_pct
2013,203742,1593,0.7818711900344553
2014,206046,1931,0.9371693699465169
2015,217708,1928,0.8855898726734892
2016,229833,2769,1.2047878242027907
2017,231007,2675,1.1579735679005398
2018,231564,2419,1.044635608298354
2019,211486,2247,1.0624816772741459
2020,112918,1627,1.4408685949095805
2021,110558,1787,1.6163461712404348
2022,103887,1857,1.7875191313638856
2023,96607,1846,1.9108346186094176
2024,91316,1854,2.0303123220465196
2025,85546,1705,1.9930797465690973

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json, pandas as pd; from pathlib import Path; o=Path('out'); plans=[json.loads((o/f'plan_{i}.json').read_text()) for i in (1,2)]; opts=json.loads((o/'options.json').read_text()); assert len(opts['options'])==2 and abs(sum(x['probability'] for x in opts['options'])-1)<1e-9; checks=[pd.read_csv(o/f'check_{i}.csv') for i in (1,2)]; values=[pd.read_csv(o/f'values_{i}.csv') for i in (1,2)]; assert values[0].equals(values[1]); assert values[0]['year'].tolist()==list(range(2013,2026)); assert values[0]['total_crashes'].tolist()==[203742,206046,217708,229833,231007,231564,211486,112918,110558,103887,96607,91316,85546]; assert all((o/f'option_{i}.png').exists() for i in (1,2)); print('JSON valid; values, planned years, denominator counts and charts verified; probability sum:', sum(x['probability'] for x in opts['options']))"
# bash
python3 -c "import json, pandas as pd; from pathlib import Path; p=Path('out'); plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; doc=json.loads((p/'options.json').read_text()); assert len(doc['options'])==2; assert round(sum(x['probability'] for x in doc['options']),10)==1; assert all(len(x['interpretation'].split('. '))>=3 for x in doc['options']); c1=pd.read_csv(p/'check_1.csv'); c2=pd.read_csv(p/'check_2.csv'); assert c1.equals(c2); v1=pd.read_csv(p/'values_1.csv'); v2=pd.read_csv(p/'values_2.csv'); assert v1.equals(v2); assert len(v1)==13 and v1.year.iloc[0]==2013 and v1.year.iloc[-1]==2025; assert all((p/f'option_{i}.png').stat().st_size>0 for i in (1,2)); print('Final JSON and output files pass review.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Alcohol Involvement' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers drink and drive.
- tr_TR06: If alcohol-related counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR15: Claims that deaths in alcohol-cited crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (2–15 per year, 2013–2025).
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.