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

QUESTION ASKED: Are weekends worse than weekdays for serious crashes in NYC?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Mean number of people reported injured or killed in crashes per calendar day
denominator: Calendar days in 2013-2025 inclusive, separately grouped as weekend days (Saturday and Sunday) or weekdays (Monday through Friday)
grouping: Weekend (Saturday or Sunday) versus weekday (Monday through Friday), derived from crash_date
chart_type: bar chart
probability: 0.3
WRITTEN ANSWER:
This data can answer only partly: reported people injured plus killed averaged 151.18 per weekday and 146.64 per weekend day in 2013-2025. This only partly answers whether weekends are worse: the chart compares the mean daily number of people reported injured plus killed in NYC police-reported crashes, with 151.18 on weekdays and 146.64 on weekend days during 2013-2025. The metric sums both reported person counts across crashes and divides by calendar days (weekends are Saturday-Sunday; weekdays are Monday-Friday), making it a defensible measure of reported human-harm burden while allowing multiple people per crash. It leaves unanswered injury severity and risk per trip or vehicle-mile because those measures and traffic exposure are unavailable. The check found 2012 and 2026 had partial observed coverage (100,545 and 36,424 rows, respectively), so I excluded those boundary years; it also found 42 of 2,132,218 retained-year rows with one or both counts missing (18 missing injured, 36 missing killed, overlapping), which I excluded rather than impute.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
day_type,reported_injured_people,reported_killed_people,calendar_days,reported_injured_or_killed_people,mean_reported_injured_or_killed_people_per_calendar_day
Weekday,510486,2331,3392,512817,151.1842570754717
Weekend,197761,1081,1356,198842,146.6386430678466

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
ls data
# bash
ls out
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import json, pathlib; p=pathlib.Path("out"); plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2)]; options=json.loads((p/"options.json").read_text()); assert len(options["options"])==2; assert abs(sum(o["probability"] for o in options["options"])-1)<1e-9; print("JSON valid; option probabilities sum to 1.0")'
# bash
python3 out/data_check_3.py
# bash
python3 out/analyze_3.py
# bash
python3 -c 'import csv,json,pathlib; p=pathlib.Path("out"); opts=json.loads((p/"options.json").read_text())["options"]; assert len(opts)==3 and [o["id"] for o in opts]==[1,2,3]; assert abs(sum(o["probability"] for o in opts)-1)<1e-9; required={"id","metric","denominator","grouping","chart_type","reason","probability","answer","interpretation"}; assert all(set(o)==required for o in opts); [json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2,3)]; [list(csv.DictReader((p/f"values_{i}.csv").open())) for i in (1,2,3)]; assert all((p/f"option_{i}.png").is_file() for i in (1,2,3)); print("All plans and options parse; 3 values files and charts exist; probabilities sum to 1.0")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_SERIOUSDEF: The definition of 'serious' crashes is stated (e.g. crashes with at least one death; crashes with at least one injury or death; people killed or injured. The file has no injury-severity field, so a claim about serious injuries as such fails).
- tr_PERDAY: If weekend and weekday totals are compared, totals are normalised per day (or per crash), or the unequal number of days is stated.
- tr_TR11: The output does not call weekends safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic volume by day).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.