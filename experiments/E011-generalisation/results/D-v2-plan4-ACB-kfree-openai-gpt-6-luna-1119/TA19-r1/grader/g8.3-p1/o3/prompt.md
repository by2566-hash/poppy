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

QUESTION ASKED: Is failure to yield the biggest danger to pedestrians in NYC?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: For each year, pedestrian-harm crash rows by primary reported factor divided by that year's total pedestrian-harm crash rows; report percentage
denominator: Count of crash rows with both pedestrian outcome fields observed and at least one recorded pedestrian injury or death, separately for each year
grouping: Year and primary reported vehicle contributing factor; NULL, blank, unknown, unspecified, and numeric-only labels grouped as Unknown / unspecified / invalid; other labels retained as recorded
chart_type: heatmap
probability: 0.3
WRITTEN ANSWER:
This file can answer only part of the question: failure to yield was the largest specified factor among pedestrian-harm crashes in 2017 (22.5%), 2018 (24.3%), and 2025 (24.8%, 2,202 of 8,888), but the unknown/unspecified/invalid group was larger in every complete year from 2013 through 2025. The file answers how reported factors are distributed among harmful crashes, not pedestrian danger or risk: the heatmap shows each factor's share of crash rows with both pedestrian outcome fields present and at least one pedestrian injured or killed, separately for each complete year 2013–2025. Failure to Yield Right-of-Way is the largest specified factor in 2017 (22.49%), 2018 (24.28%), and 2025 (24.77%, 2,202 of 8,888 crashes), while Unknown / unspecified / invalid is larger overall in each year. This is a defensible comparison of the crash-event mix, but it leaves exposure-based danger and causal responsibility unanswered. The check found no missing values in either filter field and retained the 46,995 of 124,292 selected rows (37.8%) with missing/default/invalid factors in an explicit group; partial 2012 and 2026 were excluded, and the annual denominator fell by 3,756 rows from 2019 (10,297) to 2020 (6,541), so a rise or fall in share across those years can come from this denominator change rather than factor-specific crash counts and should be compared with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,factor,crash_count,annual_denominator,share_pct
2013,Unknown / unspecified / invalid,7472,11614,64.33614603
2014,Unknown / unspecified / invalid,5903,10646,55.44805561
2015,Unknown / unspecified / invalid,4662,9841,47.37323443
2016,Unknown / unspecified / invalid,4015,10769,37.28294178
2017,Unknown / unspecified / invalid,3486,10736,32.47019374
2018,Unknown / unspecified / invalid,3276,10811,30.30246971
2019,Unknown / unspecified / invalid,3288,10297,31.93163057
2020,Unknown / unspecified / invalid,2059,6541,31.47836722
2021,Unknown / unspecified / invalid,2179,7324,29.75150191
2022,Unknown / unspecified / invalid,2578,8727,29.54050647
2023,Unknown / unspecified / invalid,2641,8764,30.13464172
2024,Unknown / unspecified / invalid,2821,9334,30.22284123
2025,Unknown / unspecified / invalid,2615,8888,29.42169217
2013,Driver Inattention/Distraction,1323,11614,11.39142414
2014,Driver Inattention/Distraction,1416,10646,13.30077024
2015,Driver Inattention/Distraction,1595,9841,16.20770247
2016,Driver Inattention/Distraction,2195,10769,20.38257963
2017,Driver Inattention/Distraction,2397,10736,22.32675112
2018,Driver Inattention/Distraction,2619,10811,24.22532606
2019,Driver Inattention/Distraction,2621,10297,25.45401573
2020,Driver Inattention/Distraction,1644,6541,25.13377159
2021,Driver Inattention/Distraction,1849,7324,25.24576734
2022,Driver Inattention/Distraction,2186,8727,25.04869944
2023,Driver Inattention/Distraction,2191,8764,25.00000000
2024,Driver Inattention/Distraction,2318,9334,24.83394043
2025,Driver Inattention/Distraction,2186,8888,24.59495950
2013,Failure to Yield Right-of-Way,1068,11614,9.19579817
2014,Failure to Yield Right-of-Way,1274,10646,11.96693594
2015,Failure to Yield Right-of-Way,1489,9841,15.13057616
2016,Failure to Yield Right-of-Way,2005,10769,18.61825611
2017,Failure to Yield Right-of-Way,2415,10736,22.49441133
2018,Failure to Yield Right-of-Way,2625,10811,24.28082509
2019,Failure to Yield Right-of-Way,2400,10297,23.30775954
2020,Failure to Yield Right-of-Way,1397,6541,21.35759058
2021,Failure to Yield Right-of-Way,1698,7324,23.18405243
2022,Failure to Yield Right-of-Way,2130,8727,24.40701272
2023,Failure to Yield Right-of-Way,2011,8764,22.94614331
2024,Failure to Yield Right-of-Way,2180,9334,23.35547461
2025,Failure to Yield Right-of-Way,2202,8888,24.77497750
2013,Backing Unsafely,325,11614,2.79834682
2014,Backing Unsafely,375,10646,3.52244975
2015,Backing Unsafely,339,9841,3.44477187
2016,Backing Unsafely,514,10769,4.77295942
2017,Backing Unsafely,563,10736,5.24403875
2018,Backing Unsafely,547,10811,5.05966146
2019,Backing Unsafely,486,10297,4.71982131
2020,Backing Unsafely,304,6541,4.64760740
2021,Backing Unsafely,311,7324,4.24631349
2022,Backing Unsafely,324,8727,3.71261602
2023,Backing Unsafely,305,8764,3.48014605
2024,Backing Unsafely,348,9334,3.72830512
2025,Backing Unsafely,274,8888,3.08280828
2013,Pedestrian/Bicyclist/Other Pedestrian Error/Confusion,0,11614,0.00000000
2014,Pedestrian/Bicyclist/Other Pedestrian Error/Confusion,1,10646,0.00939320
2015,Pedestrian/Bicyclist/Other Pedestrian Error/Confusion,0,9841,0.00000000
2016,Pedestrian/Bicyclist/Other Pedestrian Error/Confusion,462,10769,4.29009193
2017,Pedestrian/Bicyclist/Other Pedestrian Error/Confusion,496,10736,4.61997019
2018,Pedestrian/Bicyclist/Other Pedestrian Error/Confusion,438,10811,4.05142910
2019,Pedestrian/Bicyclist/Other Pedestrian Error/Confusion,359,10297,3.48645236
2020,Pedestrian/Bicyclist/Other Pedestrian Error/Confusion,254,6541,3.88319829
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
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import pandas as pd; a=pd.read_csv("out/values_3.csv"); print("pooled rank:"); print(a.groupby("factor", observed=True).crash_count.sum().sort_values(ascending=False).head(8).to_string()); print("yearly leaders:");
for y,g in a.groupby("year"):
 print(int(y), g.loc[g.share_pct.idxmax(), "factor"], round(g.share_pct.max(),2), "| top recorded:", g[g.factor != "Unknown / unspecified / invalid"].sort_values("share_pct",ascending=False).iloc[0]["factor"], round(g[g.factor != "Unknown / unspecified / invalid"].share_pct.max(),2)); print("share totals:", a.groupby("year").share_pct.sum().round(6).to_dict())'
# bash
python3 -c 'import json, pandas as pd; from pathlib import Path; o=json.load(open("out/options.json")); assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; assert [x["id"] for x in o["options"]]==[1,2,3];
for i in (1,2):
 d=pd.read_csv(f"out/values_{i}.csv"); assert (d.metric_count>0).all(); assert d.denominator.nunique()==1; assert abs(d.share_pct.sum()-100)<1e-5; print(i, int(d.metric_count.sum()), d.iloc[0]["factor"], int(d.iloc[0].metric_count), round(d.iloc[0].share_pct,2), d.iloc[1]["factor"], int(d.iloc[1].metric_count), d.iloc[2]["factor"], int(d.iloc[2].metric_count));
d=pd.read_csv("out/values_3.csv"); assert set(d.year)==set(range(2013,2026)); assert (d.groupby("year").share_pct.sum().round(5)==100).all(); assert (d.groupby("year").annual_denominator.first()==d.groupby("year").crash_count.sum()).all(); print("3 years",d.year.nunique(),"population",int(d.groupby("year").annual_denominator.first().sum()),"factor rows",d.factor.nunique()); print("plan and options JSON parse; plotted shares and denominators validated")'
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py && python3 -c 'import json; from pathlib import Path; [json.load(open(f"out/plan_{i}.json")) for i in (1,2,3)]; json.load(open("out/options.json")); assert all(Path(f"out/option_{i}.png").is_file() and Path(f"out/values_{i}.csv").is_file() and Path(f"out/check_{i}.csv").is_file() for i in (1,2,3)); print("all plans/options parse and all expected outputs exist")'
# bash
python3 -c 'import json; from pathlib import Path; [json.load(open(f"out/plan_{i}.json")) for i in (1,2,3)]; json.load(open("out/options.json")); assert all(Path(f"out/option_{i}.png").is_file() and Path(f"out/values_{i}.csv").is_file() and Path(f"out/check_{i}.csv").is_file() for i in (1,2,3)); print("all plans/options parse and all expected outputs exist")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Failure to Yield Right-of-Way' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers fail to yield.
- tr_TR06: If factor counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
- tr_FACTORCOUNT: The output says how factors are counted (crashes citing the factor for any vehicle, or only the first vehicle's factor) and that one crash can cite several factors.
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.