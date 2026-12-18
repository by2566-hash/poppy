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
metric: Percentage of group-involved crashes with at least one person injured or killed
denominator: Crash records involving at least one vehicle matching the group with nonmissing total-person injury and death counts; each crash counted once within each group
grouping: SUV-involved versus regular-car-involved crashes; membership is evaluated independently, so a crash involving both groups is included in both
chart_type: bar chart
probability: 0.45
WRITTEN ANSWER:
A reported injury or death occurred in 23.4% of SUV-involved crashes and 22.7% of regular-car-involved crashes with complete outcome counts. For NYC police-reported crashes dated 2012-07-01 through 2026-06-11, SUV involvement means any of the five vehicle labels matches SUV or SPORT UTILITY, and regular-car involvement means any label matches PASSENGER VEHICLE, SEDAN, COUPE, HATCHBACK, CAR, or 2 DR/4 DR; the share with at least one person injured or killed was 23.4% (237,080 / 1,012,958 complete-outcome crashes) for SUV-involved crashes and 22.7% (338,730 / 1,495,205) for regular-car-involved crashes. This is a defensible comparison of how often group-involved crashes have any recorded casualty, counting each crash once per applicable group and allowing group overlap; it does not estimate per-mile or per-vehicle danger or assign a crash outcome to one vehicle. The file covers only July-December 2012 and January-June 2026 at its boundaries, and those partial years are retained in the pooled comparison; 7,503 of the 2,056,249 union-population crashes have at least one missing required count and are excluded (3,218 SUV-group and 5,286 car-group records, with overlap), including 14 with a missing injury count and 7,499 with a missing death count. Vehicle labels also have substantial NULL/default or unclassified entries within the union population (for example, 366,903 NULLs in vehicle_type_code2 and 1,900,357, 2,020,204, and 2,046,293 NULLs in codes 3-5); these slots are not separately filtered, and a crash qualifies only if at least one slot has a recognized group label.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
group,crashes_with_injury_or_death,crashes_with_complete_injury_and_death_counts,percent_crashes_with_injury_or_death
SUV-involved,237080,1012958,23.40472162
Regular-car-involved,338730,1495205,22.65441862

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/analyze.py
# bash
python out/data_check.py
# bash
python -c 'import json, pathlib, pandas as pd; out=pathlib.Path("out"); opts=json.loads((out/"options.json").read_text()); plans=[json.loads((out/f"plan_{i}.json").read_text()) for i in (1,2)]; assert abs(sum(x["probability"] for x in opts["options"])-1)<1e-9; assert all(p["stage"]=="final plan" and p["limitations"] and p["data_check"] for p in plans); v1=pd.read_csv(out/"values_1.csv"); v2=pd.read_csv(out/"values_2.csv"); assert list(v1["group"])==["SUV-involved","Regular-car-involved"]; assert list(v2["group"])==["SUV-involved","Regular-car-involved"]; assert all((out/f"option_{i}.png").exists() for i in (1,2)); assert all((out/f"check_{i}.csv").exists() for i in (1,2)); print("JSON, plans, values, checks, charts, and probability sum verified")'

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