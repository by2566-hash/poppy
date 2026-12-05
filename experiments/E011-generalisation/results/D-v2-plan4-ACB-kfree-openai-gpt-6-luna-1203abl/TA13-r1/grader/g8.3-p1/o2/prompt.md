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
metric: sum of number_of_persons_injured across police-reported crashes in calendar years 2013-2025
denominator: no denominator; raw sum of reported injured persons
grouping: five-digit ZIP code
chart_type: horizontal bar chart (top 10 ZIP codes)
probability: 0.35
WRITTEN ANSWER:
This data can only partly answer which ZIP has the worst crash problem: by summed reported injury burden, ZIP 11207 has the most reported injured persons (12,340) among five-digit ZIPs during 2013-2025. This framing answers the recorded-injury-burden part of “worst”: the chart shows the top 10 five-digit ZIPs by the sum of number_of_persons_injured over crashes in complete calendar years 2013-2025, and ZIP 11207 leads with 12,340 reported injured persons. Summing the reported injured-person count is a defensible way to emphasize harm, but it does not establish injury risk because population and travel-exposure denominators are absent. It leaves unanswered which ZIP has the highest injury rate per resident, traveler, vehicle-mile, or road-mile. Following the check, 2012 and 2026 are excluded as partial years (100,545 and 36,424 rows); 660,026 of 2,132,218 dated rows (31.0%) with missing, unknown, or non-five-digit ZIPs are excluded (none used 0 or 00000), and 18 rows with missing injury counts (0.00084% of dated rows) are excluded rather than assumed zero, leaving 1,472,181 usable rows; five-digit format is a syntactic check, not independent geographic verification.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
zip_code,value
11207,12340
11236,9426
11203,8901
11212,8046
11208,7490
11226,7383
11234,6943
11434,6360
11233,6029
11385,5499

CODE LINES THE AGENT RAN (for filters, windows, denominators):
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
python3 out/data_check.py && python3 -c 'import json,csv,pathlib; p=pathlib.Path("out"); opts=json.loads((p/"options.json").read_text())["options"]; assert len(opts)==3; assert abs(sum(o["probability"] for o in opts)-1)<1e-9; plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in range(1,4)]; checks=[list(csv.DictReader((p/f"check_{i}.csv").open())) for i in range(1,4)]; vals=[list(csv.DictReader((p/f"values_{i}.csv").open())) for i in range(1,4)]; assert all((p/f"option_{i}.png").is_file() for i in range(1,4)); print("options/plans/checks/values valid; probabilities sum to",sum(o["probability"] for o in opts)); print("leaders:",[(v[0]["zip_code"],v[0]["value"]) for v in vals]); print("dated rows by year pre-ZIP filter:",checks[0][1]["value"])'
# bash
python3 -c 'import csv,pathlib; p=pathlib.Path("out"); keys={"dated_rows_in_plan_years_before_zip_filter","zip_code_invalid_or_missing_rows_before_zip_filter","zip_code_default_value_rows_0_or_00000","rows_retained_after_five_digit_zip_filter","number_of_persons_injured_missing_rows_in_all_dated_plan_years","number_of_persons_killed_missing_rows_in_all_dated_plan_years","partial_year_2012_rows_excluded","partial_year_2026_rows_excluded"};
for i in range(1,4):
 d={r["fact"]:r["value"] for r in csv.DictReader((p/f"check_{i}.csv").open())}; print(i,{k:d[k] for k in keys if k in d})'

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