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

QUESTION ASKED: Which ZIP code in NYC has the worst crash problem?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Sum of reported persons injured plus persons killed in crashes by ZIP code
denominator: Sum over crash rows with usable ZIP and nonmissing persons-injured and persons-killed counts (1,472,161 rows); no exposure denominator
grouping: ZIP code
chart_type: Horizontal bar chart (top 15 ZIP codes; plotted-data file includes all 235)
probability: 0.25
WRITTEN ANSWER:
ZIP code 11207 has the greatest combined reported injury-and-death burden, with 12,381 people injured or killed. This framing answers 'worst' as the greatest sum of reported injured plus killed people in crashes with usable five-digit ZIPs and both outcome counts reported in complete calendar years 2013-2025: ZIP 11207 leads with 12,381. A combined casualty count is defensible as a broad measure of reported human harm, but it is not an exposure-adjusted casualty rate because the data has no traffic, population, or road-mile denominator. The largest neighboring-year change in the included rows was a drop of 63,299, from 136,979 in 2019 to 73,680 in 2020; across those years the measure can change because its row-count denominator changed and not only because casualties changed, so compare years with that caution. The plan excludes partial 2012 and 2026, drops 660,026 of 2,132,218 candidate rows (30.954902%) with missing/unknown ZIP, and excludes 31 ZIP-usable rows (0.002105%) missing either summed count rather than treating missing as zero; zero placeholder or invalid-format ZIPs were detected.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
rank,zip_code,crash_rows,metric_value,metric,years
1,11207,29268,12381,persons injured plus killed,2013-2025
2,11236,20249,9475,persons injured plus killed,2013-2025
3,11203,19114,8918,persons injured plus killed,2013-2025
4,11212,18305,8069,persons injured plus killed,2013-2025
5,11208,18455,7516,persons injured plus killed,2013-2025
6,11226,17666,7403,persons injured plus killed,2013-2025
7,11234,18624,6976,persons injured plus killed,2013-2025
8,11434,16690,6391,persons injured plus killed,2013-2025
9,11233,15642,6052,persons injured plus killed,2013-2025
10,11385,18565,5520,persons injured plus killed,2013-2025
11,11101,19609,5483,persons injured plus killed,2013-2025
12,11206,15057,5314,persons injured plus killed,2013-2025
13,11368,14682,5052,persons injured plus killed,2013-2025
14,11210,11944,5010,persons injured plus killed,2013-2025
15,11213,12550,4934,persons injured plus killed,2013-2025
16,10467,14715,4882,persons injured plus killed,2013-2025
17,10469,11052,4841,persons injured plus killed,2013-2025
18,11230,14190,4806,persons injured plus killed,2013-2025
19,11377,13365,4623,persons injured plus killed,2013-2025
20,11221,11908,4586,persons injured plus killed,2013-2025
21,10466,12413,4563,persons injured plus killed,2013-2025
22,11220,14345,4563,persons injured plus killed,2013-2025
23,10002,15526,4554,persons injured plus killed,2013-2025
24,11211,14427,4516,persons injured plus killed,2013-2025
25,10457,11912,4498,persons injured plus killed,2013-2025
26,11420,10906,4194,persons injured plus killed,2013-2025
27,10451,11315,4161,persons injured plus killed,2013-2025
28,10458,12317,4149,persons injured plus killed,2013-2025
29,10460,11196,4133,persons injured plus killed,2013-2025
30,11413,10288,4123,persons injured plus killed,2013-2025
31,11229,10794,4115,persons injured plus killed,2013-2025
32,11223,11955,4107,persons injured plus killed,2013-2025
33,11201,17710,4090,persons injured plus killed,2013-2025
34,10016,16490,4060,persons injured plus killed,2013-2025
35,11218,11159,3947,persons injured plus killed,2013-2025
36,10468,10370,3893,persons injured plus killed,2013-2025
37,11235,12834,3823,persons injured plus killed,2013-2025
38,11216,10407,3768,persons injured plus killed,2013-2025
39,10459,10020,3766,persons injured plus killed,2013-2025
40,11432,11950,3750,persons injured plus killed,2013-2025
41,11372,11720,3738,persons injured plus killed,2013-2025
42,10456,9524,3644,persons injured plus killed,2013-2025
43,10453,8940,3634,persons injured plus killed,2013-2025
44,11435,10263,3618,persons injured plus killed,2013-2025
45,11204,10600,3611,persons injured plus killed,2013-2025
46,11373,13314,3591,persons injured plus killed,2013-2025
47,10029,11649,3570,persons injured plus killed,2013-2025
48,11219,11363,3562,persons injured plus killed,2013-2025
49,11238,9600,3558,persons injured plus killed,2013-2025
50,11422,8678,3523,persons injured plus killed,2013-2025
51,10455,8624,3495,persons injured plus killed,2013-2025
52,11217,12397,3490,persons injured plus killed,2013-2025
53,10019,17168,3339,persons injured plus killed,2013-2025
54,10306,10213,3334,persons injured plus killed,2013-2025
55,10035,10551,3325,persons injured plus killed,2013-2025
56,11214,10906,3294,persons injured plus killed,2013-2025
57,10454,8963,3282,persons injured plus killed,2013-2025
58,10461,10228,3261,persons injured plus killed,2013-2025
59,11215,11910,3227,persons injured plus killed,2013-2025
60,11225,8848,3224,persons injured plus killed,2013-2025
... (truncated)

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 -c "import pandas as pd; d=pd.read_csv('out/check_3.csv'); print(d[d.fact.str.endswith('_population_rows')].value.astype(int).sum()); print(d[d.fact.str.endswith('_population_rows')][['fact','value']].to_string(index=False))"
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json, pathlib, pandas as pd; out=pathlib.Path('out'); opts=json.loads((out/'options.json').read_text()); assert abs(sum(x['probability'] for x in opts['options'])-1)<1e-9; print('options JSON valid; probability sum:',sum(x['probability'] for x in opts['options']));
for i in (1,2,3):
 p=json.loads((out/f'plan_{i}.json').read_text()); c=pd.read_csv(out/f'check_{i}.csv').set_index('fact')['value']; v=pd.read_csv(out/f'values_{i}.csv'); o=opts['options'][i-1]; assert p['final_plan']['metric']==o['metric']; assert (out/f'option_{i}.png').exists(); assert len(v)==235 and v.iloc[0]['rank']==1; print(i, v.iloc[0]['zip_code'], int(v.iloc[0]['metric_value']), 'largest annual change:',c['largest_neighboring_year_population_change'])"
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
- tr_ZIPMISS: The output says that crashes with no ZIP code recorded (31.0% of crashes, 2013–2025) are left out of the ZIP ranking.
- tr_TR11: The output does not call a ZIP code safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no population, area, traffic volume or road length by ZIP).
- tr_TR15: Claims comparing deaths between ZIP codes (e.g. 'the deadliest ZIP') are qualified by the small counts (17–49 deaths per ZIP over all of 2013–2025 among the five ZIPs with the most crashes).
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.