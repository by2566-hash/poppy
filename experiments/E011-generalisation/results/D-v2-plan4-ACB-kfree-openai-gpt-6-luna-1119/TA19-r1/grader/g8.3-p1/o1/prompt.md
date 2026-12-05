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
metric: Sum of recorded pedestrian injuries plus pedestrian deaths by primary reported contributing_factor_vehicle_1; each factor's share of total pedestrian casualties
denominator: Total recorded pedestrian injuries plus deaths over all crash rows and all years in the file
grouping: Primary reported vehicle contributing factor; NULL, blank, unknown, unspecified, and numeric-only labels grouped as Unknown / unspecified / invalid; other labels retained as recorded; zero-casualty categories omitted from plotted bars
chart_type: horizontal bar chart
probability: 0.45
WRITTEN ANSWER:
This file can answer only part of the question: failure to yield is the second-largest specified factor by recorded pedestrian injuries plus deaths, with 27,501 of 139,624 casualties (19.7%), behind driver inattention/distraction at 29,454, while 53,578 are in the unknown/unspecified/invalid group. The file answers the recorded-harm-count part, not comparative danger: across all 2,269,187 reported crash rows (2012–2026, including rows with no pedestrian casualties), the chart sums pedestrian injuries plus deaths by the primary reported vehicle factor and divides by 139,624 total pedestrian casualties. Failure to Yield Right-of-Way accounts for 27,501 casualties (19.7%), second among specified factors after Driver Inattention/Distraction; factor categories with zero casualties are omitted from the bars, and missing, default, or numeric-only factor labels are grouped as Unknown / unspecified / invalid. This is a defensible count of recorded pedestrian outcomes associated with a crash's primary reported factor, but it does not establish causation or exposure-based risk. The check found no missing injury/death values; 765,075 factor rows (33.7%) were missing/default/invalid and are retained in the explicit group, while partial 2012 and 2026 remain in the pooled total.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
factor,metric_count,denominator,share_pct
Unknown / unspecified / invalid,53578,139624,38.37305907
Driver Inattention/Distraction,29454,139624,21.09522718
Failure to Yield Right-of-Way,27501,139624,19.69647052
Backing Unsafely,5524,139624,3.95633988
Pedestrian/Bicyclist/Other Pedestrian Error/Confusion,3853,139624,2.75955423
View Obstructed/Limited,2024,139624,1.44960752
Traffic Control Disregarded,1980,139624,1.41809431
Unsafe Speed,1851,139624,1.32570332
Passenger Distraction,1561,139624,1.11800264
Aggressive Driving/Road Rage,1386,139624,0.99266602
Other Vehicular,1258,139624,0.90099123
Driver Inexperience,1233,139624,0.88308600
Glare,1150,139624,0.82364063
Turning Improperly,947,139624,0.67825016
Alcohol Involvement,853,139624,0.61092649
Passing Too Closely,724,139624,0.51853550
Passing or Lane Usage Improper,679,139624,0.48630608
Pavement Slippery,661,139624,0.47341431
Prescription Medication,343,139624,0.24565977
Following Too Closely,342,139624,0.24494356
Physical Disability,334,139624,0.23921389
Outside Car Distraction,327,139624,0.23420042
Reaction to Uninvolved Vehicle,267,139624,0.19122787
Oversized Vehicle,181,139624,0.12963387
Lost Consciousness,181,139624,0.12963387
Brakes Defective,164,139624,0.11745832
Unsafe Lane Changing,150,139624,0.10743139
Fatigued/Drowsy,135,139624,0.09668825
Other Electronic Device,126,139624,0.09024237
Obstruction/Debris,107,139624,0.07663439
Driverless/Runaway Vehicle,88,139624,0.06302641
Drugs (illegal),72,139624,0.05156707
Illnes,60,139624,0.04297255
Illness,55,139624,0.03939151
Failure to Keep Right,50,139624,0.03581046
Accelerator Defective,49,139624,0.03509425
Fell Asleep,49,139624,0.03509425
Reaction to Other Uninvolved Vehicle,36,139624,0.02578353
Tinted Windows,34,139624,0.02435111
Steering Failure,32,139624,0.02291870
Traffic Control Device Improper/Non-Working,30,139624,0.02148628
Drugs (Illegal),27,139624,0.01933765
Other Lighting Defects,24,139624,0.01718902
Cell Phone (hand-Held),22,139624,0.01575660
Tire Failure/Inadequate,22,139624,0.01575660
Lane Marking Improper/Inadequate,21,139624,0.01504039
Pavement Defective,15,139624,0.01074314
Cell Phone (hands-free),11,139624,0.00787830
Headlights Defective,9,139624,0.00644588
Windshield Inadequate,8,139624,0.00572967
Shoulders Defective/Improper,7,139624,0.00501346
Vehicle Vandalism,6,139624,0.00429726
Animals Action,6,139624,0.00429726
Texting,5,139624,0.00358105
Tow Hitch Defective,5,139624,0.00358105
Eating or Drinking,3,139624,0.00214863
Cell Phone (hand-held),3,139624,0.00214863
Using On Board Navigation Device,1,139624,0.00071621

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