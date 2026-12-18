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
metric: Count of police-reported motor vehicle crash records
denominator: No rate denominator; absolute count of records with usable ZIP codes
grouping: Normalized five-digit ZIP code
chart_type: Horizontal bar chart (top 15 of 234 usable ZIPs)
probability: 0.6
WRITTEN ANSWER:
This data answers only part of “worst”: among 2013–2025 police-reported crashes with usable ZIPs, ZIP 11207 had the most crash records, 29,269, a measure of volume rather than risk. This answers the crash-volume part of “worst” by comparing police-reported motor-vehicle crash-record counts; ZIP 11207 has the largest count, 29,269. The chart counts one record per crash in complete calendar years 2013–2025, groups normalized five-digit ZIP codes from 10000 through 11699, and has no rate denominator. It leaves crash risk per resident, trip, vehicle-mile, or road exposure unanswered, so this dataset cannot determine the highest-risk ZIP. The check found 660,027 of 2,132,218 included-period rows (30.95%) lacked a usable ZIP—660,026 missing/unknown, none default, and one impossible/out of range—so those were excluded; partial 2012 and 2026 were also excluded.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
rank,zip_code,value,plotted_in_chart
1,11207,29269,True
2,11236,20249,True
3,11101,19610,True
4,11203,19114,True
5,11234,18624,True
6,11385,18565,True
7,11208,18456,True
8,11212,18305,True
9,11201,17711,True
10,11226,17668,True
11,10019,17168,True
12,11434,16690,True
13,10016,16491,True
14,10036,16356,True
15,10001,15929,True
16,11233,15642,False
17,10002,15527,False
18,10022,15403,False
19,11206,15058,False
20,10467,14716,False
21,11368,14683,False
22,10013,14508,False
23,11211,14427,False
24,11220,14345,False
25,11230,14190,False
26,11377,13365,False
27,11373,13314,False
28,11235,12834,False
29,11354,12666,False
30,11213,12550,False
31,10466,12413,False
32,11217,12397,False
33,10458,12318,False
34,11223,11955,False
35,11432,11950,False
36,11210,11944,False
37,10457,11912,False
38,11215,11910,False
39,11221,11909,False
40,10018,11810,False
41,11372,11721,False
42,10029,11649,False
43,11219,11363,False
44,10451,11315,False
45,11355,11216,False
46,10460,11196,False
47,11218,11159,False
48,10469,11052,False
49,10011,10911,False
50,11214,10906,False
51,11420,10906,False
52,11229,10794,False
53,11204,10600,False
54,10035,10551,False
55,11222,10513,False
56,11216,10407,False
57,10468,10370,False
58,11413,10288,False
59,11435,10263,False
60,10461,10228,False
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