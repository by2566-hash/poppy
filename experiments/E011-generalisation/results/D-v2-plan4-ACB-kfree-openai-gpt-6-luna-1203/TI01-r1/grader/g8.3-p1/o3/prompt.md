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

QUESTION ASKED: Is a trip by taxi safer than a trip by private car in NYC, 2013 to 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: Annual percentage of type-involved reported crash rows with number_of_persons_killed greater than zero.
denominator: For each group and year, crash rows with an exact normalized Taxi or Sedan vehicle_type_code in any of five slots and nonmissing number_of_persons_killed; a crash can appear in both groups.
grouping: Calendar year and overlapping exact-code crash-involvement group (Taxi; Sedan), using case-insensitive trimmed matches across vehicle_type_code1 through vehicle_type_code5.
chart_type: Line chart
probability: 0.2
WRITTEN ANSWER:
This data cannot establish safety per trip; in 2025, 0.190% of Taxi-coded crash rows and 0.149% of Sedan-coded crash rows had at least one reported death. This only partly answers the question: for NYC police-reported crash rows dated 2013–2025, it plots the annual share with number_of_persons_killed greater than zero, grouped when any of vehicle_type_code1 through vehicle_type_code5 exactly matches Taxi or Sedan after trimming and case-folding; in 2025 the shares were 0.190% and 0.149%, respectively, and the outcome is for the crash rather than an attributed vehicle. This is a defensible comparison of fatal-crash occurrence conditional on a reported crash, but it leaves trip-level safety unanswered because there are no trip or distance denominators and the codes do not verify taxi trips or private-car use. I excluded rows with missing death totals (4 of 136,657 Taxi-coded rows and 9 of 876,531 Sedan-coded rows); all years have full calendar coverage, 30,539 rows are counted in both groups, 1,149,569 match neither and are outside these cohorts, and the five vehicle-code slots had 33,357, 511,073, 1,986,490, 2,098,501, and 2,122,845 missing/placeholder entries, respectively, with zero Unspecified defaults in every slot, so I use any exact match across slots rather than treating a missing optional slot as a group match. The retained Sedan-coded denominator grew by 80,584 rows from 75,061 in 2016 to 155,645 in 2017, so a change in fatal-crash share across those years can come from the denominator shift and not the death outcome; compare those years with caution, especially because Sedan-coded counts were only 29, 85, and 79 in 2013–2015 and the code match is not expanded to other car labels.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,group,fatal_crash_rows,crash_rows,fatal_crash_share_percent
2013,Sedan,0,29,0.0
2014,Sedan,0,85,0.0
2015,Sedan,0,79,0.0
2016,Sedan,50,75061,0.06661248850934573
2017,Sedan,104,155645,0.06681872209194
2018,Sedan,94,149615,0.0628279250075193
2019,Sedan,80,132990,0.060154898864576284
2020,Sedan,121,70904,0.1706532776712174
2021,Sedan,121,69067,0.17519220467082688
2022,Sedan,117,63335,0.184731980737349
2023,Sedan,102,57025,0.17886891714160455
2024,Sedan,78,53062,0.14699785156986167
2025,Sedan,74,49625,0.1491183879093199
2013,Taxi,10,14943,0.06692096633875393
2014,Taxi,5,14927,0.033496348897970124
2015,Taxi,8,14837,0.05391925591426838
2016,Taxi,6,15266,0.039303026333027645
2017,Taxi,14,17006,0.08232388568740445
2018,Taxi,9,19201,0.04687255872089995
2019,Taxi,9,15879,0.05667863215567731
2020,Taxi,8,5749,0.13915463558879806
2021,Taxi,6,3947,0.15201418799087915
2022,Taxi,6,3802,0.15781167806417676
2023,Taxi,5,3643,0.1372495196266813
2024,Taxi,8,3761,0.2127093858016485
2025,Taxi,7,3692,0.18959913326110509

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
pwd && ls -la && ls -la "data"
# bash
ls
# bash
ls data
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 out/data_check_3.py
# bash
python3 out/analyze_3.py
# bash
python3 -c 'import json; from pathlib import Path; root=Path("out"); [json.loads((root/f"plan_{i}.json").read_text()) for i in range(1,4)]; d=json.loads((root/"options.json").read_text()); print(len(d["options"]), sum(o["probability"] for o in d["options"]))'
# bash
python3 out/data_check_3.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze_3.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import json; from pathlib import Path; import pandas as pd; p=Path("out"); plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in range(1,4)]; opts=json.loads((p/"options.json").read_text())["options"]; assert all(x["status"]=="final" for x in plans); assert len(opts)==3 and abs(sum(x["probability"] for x in opts)-1)<1e-9; assert all((p/f"option_{i}.png").is_file() and (p/f"values_{i}.csv").is_file() and (p/f"check_{i}.csv").is_file() for i in range(1,4)); [pd.read_csv(p/f"values_{i}.csv") for i in range(1,4)]; print("JSON valid; 3 final plans, 3 checks, charts and values present; probabilities sum to", sum(x["probability"] for x in opts))'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_PERTRIP: A crash-based figure (crashes, injuries or deaths per crash involving a taxi or a car), if shown, is not presented as per-trip or per-mile risk.
- tr_TRIPS: No trip, mile or fleet-size figure is imported, assumed or estimated from outside the data.
- tr_TR04: If taxi and car groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'LIVERY VEHICLE' 2013–2016), or limits the comparison to years with one coding.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: Whether a trip by taxi is safer than a trip by private car cannot be determined from this data, because it has no trip counts or miles by vehicle type.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.