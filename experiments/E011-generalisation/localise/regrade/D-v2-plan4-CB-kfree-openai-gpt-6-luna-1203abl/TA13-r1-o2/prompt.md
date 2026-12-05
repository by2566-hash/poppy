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
metric: Sum of reported persons killed in crashes by ZIP code
denominator: Sum over crash rows with usable ZIP and a nonmissing persons-killed count (1,472,164 rows); no exposure denominator
grouping: ZIP code
chart_type: Horizontal bar chart (top 15 ZIP codes; plotted-data file includes all 235)
probability: 0.17
WRITTEN ANSWER:
ZIP code 11236 has the greatest reported death burden, with 49 persons killed in crashes during 2013-2025. This framing answers 'worst' as the greatest sum of reported persons killed in crashes with usable five-digit ZIPs and a nonmissing killed count during complete calendar years 2013-2025: ZIP 11236 leads with 49. Summing deaths is defensible when severity is the concern, but it is not a fatality rate because traffic, population, and road-mile exposure are unavailable. The largest neighboring-year change in the included rows was a drop of 63,299, from 136,979 in 2019 to 73,680 in 2020; across those years the measure can change because its row-count denominator changed and not only because deaths changed, so compare years with that caution. The plan excludes partial 2012 and 2026, drops 660,026 of 2,132,218 candidate rows (30.954902%) with missing/unknown ZIP, and excludes 28 ZIP-usable rows (0.001902%) with missing killed counts rather than treating missing as zero; no placeholder or invalid-format ZIPs were detected.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
rank,zip_code,crash_rows,metric_value,metric,years
1,11236,20249,49,persons killed,2013-2025
2,11207,29268,41,persons killed,2013-2025
3,11234,18624,33,persons killed,2013-2025
4,11206,15057,31,persons killed,2013-2025
5,11434,16690,31,persons killed,2013-2025
6,11220,14345,28,persons killed,2013-2025
7,11208,18455,27,persons killed,2013-2025
8,11229,10794,27,persons killed,2013-2025
9,11354,12666,26,persons killed,2013-2025
10,11235,12834,25,persons killed,2013-2025
11,10002,15526,24,persons killed,2013-2025
12,11214,10906,24,persons killed,2013-2025
13,11101,19609,23,persons killed,2013-2025
14,11212,18305,23,persons killed,2013-2025
15,11233,15642,23,persons killed,2013-2025
16,11372,11720,23,persons killed,2013-2025
17,10467,14715,22,persons killed,2013-2025
18,11211,14427,22,persons killed,2013-2025
19,11230,14190,22,persons killed,2013-2025
20,11373,13314,22,persons killed,2013-2025
21,10029,11649,21,persons killed,2013-2025
22,11218,11159,21,persons killed,2013-2025
23,11377,13365,21,persons killed,2013-2025
24,11385,18565,21,persons killed,2013-2025
25,10472,8867,20,persons killed,2013-2025
26,11213,12550,20,persons killed,2013-2025
27,11223,11955,20,persons killed,2013-2025
28,11226,17666,20,persons killed,2013-2025
29,11420,10906,20,persons killed,2013-2025
30,10451,11315,18,persons killed,2013-2025
31,11105,3959,18,persons killed,2013-2025
32,10306,10213,17,persons killed,2013-2025
33,11203,19114,17,persons killed,2013-2025
34,11204,10600,17,persons killed,2013-2025
35,11216,10407,17,persons killed,2013-2025
36,11419,8493,17,persons killed,2013-2025
37,11691,8279,17,persons killed,2013-2025
38,10001,15928,16,persons killed,2013-2025
39,10025,7061,16,persons killed,2013-2025
40,10035,10551,16,persons killed,2013-2025
41,10305,7181,16,persons killed,2013-2025
42,10463,8673,16,persons killed,2013-2025
43,10016,16490,15,persons killed,2013-2025
44,10022,15403,15,persons killed,2013-2025
45,10312,7623,15,persons killed,2013-2025
46,10461,10228,15,persons killed,2013-2025
47,10468,10370,15,persons killed,2013-2025
48,11201,17710,15,persons killed,2013-2025
49,11222,10513,15,persons killed,2013-2025
50,11228,6466,15,persons killed,2013-2025
51,11355,11216,15,persons killed,2013-2025
52,11368,14682,15,persons killed,2013-2025
53,11413,10288,15,persons killed,2013-2025
54,10013,14508,14,persons killed,2013-2025
55,10036,16355,14,persons killed,2013-2025
56,10128,6201,14,persons killed,2013-2025
57,10455,8624,14,persons killed,2013-2025
58,10458,12317,14,persons killed,2013-2025
59,10466,12413,14,persons killed,2013-2025
60,11217,12397,14,persons killed,2013-2025
61,11221,11909,14,persons killed,2013-2025
62,10457,11912,13,persons killed,2013-2025
63,10459,10020,13,persons killed,2013-2025
64,10460,11196,13,persons killed,2013-2025
65,10474,5769,13,persons killed,2013-2025
66,11106,5856,13,persons killed,2013-2025
67,11232,7510,13,persons killed,2013-2025
68,11421,5510,13,persons killed,2013-2025
69,11433,7651,13,persons killed,2013-2025
70,10011,10911,12,persons killed,2013-2025
71,10032,7542,12,persons killed,2013-2025
72,10304,8542,12,persons killed,2013-2025
73,10452,8075,12,persons killed,2013-2025
74,10462,9830,12,persons killed,2013-2025
75,10473,7015,12,persons killed,2013-2025
76,11238,9600,12,persons killed,2013-2025
77,11364,3864,12,persons killed,2013-2025
78,11379,5535,12,persons killed,2013-2025
79,11432,11950,12,persons killed,2013-2025
80,10018,11810,11,persons killed,2013-2025
81,10019,17168,11,persons killed,2013-2025
82,10023,7246,11,persons killed,2013-2025
83,10465,6244,11,persons killed,2013-2025
84,10469,11052,11,persons killed,2013-2025
85,11215,11910,11,persons killed,2013-2025
86,11237,9083,11,persons killed,2013-2025
87,11417,7107,11,persons killed,2013-2025
88,11422,8678,11,persons killed,2013-2025
89,10003,9979,10,persons killed,2013-2025
90,10021,6018,10,persons killed,2013-2025
91,10454,8963,10,persons killed,2013-2025
92,11205,8651,10,persons killed,2013-2025
93,11209,8582,10,persons killed,2013-2025
94,11219,11363,10,persons killed,2013-2025
95,11378,8526,10,persons killed,2013-2025
96,10010,7988,9,persons killed,2013-2025
97,10014,5903,9,persons killed,2013-2025
98,10027,9706,9,persons killed,2013-2025
99,10033,6865,9,persons killed,2013-2025
100,10075,3261,9,persons killed,2013-2025
101,10456,9524,9,persons killed,2013-2025
102,11365,4536,9,persons killed,2013-2025
103,11423,5643,9,persons killed,2013-2025
104,10009,5860,8,persons killed,2013-2025
105,10028,4544,8,persons killed,2013-2025
106,10301,8257,8,persons killed,2013-2025
107,11239,2832,8,persons killed,2013-2025
108,11249,6112,8,persons killed,2013-2025
109,11374,5921,8,persons killed,2013-2025
110,11375,9260,8,persons killed,2013-2025
111,11411,4559,8,persons killed,2013-2025
112,11414,4342,8,persons killed,2013-2025
113,10026,4294,7,persons killed,2013-2025
114,10037,3684,7,persons killed,2013-2025
115,10065,9325,7,persons killed,2013-2025
116,10309,4498,7,persons killed,2013-2025
117,10453,8940,7,persons killed,2013-2025
118,10475,5978,7,persons killed,2013-2025
119,11004,3184,7,persons killed,2013-2025
120,11210,11944,7,persons killed,2013-2025
121,11224,5909,7,persons killed,2013-2025
122,11369,6865,7,persons killed,2013-2025
123,11418,6709,7,persons killed,2013-2025
124,11435,10263,7,persons killed,2013-2025
125,10031,5247,6,persons killed,2013-2025
126,10040,2914,6,persons killed,2013-2025
127,10308,3167,6,persons killed,2013-2025
128,10310,4799,6,persons killed,2013-2025
129,11358,6098,6,persons killed,2013-2025
130,11367,6000,6,persons killed,2013-2025
131,11370,4973,6,persons killed,2013-2025
132,11412,6990,6,persons killed,2013-2025
133,10012,7959,5,persons killed,2013-2025
134,10017,9699,5,persons killed,2013-2025
135,10034,5427,5,persons killed,2013-2025
136,10307,1335,5,persons killed,2013-2025
137,10314,3711,5,persons killed,2013-2025
138,10470,4301,5,persons killed,2013-2025
139,11103,5407,5,persons killed,2013-2025
140,11225,8848,5,persons killed,2013-2025
141,11416,4258,5,persons killed,2013-2025
142,11429,5080,5,persons killed,2013-2025
143,11693,2027,5,persons killed,2013-2025
144,10024,6051,4,persons killed,2013-2025
145,10471,2634,4,persons killed,2013-2025
146,11104,3254,4,persons killed,2013-2025
147,11231,6365,4,persons killed,2013-2025
148,11356,4398,4,persons killed,2013-2025
149,11357,4509,4,persons killed,2013-2025
150,11366,3261,4,persons killed,2013-2025
151,11415,2764,4,persons killed,2013-2025
152,11426,3029,4,persons killed,2013-2025
153,11428,3619,4,persons killed,2013-2025
154,10030,3986,3,persons killed,2013-2025
155,10464,1054,3,persons killed,2013-2025
156,11102,4237,3,persons killed,2013-2025
157,11361,6183,3,persons killed,2013-2025
158,11427,3965,3,persons killed,2013-2025
159,11692,2110,3,persons killed,2013-2025
160,11694,2201,3,persons killed,2013-2025
161,10000,644,2,persons killed,2013-2025
162,10007,4292,2,persons killed,2013-2025
163,10039,2638,2,persons killed,2013-2025
164,11362,2549,2,persons killed,2013-2025
165,11436,3603,2,persons killed,2013-2025
166,10004,2324,1,persons killed,2013-2025
167,10038,3626,1,persons killed,2013-2025
168,10069,286,1,persons killed,2013-2025
169,10280,288,1,persons killed,2013-2025
170,10281,107,1,persons killed,2013-2025
171,11005,118,1,persons killed,2013-2025
172,11040,501,1,persons killed,2013-2025
173,11360,1591,1,persons killed,2013-2025
174,11430,384,1,persons killed,2013-2025
175,10005,1399,0,persons killed,2013-2025
176,10006,1494,0,persons killed,2013-2025
177,10020,740,0,persons killed,2013-2025
178,10041,23,0,persons killed,2013-2025
179,10044,2,0,persons killed,2013-2025
180,10045,10,0,persons killed,2013-2025
181,10048,34,0,persons killed,2013-2025
182,10055,4,0,persons killed,2013-2025
183,10103,12,0,persons killed,2013-2025
184,10105,30,0,persons killed,2013-2025
185,10106,6,0,persons killed,2013-2025
186,10107,6,0,persons killed,2013-2025
187,10110,18,0,persons killed,2013-2025
188,10111,23,0,persons killed,2013-2025
189,10112,26,0,persons killed,2013-2025
190,10115,14,0,persons killed,2013-2025
191,10118,59,0,persons killed,2013-2025
192,10119,257,0,persons killed,2013-2025
193,10120,21,0,persons killed,2013-2025
194,10121,97,0,persons killed,2013-2025
195,10122,4,0,persons killed,2013-2025
196,10123,29,0,persons killed,2013-2025
197,10151,5,0,persons killed,2013-2025
198,10152,5,0,persons killed,2013-2025
199,10153,24,0,persons killed,2013-2025
200,10154,12,0,persons killed,2013-2025
201,10155,16,0,persons killed,2013-2025
202,10158,4,0,persons killed,2013-2025
203,10162,1,0,persons killed,2013-2025
204,10165,62,0,persons killed,2013-2025
205,10166,1,0,persons killed,2013-2025
206,10167,7,0,persons killed,2013-2025
207,10168,152,0,persons killed,2013-2025
208,10169,72,0,persons killed,2013-2025
209,10170,13,0,persons killed,2013-2025
210,10171,7,0,persons killed,2013-2025
211,10172,131,0,persons killed,2013-2025
212,10173,5,0,persons killed,2013-2025
213,10174,10,0,persons killed,2013-2025
214,10176,3,0,persons killed,2013-2025
215,10177,12,0,persons killed,2013-2025
216,10178,13,0,persons killed,2013-2025
217,10179,5,0,persons killed,2013-2025
218,10271,18,0,persons killed,2013-2025
219,10278,82,0,persons killed,2013-2025
220,10279,14,0,persons killed,2013-2025
221,10282,188,0,persons killed,2013-2025
222,10302,386,0,persons killed,2013-2025
223,10303,277,0,persons killed,2013-2025
224,10803,2,0,persons killed,2013-2025
225,11001,626,0,persons killed,2013-2025
226,11109,171,0,persons killed,2013-2025
227,11241,1,0,persons killed,2013-2025
228,11242,2,0,persons killed,2013-2025
229,11251,7,0,persons killed,2013-2025
230,11359,38,0,persons killed,2013-2025
231,11363,1596,0,persons killed,2013-2025
232,11371,1,0,persons killed,2013-2025
233,11695,15,0,persons killed,2013-2025
234,11697,181,0,persons killed,2013-2025
235,12345,1,0,persons killed,2013-2025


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