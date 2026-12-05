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
metric: Annual share of police-reported crashes with at least one pedestrian death, by primary reported contributing factor
denominator: For each year, all eligible police-reported crash records with at least one pedestrian death; one record per crash; pooled denominator for 2013–2025 summary
grouping: Year and primary contributing_factor_vehicle_1 label; null, blank, and unknown/unspecified/not-reported sentinel labels as Not reported; six most frequent named factors plus Failure to Yield Right-of-Way if needed, remaining named labels as Other reported factors; pooled 2013–2025 bar
chart_type: 100% stacked bar chart by year, with pooled-period bar
probability: 0.4
WRITTEN ANSWER:
This data can answer the question only partly: among 1,664 pedestrian-fatal crash records in 2013–2025, Failure to Yield Right-of-Way is the primary factor in 228 (13.7%), below Driver Inattention/Distraction at 248 (14.9%), while 785 (47.2%) are Not reported. This framing measures, for each complete year 2013–2025 and for the pooled period, the share of crash records with at least one pedestrian death assigned to contributing_factor_vehicle_1; each qualifying crash record is counted once. The pooled bar shows 228 of 1,664 fatal-crash records (13.7%) assigned to Failure to Yield Right-of-Way, compared with 248 (14.9%) for Driver Inattention/Distraction and 785 (47.2%) Not reported; the six most frequent named factors are shown individually, Failure to Yield is included if not among them, and remaining named factors are combined as Other reported factors. This is a defensible view of the distribution among severe recorded crashes, but it does not establish causation or pedestrian risk per exposure and uses only the primary factor field. The check found partial 2012 and 2026 were excluded, no final-year pedestrian-death fields were missing, and 25 null plus 760 unknown/not-reported/unspecified primary factors were retained as Not reported; fatal-crash denominators changed most from 173 in 2013 to 133 in 2014, a decrease of 40, so a year-to-year share change across 2013–14 can reflect this denominator change and not a change in the factor-specific fatal-crash count, and should be compared with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
period,primary_factor_group,fatal_crash_rows,denominator_fatal_crashes,share_percent
2013,Alcohol Involvement,4,173,2.3121387283236996
2013,Driver Inattention/Distraction,10,173,5.780346820809249
2013,Failure to Yield Right-of-Way,17,173,9.826589595375722
2013,Not reported,111,173,64.16184971098266
2013,Other reported factors,26,173,15.028901734104046
2013,Traffic Control Disregarded,5,173,2.8901734104046244
2014,Alcohol Involvement,3,133,2.255639097744361
2014,Driver Inattention/Distraction,13,133,9.774436090225564
2014,Failure to Yield Right-of-Way,20,133,15.037593984962406
2014,Not reported,70,133,52.63157894736842
2014,Other reported factors,23,133,17.293233082706767
2014,Traffic Control Disregarded,4,133,3.007518796992481
2015,Alcohol Involvement,1,131,0.7633587786259542
2015,Driver Inattention/Distraction,25,131,19.083969465648856
2015,Failure to Yield Right-of-Way,14,131,10.687022900763358
2015,Not reported,55,131,41.98473282442748
2015,Other reported factors,29,131,22.137404580152673
2015,Traffic Control Disregarded,6,131,4.580152671755725
2015,Unsafe Speed,1,131,0.7633587786259542
2016,Alcohol Involvement,7,148,4.72972972972973
2016,Driver Inattention/Distraction,21,148,14.18918918918919
2016,Failure to Yield Right-of-Way,23,148,15.54054054054054
2016,Not reported,64,148,43.24324324324324
2016,Other reported factors,15,148,10.135135135135135
2016,Pedestrian/Bicyclist/Other Pedestrian Error/Confusion,13,148,8.783783783783784
2016,Traffic Control Disregarded,3,148,2.027027027027027
2016,Unsafe Speed,2,148,1.3513513513513513
2017,Alcohol Involvement,3,121,2.479338842975207
2017,Driver Inattention/Distraction,26,121,21.487603305785125
2017,Failure to Yield Right-of-Way,12,121,9.917355371900827
2017,Not reported,54,121,44.62809917355372
2017,Other reported factors,13,121,10.743801652892563
2017,Pedestrian/Bicyclist/Other Pedestrian Error/Confusion,7,121,5.785123966942149
2017,Traffic Control Disregarded,1,121,0.8264462809917356
2017,Unsafe Speed,5,121,4.132231404958677
2018,Alcohol Involvement,2,121,1.6528925619834711
2018,Driver Inattention/Distraction,10,121,8.264462809917354
2018,Failure to Yield Right-of-Way,26,121,21.487603305785125
2018,Not reported,55,121,45.45454545454545
2018,Other reported factors,13,121,10.743801652892563
2018,Pedestrian/Bicyclist/Other Pedestrian Error/Confusion,9,121,7.43801652892562
2018,Traffic Control Disregarded,3,121,2.479338842975207
2018,Unsafe Speed,3,121,2.479338842975207
2019,Alcohol Involvement,4,131,3.053435114503817
2019,Driver Inattention/Distraction,26,131,19.84732824427481
2019,Failure to Yield Right-of-Way,24,131,18.3206106870229
2019,Not reported,54,131,41.221374045801525
2019,Other reported factors,11,131,8.396946564885496
2019,Pedestrian/Bicyclist/Other Pedestrian Error/Confusion,5,131,3.816793893129771
2019,Traffic Control Disregarded,4,131,3.053435114503817
2019,Unsafe Speed,3,131,2.2900763358778624
2020,Alcohol Involvement,3,100,3.0
2020,Driver Inattention/Distraction,14,100,14.0
2020,Failure to Yield Right-of-Way,9,100,9.0
2020,Not reported,40,100,40.0
2020,Other reported factors,14,100,14.0
2020,Pedestrian/Bicyclist/Other Pedestrian Error/Confusion,6,100,6.0
2020,Traffic Control Disregarded,6,100,6.0
2020,Unsafe Speed,8,100,8.0
2021,Alcohol Involvement,4,131,3.053435114503817
... (truncated)

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py
# bash
python3 -c 'import csv,json,pathlib; p=pathlib.Path("out"); o=json.loads((p/"options.json").read_text()); assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; assert all((p/f"option_{i}.png").is_file() and (p/f"values_{i}.csv").is_file() for i in (1,2)); rows=list(csv.DictReader((p/"values_2.csv").open())); assert all(abs(sum(float(r["share_percent"]) for r in rows if r["period"]==period)-100)<1e-8 for period in {r["period"] for r in rows}); print("JSON valid; probabilities sum to 1; charts and values exist; each plotted distribution sums to 100%.")'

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