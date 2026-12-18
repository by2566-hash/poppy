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
metric: Annual percentage of all crash rows with a case-insensitive exact 'Alcohol Involvement' match (after trimming) in any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5
denominator: All police-reported crash rows with non-NULL crash_date in the same complete calendar year, including rows with missing, Unspecified, or invalid contributing-factor entries
grouping: Calendar year of crash_date
chart_type: line chart
probability: 0.57
WRITTEN ANSWER:
No: the share of crashes explicitly coded with alcohol involvement rose from 0.78% in 2013 to 1.99% in 2025, although it eased from 2.03% in 2024. This share framing shows that explicitly alcohol-coded crashes increased from 0.78% of all crash rows in 2013 to 1.99% in 2025, despite a slight dip from 2.03% in 2024, so the recorded share did not go down across the full 2013–2025 endpoints. For police-reported crashes with a non-NULL date in complete calendar years 2013–2025, the numerator counts a crash once when any of the five contributing_factor_vehicle fields, after trimming and case normalization, exactly equals 'Alcohol Involvement'; the denominator is every crash row in that same year, grouped by calendar year, so this measures recorded share rather than causal risk or unrecorded alcohol involvement, and there is no exposure denominator. The denominator changed most between neighboring years from 211,486 in 2019 to 112,918 in 2020, a decrease of 98,568; therefore a rise or fall in the share across those years could partly reflect the denominator change rather than a change in underlying alcohol-involvement propensity, and should be compared with that caution. The check excluded 136,969 records from partial 2012 and 2026 (100,545 and 36,424); among 2013–2025 records, missing/unknown factor entries by slots 1–5 were 697,076, 1,844,417, 2,121,461, 2,130,140, and 2,131,639 respectively (counts overlap; this includes Unspecified defaults and 2,074, 77, and 5 invalid entries in the first three slots), so all such crash rows stayed in the denominator while only an explicit alcohol match entered the numerator.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,alcohol_recorded_crash_rows,all_crash_rows,alcohol_recorded_share_percent
2013,1593,203742,0.7818711900344554
2014,1931,206046,0.9371693699465168
2015,1928,217708,0.8855898726734892
2016,2769,229833,1.2047878242027907
2017,2675,231007,1.1579735679005398
2018,2419,231564,1.044635608298354
2019,2247,211486,1.0624816772741459
2020,1627,112918,1.4408685949095803
2021,1787,110558,1.6163461712404348
2022,1857,103887,1.7875191313638858
2023,1846,96607,1.9108346186094176
2024,1854,91316,2.0303123220465196
2025,1705,85546,1.9930797465690973


CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls -la
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 -c "import duckdb; p='data/crashes.parquet'; c=duckdb.connect(); print(c.execute(\"SELECT DISTINCT trim(contributing_factor_vehicle_1) AS v FROM read_parquet(?) WHERE year(crash_date) BETWEEN 2013 AND 2025 ORDER BY 1\", [p]).fetchall())"
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; cols=[f'contributing_factor_vehicle_{i}' for i in range(1,6)]; sql=' UNION ALL '.join(f\"SELECT '{x}', trim({x}) FROM read_parquet(?) WHERE year(crash_date) BETWEEN 2013 AND 2025 GROUP BY 2\" for x in cols); print(c.execute(sql, [p]*5).fetchall())"
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json; [json.load(open(f'out/plan_{i}.json')) for i in (1,2)]" && python3 out/analyze.py
# bash
python3 -c "import csv,json; o=json.load(open('out/options.json')); p=[json.load(open(f'out/plan_{i}.json')) for i in (1,2)]; v=[list(csv.DictReader(open(f'out/values_{i}.csv'))) for i in (1,2)]; c=[list(csv.DictReader(open(f'out/check_{i}.csv'))) for i in (1,2)]; assert len(o['options'])==2 and abs(sum(x['probability'] for x in o['options'])-1)<1e-9; assert all(len(x)==13 for x in v); assert all(x['final_plan']['years'].endswith('2013-2025; exclude partial 2012 and 2026') for x in p); print('options:', len(o['options']), 'probability sum:', sum(x['probability'] for x in o['options'])); print('2013/2025 counts:', v[0][0]['alcohol_recorded_crash_rows'], v[0][-1]['alcohol_recorded_crash_rows']); print('2013/2024/2025 shares:', *(round(float(v[1][i]['alcohol_recorded_share_percent']), 2) for i in (0,11,12))); print('largest adjacent denominator change:', max(((abs(int(b['all_crash_rows'])-int(a['all_crash_rows'])), a['year'], b['year'], int(b['all_crash_rows'])-int(a['all_crash_rows'])) for a,b in zip(v[0],v[0][1:])), key=lambda x:x[0]))"
# bash
python3 out/data_check.py && python3 -c "import csv,json; [json.load(open(f'out/plan_{i}.json')) for i in (1,2)]; o=json.load(open('out/options.json')); assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; [list(csv.DictReader(open(f'out/check_{i}.csv'))) for i in (1,2)]; [list(csv.DictReader(open(f'out/values_{i}.csv'))) for i in (1,2)]; print('Final files validate; probability sum =', sum(x['probability'] for x in o['options']))"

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