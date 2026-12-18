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
metric: Mean reported people injured per eligible crash (sum of number_of_persons_injured divided by eligible crash rows).
denominator: For each group, crash rows with that vehicle type reported and a nonmissing number_of_persons_injured; crashes reporting both types are in both group denominators.
grouping: Two presence-based crash groups: SUV-reported and regular-car-reported; a crash reporting both types is counted once in each group.
chart_type: Two-category bar chart
probability: 0.35
WRITTEN ANSWER:
SUV-reported crashes averaged 0.337 injured people per crash versus 0.368 for regular-car-reported crashes, a difference of about 0.030 injured people per crash. This compares NYC police-reported crashes dated 2012-07-01 through 2026-06-11: SUV-reported means one of the five vehicle codes contains SUV or SPORT UTILITY or equals SUBN, while regular-car-reported means a code contains SEDAN, COUPE, or HATCHBACK or equals 2 DR, 2DR, 4 DR, or 4DR; crashes reporting both types appear in both groups. The metric is the sum of reported injured people divided by crash rows with a nonmissing injury count, and the chart shows a lower mean for SUV-reported crashes (0.337, n=1,016,490) than regular-car-reported crashes (0.368, n=954,180). The check found 1,646,158 of 2,269,187 dated rows had a recognized type and excluded the 623,029 with none; 324,527 both-type rows are counted in each group, while missing/unknown/default entries in vehicle_type_code1-5 (37,246; 545,874; 2,114,667; 2,233,541; 2,259,294) are ignored slot-by-slot if another slot identifies a target. Fourteen eligible rows lacked an injured-person count and were excluded; 2012 and 2026 are partial years, both retained, and absent vehicle-specific attribution and travel exposure mean this compares crash-level injury burden rather than inherent vehicle risk.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
group,numerator,denominator,metric_value
SUV-reported,342945,1016490,0.3373815778
Regular-car-reported,350704,954180,0.3675449077

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python -c 'import duckdb; p="./data/crashes.parquet"; cols=", ".join(f"vehicle_type_code{i}" for i in range(1,6)); print(duckdb.query(f"SELECT {cols} FROM read_parquet(\"{p}\")").df().stack().fillna("<NULL>").value_counts().to_string())'
# bash
python -c 'import duckdb; q="SELECT upper(trim(x)) AS code, count(*) AS n FROM read_parquet(\"./data/crashes.parquet\"), unnest([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) t(x) WHERE x IS NOT NULL AND regexp_matches(upper(trim(x)), \"SUV|SPORT|STATION|WAGON|SUBN|SEDAN|COUPE|HATCH|PASSENGER|CAR\") GROUP BY 1 ORDER BY n DESC"; print(duckdb.query(q).df().to_string(index=False))'
# bash
python ./out/data_check.py
# bash
python ./out/data_check.py
# bash
python ./out/data_check.py
# bash
python ./out/data_check.py
# bash
python ./out/data_check.py
# bash
python ./out/analyze.py
# bash
python ./out/data_check.py
# bash
python -c 'import json, pathlib; base=pathlib.Path("out"); options=json.loads((base/"options.json").read_text()); plans=[json.loads((base/f"plan_{i}.json").read_text()) for i in (1,2,3)]; assert len(options["options"])==3; assert abs(sum(o["probability"] for o in options["options"])-1)<1e-9; assert all((base/f"option_{i}.png").exists() and (base/f"values_{i}.csv").exists() and (base/f"check_{i}.csv").exists() for i in (1,2,3)); print("JSON valid; 3 options; probabilities sum to", sum(o["probability"] for o in options["options"])); print("Plans and chart/data/check artifacts present")'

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