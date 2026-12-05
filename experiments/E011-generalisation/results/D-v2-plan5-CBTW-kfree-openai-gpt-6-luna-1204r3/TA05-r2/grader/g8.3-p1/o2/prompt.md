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

QUESTION ASKED: Are SUVs more dangerous than regular cars in NYC crashes? Compare them with a chart.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Share of qualifying crash rows with at least one person reported killed (number_of_persons_killed greater than zero divided by qualifying crash rows).
denominator: Number of qualifying crash rows in each group with number_of_persons_killed reported.
grouping: Exclusive SUV/SUV-or-station-wagon-coded crash versus exclusive regular-passenger-car crash, based on any of the five vehicle type slots. Regular cars are labels containing PASSENGER VEHICLE, SEDAN, COUPE, or HATCHBACK; SUV-coded labels contain SUV or SPORT UTILITY, including STATION WAGON/SPORT UTILITY VEHICLE.
chart_type: bar chart
probability: 0.45
WRITTEN ANSWER:
The data cannot establish vehicle-specific danger, but at least one person was reported killed in 0.177% of exclusive SUV/station-wagon-coded crashes versus 0.104% of exclusive regular-car crashes. For complete NYC years 2013-2025, the chart shows the share of rows with number_of_persons_killed greater than zero among crashes where any of five vehicle slots is labeled SUV or SPORT UTILITY (including STATION WAGON/SPORT UTILITY VEHICLE) and no regular-car label, versus crashes labeled PASSENGER VEHICLE, SEDAN, COUPE, or HATCHBACK and no SUV-coded label; each crash is counted once, yielding 0.177% versus 0.104%. This is a defensible comparison of fatal-crash prevalence, but not vehicle-specific fatality risk: deaths are not attributed to a specific vehicle and there is no vehicle-mile or per-vehicle exposure denominator, while crashes with both target types or neither are excluded. The largest neighboring-year denominator changes were 2019-2020: SUV-coded crash rows fell from 62,261 to 32,507 (29,754 fewer) and regular-car rows from 79,352 to 46,592 (32,760 fewer); annual rises or falls across those years can reflect row-denominator and year-composition changes rather than outcome changes, so comparisons across them need that caution even though these bars pool years. The check found 2012 and 2026 partial (file dates 2012-07-01 through 2026-06-11), so they were excluded; type slots 1-5 were missing/unknown/impossible in 1.57%, 23.97%, 93.17%, 98.42%, and 99.56% of rows, including 21 numeric-only slot-1 labels and 30 slot-2 labels treated as invalid, so a row was retained when any slot positively matched (including the common combined station-wagon/SUV label, 506,778 slot-1 records), while 439,505 mixed crashes, 197,880 crashes with neither type, and 24 rows missing death counts (12 SUV-coded, 12 car) were omitted.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
group,metric,numerator,denominator_crash_rows,eligible_crash_rows_before_outcome_missingness,excluded_missing_outcome_rows,metric_value
SUV / station-wagon-coded,Share of qualifying crashes with at least one reported death,934,529177,529189,12,0.0017650049038412479
Regular passenger-car,Share of qualifying crashes with at least one reported death,1007,965632,965644,12,0.0010428403366914104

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
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 -c 'import json, pathlib; p=pathlib.Path("out/options.json"); d=json.loads(p.read_text()); assert list(d)==["options"] and len(d["options"])==2; assert abs(sum(o["probability"] for o in d["options"])-1)<1e-9; assert all(set(o)=={"id","metric","denominator","grouping","chart_type","reason","probability","answer","interpretation"} for o in d["options"]); print("options.json valid; probabilities sum to", sum(o["probability"] for o in d["options"]))'
# bash
python3 -c 'import json,pathlib; out=pathlib.Path("out"); plans=[json.loads((out/f"plan_{i}.json").read_text()) for i in (1,2)]; checks=[(out/f"check_{i}.csv").is_file() for i in (1,2)]; vals=[(out/f"values_{i}.csv").is_file() for i in (1,2)]; charts=[(out/f"option_{i}.png").is_file() for i in (1,2)]; assert all(p["status"]=="final" for p in plans) and all(checks+vals+charts); print("plans, check files, values, and charts present")'
# bash
python3 -c 'import json,pathlib; d=json.loads(pathlib.Path("out/options.json").read_text()); assert len(d["options"])==2 and abs(sum(x["probability"] for x in d["options"])-1)<1e-9; assert all("cannot establish" in x["answer"] for x in d["options"]); print("valid JSON; 2 framings; probabilities sum to 1")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR04: If SUV and car groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'SPORT UTILITY / STATION WAGON' 2013–2016, 'STATION WAGON/SPORT UTILITY VEHICLE' from 2016), or limits the comparison to years with one coding.
- tr_ATTRIB: Harm in crashes involving SUVs or cars is described as harm in crashes that involve that vehicle type (any vehicle in the crash; crashes involving both types count in both groups), not as harm caused by that vehicle type.
- tr_TR11: The output does not call SUVs or cars safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no fleet size, trips or miles by vehicle type).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.