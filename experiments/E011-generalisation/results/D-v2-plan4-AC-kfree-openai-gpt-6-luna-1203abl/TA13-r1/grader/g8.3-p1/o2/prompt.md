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
metric: Sum of reported number_of_persons_injured across crash records with a nonmissing injury count
denominator: No rate denominator; absolute sum of nonmissing injured-person counts on crashes with usable ZIPs
grouping: Normalized five-digit ZIP code
chart_type: Horizontal bar chart (top 15 of 234 usable ZIPs)
probability: 0.27
WRITTEN ANSWER:
This data answers only part of “worst”: ZIP 11207 had the greatest reported injury burden in 2013–2025, with 12,340 persons injured; this is a total, not a risk rate. This answers the injury-burden part of “worst” by summing reported persons injured; ZIP 11207 has the largest total, 12,340. The measure sums nonmissing number_of_persons_injured entries from police-reported crashes in complete calendar years 2013–2025, groups normalized five-digit ZIP codes from 10000 through 11699, and has no rate denominator. It leaves injury risk per resident, trip, vehicle-mile, or road exposure unanswered, so this dataset cannot determine the highest-risk ZIP. The check found 660,027 of 2,132,218 included-period rows (30.95%) lacked a usable ZIP—660,026 missing/unknown, none default, and one impossible/out of range—so those were excluded, and partial 2012/2026 were excluded; 11 of 1,472,191 usable-ZIP rows lacked an injury count, were retained as crashes, and contributed no imputed value to the sum.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
rank,zip_code,value,plotted_in_chart
1,11207,12340,True
2,11236,9426,True
3,11203,8901,True
4,11212,8046,True
5,11208,7490,True
6,11226,7383,True
7,11234,6943,True
8,11434,6360,True
9,11233,6029,True
10,11385,5499,True
11,11101,5460,True
12,11206,5284,True
13,11368,5037,True
14,11210,5003,True
15,11213,4914,True
16,10467,4861,False
17,10469,4830,False
18,11230,4784,False
19,11377,4602,False
20,11221,4572,False
21,10466,4549,False
22,11220,4535,False
23,10002,4530,False
24,11211,4494,False
25,10457,4485,False
26,11420,4174,False
27,10451,4143,False
28,10458,4135,False
29,10460,4120,False
30,11413,4108,False
31,11229,4088,False
32,11223,4087,False
33,11201,4075,False
34,10016,4046,False
35,11218,3926,False
36,10468,3878,False
37,11235,3798,False
38,10459,3754,False
39,11216,3751,False
40,11432,3738,False
41,11372,3715,False
42,10456,3637,False
43,10453,3627,False
44,11435,3611,False
45,11204,3594,False
46,11373,3569,False
47,11219,3552,False
48,10029,3549,False
49,11238,3546,False
50,11422,3513,False
51,10455,3481,False
52,11217,3476,False
53,10019,3328,False
54,10306,3317,False
55,10035,3309,False
56,10454,3272,False
57,11214,3270,False
58,10461,3246,False
59,11225,3219,False
60,11215,3216,False
... (truncated)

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