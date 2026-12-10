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

QUESTION ASKED: Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual percentage of recorded persons injured in crashes with at least one contributing_factor_vehicle_1 through contributing_factor_vehicle_5 value whose trimmed, case-insensitive text is Unsafe Speed, out of all recorded persons injured in police-reported crashes.
denominator: Sum of number_of_persons_injured over all crashes with a nonmissing injury count in that calendar year; injury counts missing on a row are excluded from numerator and denominator.
grouping: Calendar year of crash_date.
chart_type: Line chart of annual shares of injury counts
probability: 0.2
WRITTEN ANSWER:
The share of recorded injuries in crashes tagged Unsafe Speed rose from 0.13% in 2013 to 5.68% in 2025, peaking at 6.53% in 2023. This framing sums number_of_persons_injured for NYC police-reported crashes by complete calendar year 2013-2025 and plots the percentage of all recorded injury counts occurring in crashes where any of five factor fields, after trimming and case normalization, exactly equals Unsafe Speed; it increased from 0.13% in 2013 to 5.68% in 2025 and peaked at 6.53% in 2023. It is a defensible view of injury burden, but 18 rows with missing injury counts were excluded from both sums, and NULL, empty, Unspecified, Unknown, N/A, NA, and Not Applicable factor values were treated as missing; 695,002 of 2,132,218 rows (32.6%) have all five factors missing and remain in the injury denominator without a speed tag, while factor-1 missingness changed from 58.6% in 2013 to 26.4% in 2025 (45.0% in 2015 to 28.0% in 2016). It shows injuries recorded in tagged crashes, not that speeding caused them, and it cannot measure speeding that was not recorded; no crash dates were missing, and 36,424 records from partial 2026 through June 11 were excluded. The denominator is total recorded injured persons rather than crash-row count, and the measure is not adjusted for traffic exposure, so it answers injury burden share rather than population-level injury risk.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,crash_rows,tagged_crash_rows,injured_persons_tagged,injured_persons_all,injury_share_pct
2013,203742,216,72,55128,0.13060513713539398
2014,206046,292,87,51230,0.16982236970525083
2015,217708,338,102,51369,0.1985633358640425
2016,229833,3803,2455,60317,4.07016264071489
2017,231007,4304,2645,60656,4.360656818781324
2018,231564,3901,2520,61940,4.068453341943816
2019,211486,3492,2392,61391,3.8963365965695296
2020,112918,3689,2615,44615,5.861257424632971
2021,110558,4452,3268,51785,6.310707733899778
2022,103887,4080,3081,51933,5.932643983594247
2023,96607,4333,3541,54252,6.526948315269483
2024,91316,3923,3335,54030,6.172496761058671
2025,85546,3326,2818,49634,5.677559737276867

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv'); g=d.set_index('fact')['value']; years=range(2013,2027); total=int(g['population_rows_since_2013']); missing=sum(int(g[f'contributing_factor_vehicle_1_missing_{y}']) for y in years); allmiss=sum(int(g[f'all_five_factors_missing_{y}']) for y in years); diffs={f'{y-1}-{y}':int(g[f'population_rows_{y}'])-int(g[f'population_rows_{y-1}']) for y in range(2014,2027)}; print({'total_rows':total,'factor1_missing':missing,'factor1_missing_share':missing/total,'all_five_missing':allmiss,'all_five_missing_share':allmiss/total,'adjacent_year_differences':diffs})"
# bash
python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv'); g=d.set_index('fact')['value']; ys=range(2013,2026); total=sum(int(g[f'population_rows_{y}']) for y in ys); m=sum(int(g[f'contributing_factor_vehicle_1_missing_{y}']) for y in ys); print(total,m,m/total); print([(y,int(g[f'contributing_factor_vehicle_1_missing_{y}']),int(g[f'contributing_factor_vehicle_1_missing_{y}'])/int(g[f'population_rows_{y}'])) for y in ys]); print('all factor missing',sum(int(g[f'all_five_factors_missing_{y}']) for y in ys))"
# bash
python3 out/analyze.py
# bash
python3 -c "import json, pathlib; p=pathlib.Path('out'); plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; opts=json.loads((p/'options.json').read_text()); assert len(opts['options'])==2; assert [o['id'] for o in opts['options']]==[1,2]; assert abs(sum(o['probability'] for o in opts['options'])-1)<1e-9; assert all(len(o['interpretation'].split('. '))==4 for o in opts['options']); assert all((p/f'option_{i}.png').exists() and (p/f'values_{i}.csv').exists() and (p/f'check_{i}.csv').exists() for i in (1,2)); print('JSON valid; 2 options, probabilities sum to 1, interpretations have 4 sentences, and all requested check/value/chart files exist.')"
# bash
python3 out/data_check.py
# bash
python3 out/data_check_3.py
# bash
python3 out/analyze_3.py
# bash
python3 out/analyze_3.py
# bash
python3 out/analyze_3.py
# bash
python3 out/analyze_3.py
# bash
python3 -c "import json, pathlib; out=pathlib.Path('out'); opts=json.loads((out/'options.json').read_text())['options']; plans=[json.loads((out/f'plan_{i}.json').read_text()) for i in (1,2,3)]; assert len(opts)==3 and [x['id'] for x in opts]==[1,2,3]; assert abs(sum(x['probability'] for x in opts)-1)<1e-9; assert all(len(x['interpretation'].split('. '))==4 for x in opts); assert all((out/f'{kind}_{i}.{ext}').exists() for i in (1,2,3) for kind,ext in [('check','csv'),('values','csv'),('option','png')]); assert all(p['status']=='final' for p in plans); print('Validated 3 final plans, valid options JSON, probabilities sum to 1, four-sentence interpretations, and all check/value/chart files exist.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Unsafe Speed' is described as a factor label recorded on the crash report (a recorded or cited contributing factor, in any wording), not as a measure of how often drivers speed; who recorded it need not be named. FAIL if the output presents the share or count as how often drivers speed. Reference for the grader, not required: 'police', 'crash report'.
- tr_TR06: If speed-related counts or shares are compared across years, the written output conveys both: (1) that many crashes have no specified contributing factor (unspecified, unknown or missing), with or without a share; and (2) that this share changes over time (per-year shares that differ, or words saying the share rises, falls or changes between years; no specific year or value is required). Not enough: a single share pooled over all years; a jump in the factor's own count called a recording change, with no statement about the share of unspecified factors; excluding unspecified rows without saying their share changes. Reference for the grader, not required: 'Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.