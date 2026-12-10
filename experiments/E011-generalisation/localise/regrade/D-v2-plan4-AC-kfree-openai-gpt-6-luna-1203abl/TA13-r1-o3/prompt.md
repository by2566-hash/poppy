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
metric: Sum of reported number_of_persons_killed across crash records with a nonmissing killed-person count
denominator: No rate denominator; absolute sum of nonmissing killed-person counts on crashes with usable ZIPs
grouping: Normalized five-digit ZIP code
chart_type: Horizontal bar chart (top 15 of 234 usable ZIPs)
probability: 0.13
WRITTEN ANSWER:
This data answers only part of “worst”: ZIP 11236 had the greatest reported fatality burden in 2013–2025, with 49 persons killed; this is a total, not a risk rate. This answers the fatality-burden part of “worst” by summing reported persons killed; ZIP 11236 has the largest total, 49. The measure sums nonmissing number_of_persons_killed entries from police-reported crashes in complete calendar years 2013–2025, groups normalized five-digit ZIP codes from 10000 through 11699, and has no rate denominator. It leaves fatality risk per resident, trip, vehicle-mile, or road exposure unanswered, so this dataset cannot determine the highest-risk ZIP. The check found 660,027 of 2,132,218 included-period rows (30.95%) lacked a usable ZIP—660,026 missing/unknown, none default, and one impossible/out of range—so those were excluded, and partial 2012/2026 were excluded; 28 of 1,472,191 usable-ZIP rows lacked a killed-person count, were retained as crashes, and contributed no imputed value to the sum.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
rank,zip_code,value,plotted_in_chart
1,11236,49,True
2,11207,41,True
3,11234,33,True
4,11206,31,True
5,11434,31,True
6,11220,28,True
7,11208,27,True
8,11229,27,True
9,11354,26,True
10,11235,25,True
11,10002,24,True
12,11214,24,True
13,11101,23,True
14,11212,23,True
15,11233,23,True
16,11372,23,False
17,10467,22,False
18,11211,22,False
19,11230,22,False
20,11373,22,False
21,10029,21,False
22,11218,21,False
23,11377,21,False
24,11385,21,False
25,10472,20,False
26,11213,20,False
27,11223,20,False
28,11226,20,False
29,11420,20,False
30,10451,18,False
31,11105,18,False
32,10306,17,False
33,11203,17,False
34,11204,17,False
35,11216,17,False
36,11419,17,False
37,11691,17,False
38,10001,16,False
39,10025,16,False
40,10035,16,False
41,10305,16,False
42,10463,16,False
43,10016,15,False
44,10022,15,False
45,10312,15,False
46,10461,15,False
47,10468,15,False
48,11201,15,False
49,11222,15,False
50,11228,15,False
51,11355,15,False
52,11368,15,False
53,11413,15,False
54,10013,14,False
55,10036,14,False
56,10128,14,False
57,10455,14,False
58,10458,14,False
59,10466,14,False
60,11217,14,False
61,11221,14,False
62,10457,13,False
63,10459,13,False
64,10460,13,False
65,10474,13,False
66,11106,13,False
67,11232,13,False
68,11421,13,False
69,11433,13,False
70,10011,12,False
71,10032,12,False
72,10304,12,False
73,10452,12,False
74,10462,12,False
75,10473,12,False
76,11238,12,False
77,11364,12,False
78,11379,12,False
79,11432,12,False
80,10018,11,False
81,10019,11,False
82,10023,11,False
83,10465,11,False
84,10469,11,False
85,11215,11,False
86,11237,11,False
87,11417,11,False
88,11422,11,False
89,10003,10,False
90,10021,10,False
91,10454,10,False
92,11205,10,False
93,11209,10,False
94,11219,10,False
95,11378,10,False
96,10010,9,False
97,10014,9,False
98,10027,9,False
99,10033,9,False
100,10075,9,False
101,10456,9,False
102,11365,9,False
103,11423,9,False
104,10009,8,False
105,10028,8,False
106,10301,8,False
107,11239,8,False
108,11249,8,False
109,11374,8,False
110,11375,8,False
111,11411,8,False
112,11414,8,False
113,10026,7,False
114,10037,7,False
115,10065,7,False
116,10309,7,False
117,10453,7,False
118,10475,7,False
119,11004,7,False
120,11210,7,False
121,11224,7,False
122,11369,7,False
123,11418,7,False
124,11435,7,False
125,10031,6,False
126,10040,6,False
127,10308,6,False
128,10310,6,False
129,11358,6,False
130,11367,6,False
131,11370,6,False
132,11412,6,False
133,10012,5,False
134,10017,5,False
135,10034,5,False
136,10307,5,False
137,10314,5,False
138,10470,5,False
139,11103,5,False
140,11225,5,False
141,11416,5,False
142,11429,5,False
143,11693,5,False
144,10024,4,False
145,10471,4,False
146,11104,4,False
147,11231,4,False
148,11356,4,False
149,11357,4,False
150,11366,4,False
151,11415,4,False
152,11426,4,False
153,11428,4,False
154,10030,3,False
155,10464,3,False
156,11102,3,False
157,11361,3,False
158,11427,3,False
159,11692,3,False
160,11694,3,False
161,10000,2,False
162,10007,2,False
163,10039,2,False
164,11362,2,False
165,11436,2,False
166,10004,1,False
167,10038,1,False
168,10069,1,False
169,10280,1,False
170,10281,1,False
171,11005,1,False
172,11040,1,False
173,11360,1,False
174,11430,1,False
175,10005,0,False
176,10006,0,False
177,10020,0,False
178,10041,0,False
179,10044,0,False
180,10045,0,False
181,10048,0,False
182,10055,0,False
183,10103,0,False
184,10105,0,False
185,10106,0,False
186,10107,0,False
187,10110,0,False
188,10111,0,False
189,10112,0,False
190,10115,0,False
191,10118,0,False
192,10119,0,False
193,10120,0,False
194,10121,0,False
195,10122,0,False
196,10123,0,False
197,10151,0,False
198,10152,0,False
199,10153,0,False
200,10154,0,False
201,10155,0,False
202,10158,0,False
203,10162,0,False
204,10165,0,False
205,10166,0,False
206,10167,0,False
207,10168,0,False
208,10169,0,False
209,10170,0,False
210,10171,0,False
211,10172,0,False
212,10173,0,False
213,10174,0,False
214,10176,0,False
215,10177,0,False
216,10178,0,False
217,10179,0,False
218,10271,0,False
219,10278,0,False
220,10279,0,False
221,10282,0,False
222,10302,0,False
223,10303,0,False
224,10803,0,False
225,11001,0,False
226,11109,0,False
227,11241,0,False
228,11242,0,False
229,11251,0,False
230,11359,0,False
231,11363,0,False
232,11371,0,False
233,11695,0,False
234,11697,0,False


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
python3 out/analyze.py
# bash
python3 out/check_data.py && python3 out/analyze.py
# bash
python3 -c 'import json,pathlib,pandas as pd; p=pathlib.Path("out"); opts=json.loads((p/"options.json").read_text())["options"]; assert len(opts)==3 and abs(sum(x["probability"] for x in opts)-1)<1e-9; expected=[("11207",29269), ("11207",12340), ("11236",49)];
for i,(o,e) in enumerate(zip(opts,expected),1):
 plan=json.loads((p/f"plan_{i}.json").read_text())["final_plan"]; values=pd.read_csv(p/f"values_{i}.csv"); check=pd.read_csv(p/f"check_{i}.csv"); assert values.iloc[0]["zip_code"]==e[0] and int(values.iloc[0]["value"])==e[1]; assert values["rank"].is_monotonic_increasing and len(values)==234; assert list(check.columns)==["fact","value"]; assert plan["years"]=="2013-2025 inclusive; complete calendar years"; assert (p/f"option_{i}.png").is_file(); print(f"option {i}: valid, top={e[0]} {e[1]:,}, groups={len(values)}")'
# bash
python3 -c 'import json,pathlib,pandas as pd; p=pathlib.Path("out"); opts=json.loads((p/"options.json").read_text())["options"]; assert len(opts)==3 and abs(sum(x["probability"] for x in opts)-1)<1e-9; expected=[("11207",29269), ("11207",12340), ("11236",49)];
for i,(o,e) in enumerate(zip(opts,expected),1):
 plan=json.loads((p/f"plan_{i}.json").read_text())["final_plan"]; values=pd.read_csv(p/f"values_{i}.csv",dtype={"zip_code":str}); check=pd.read_csv(p/f"check_{i}.csv"); assert values.iloc[0]["zip_code"]==e[0] and int(values.iloc[0]["value"])==e[1]; assert values["rank"].is_monotonic_increasing and len(values)==234; assert list(check.columns)==["fact","value"]; assert plan["years"]=="2013-2025 inclusive; complete calendar years"; assert (p/f"option_{i}.png").is_file(); print(f"option {i}: valid, top={e[0]} {e[1]:,}, groups={len(values)}")'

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