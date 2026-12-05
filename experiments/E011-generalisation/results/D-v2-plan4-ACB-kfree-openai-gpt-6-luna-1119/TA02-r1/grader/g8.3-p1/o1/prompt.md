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
metric: Annual share (%) of eligible crashes with at least one person injured or killed, where a serious crash means number_of_persons_injured > 0 OR number_of_persons_killed > 0
denominator: Eligible police-reported crash rows in each calendar year and day-type group with both number_of_persons_injured and number_of_persons_killed nonmissing
grouping: Calendar year of crash_date; weekend = Saturday or Sunday; weekday = Monday through Friday; complete calendar years 2013-2025
chart_type: Line chart (annual series by weekend/weekday)
probability: 0.55
WRITTEN ANSWER:
This answers the question only partly: the share of eligible crashes with an injury or death was higher on weekends in 2013-2021, while the weekday share was higher in 2022-2025. This answers only part of “worse”: among police-reported NYC crashes in complete calendar years 2013-2025, defining a serious crash as one with at least one person injured or killed, the annual share of rows with both outcome counts recorded that met that definition was higher on weekends in 2013-2021 and higher on weekdays in 2022-2025. This framing is defensible because it compares the proportion of crashes involving harm within each year and day type, but it describes harm conditional on a reported crash and leaves traffic or person exposure and causes unanswered; weekend means Saturday/Sunday and weekday means Monday-Friday. The check found no missing crash dates or rows on the checked 1900-01-01 and 1970-01-01 date sentinels; partial 2012 (100,545 dated crashes, beginning July 1) and 2026 (36,424, through June 11, including 8,877 with missing death counts) were excluded, as were 42 of 2,132,218 rows in 2013-2025 (about 0.002%) missing either outcome count. The eligible-row denominator fell by 98,569 from 211,486 in 2019 to 112,917 in 2020, so a share change across those years could come from the denominator change and not the outcome, and should be compared with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,day_type,serious_crashes,eligible_crashes,serious_share_pct
2013,Weekday,29739,151903,19.577625195025774
2013,Weekend,10534,51839,20.320608036420456
2014,Weekday,27689,154537,17.91739195144205
2014,Weekend,10015,51509,19.443204100254324
2015,Weekday,28104,163468,17.192355690410356
2015,Weekend,9936,54240,18.31858407079646
2016,Weekday,32657,172670,18.912955348352348
2016,Weekend,11582,57161,20.26206679379297
2017,Weekday,32995,172889,19.084499303021012
2017,Weekend,11679,58099,20.10189504122274
2018,Weekday,33796,174479,19.369666263561804
2018,Weekend,11971,57069,20.976361947817555
2019,Weekday,33492,158660,21.10929030631539
2019,Weekend,11947,52826,22.615757392193238
2020,Weekday,24367,83209,29.284091865062674
2020,Weekend,8994,29708,30.274673488622593
2021,Weekday,28246,80593,35.047708858089415
2021,Weekend,10563,29964,35.25230276331598
2022,Weekday,28884,75183,38.41825944694944
2022,Weekend,10452,28704,36.41304347826087
2023,Weekday,29701,69807,42.54730900912516
2023,Weekend,10771,26800,40.190298507462686
2024,Weekday,29769,66514,44.75599121989356
2024,Weekend,10460,24802,42.17401822433675
2025,Weekday,27649,62350,44.3448275862069
2025,Weekend,9768,23193,42.11615573664468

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
python out/analyze.py
# bash
python out/analyze.py
# bash
git status --short
# bash
python -c 'import csv,json,pathlib; o=json.load(open("out/options.json")); assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; assert len(o["options"])==2; exec("for i in (1,2):\n rows=list(csv.DictReader(open(f\"out/values_{i}.csv\")))\n assert len(rows)==26 and {r[\"year\"] for r in rows}=={str(y) for y in range(2013,2026)}\n assert all(abs(float(r[\"serious_share_pct\"])-100*int(r[\"serious_crashes\"])/int(r[\"eligible_crashes\"]))<1e-9 for r in rows)\n assert pathlib.Path(f\"out/option_{i}.png\").stat().st_size>0\n json.load(open(f\"out/plan_{i}.json\"))\n json.load(open(f\"out/check_{i}.csv\")) if False else None"); print("Validated JSON, probabilities, 26 plotted groups per option, calculated shares, charts, and plans")'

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