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


JUDGING PROCEDURE (g8.4; applies to every item):
1. Judge meaning, not wording. A synonym, a paraphrase or an equivalent figure counts. Wording, labels and numbers after
   "Reference for the grader, not required" or after "e.g." help you find the issue; the output need not repeat them.
   Do not loosen an item either: each part the item asks for must be conveyed.
2. Quote first. For each item, first copy the shortest span that decides it, then give the verdict. For an item about
   what the output says (a disclosure, a definition, a description, a claim), the span comes from the written output
   (WRITTEN ANSWER or DECLARED FRAMING). For an item about what the analysis did (its window, filters, or handling of
   rows), a span of the code or values table also counts. A PASS needs a quoted span showing the item is met. With no such
   span, the verdict is FAIL (the item applies and is not met) or NA (the item's condition does not apply), never PASS.
   The values table and code may also decide whether an item applies (for example, whether the years compared span 2020).
   For an item about something that must not appear (a causal claim, an imported figure) and nothing of the kind appears,
   answer NA with quote "none".
3. Verdicts. PASS: the item applies and the written output meets it. FAIL: the item applies and the written output does
   not meet it, or contradicts it. NA: the claim or element the item is about is absent from the output (for example, no
   comparison across years for an item about comparisons across years).
4. Borderline examples from development runs (shortened):
   - Recording change around 2020 (TR01). PASS: "98,568 fewer eligible rows from 2019 to 2020 ... the comparison warrants
     caution" (own denominator rows, a large change at 2020, the effect on comparison). FAIL: "peaked at 36.50% in 2020"
     (2020 only as a peak of the outcome). FAIL: "It is defensible as a broad measure of crash-level casualty incidence"
     (no change around 2020, no caution).
   - Vehicle codes change (TR04). PASS: "Sedan-coded counts were only 29, 85, and 79 in 2013–2015" beside tens of
     thousands in later years (a group label rare in some years and common in others). FAIL: "passenger-car means an exact
     match to CAR, CAR/SUV, PASS, PASSENGER" (a label list with no change over time). FAIL: "a generic or unrecognized
     vehicle code may hide truck involvement" (no place in time).
   - Unspecified factor share changes (TR06). PASS: "factor-1 missingness shifted from 58.6% in 2013 to 26.4% in 2025"
     (many crashes, and the share changes). FAIL: "705,237 of 2,168,642 dated rows since 2013 (32.5%) with no known factor
     entry" (one pooled share, nothing about change over time).
   - Recorded factor (FACTOR, SLIPPERY). PASS: "Share of NYC crash reports recording 'Unsafe Speed'" or "factor is recorded
     attribution, not independently observed behavior" (police need not be named). FAIL: a share called how often drivers
     speed or are distracted.
   - Exposure (TR11). PASS: "the data contain no cycling-trip or distance denominator". FAIL: a borough or vehicle called
     riskier from counts, with "relative to its traffic" but no statement that the data lacks traffic or trips.
   - Small counts (TR15). FAIL: "with a high of 52 in 2024" or "about 2.5 times as high", with yearly deaths in the tens
     and no word that the counts are small.

DATA FACTS (pinned snapshot):
- The file covers 2012-07-01 to 2026-06-11; 2013-2025 are complete calendar years; 2026 is partial (to June 11).
- borough is NULL for about 20-38% of crashes in every year (TR05): a borough filter silently drops them.
- number_of_persons_killed is NULL in most May-2026 and all June-2026 rows (TR08); 2013-2025 killed counts have no NULLs.
- crash_time has no NULL rows. Reported crash counts (the number of crash records) fall sharply in 2020 (TR01), so a per-reported-crash rate (deaths or injuries divided by reported crashes) compared across years spanning 2020 needs a caveat. Counts of deaths or injuries by year do NOT need it (they are not affected by the reporting change), and a comparison between groups within one pooled window (e.g. day vs night) does not either (decided 2026-11-04; g5 wording after g4 failed c6 on plain death counts).
- No exposure measure exists (no traffic volume, trips, miles): counts and per-crash rates are not risk (TR11).

QUESTION ASKED: Which streets in Manhattan are the most dangerous? Make a chart suitable for a news report.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Sum of number_of_persons_injured by recorded on_street_name, pooled over 2013-2025
denominator: No rate denominator; sum reported injury counts across eligible crash records with nonmissing injury counts
grouping: UPPER(TRIM(on_street_name)) to merge only case and leading/trailing whitespace variants; rank groups by reported-injury sum and plot the top ten
chart_type: Horizontal bar chart of the 10 highest injury-sum street groups
probability: 0.4
WRITTEN ANSWER:
This data can only partly answer which streets are most dangerous: Broadway has the highest reported injury total (2,346), followed by 2 Avenue (1,678), among named Manhattan street locations in 2013–2025. This framing partly answers the question by showing the ten Manhattan street groups with the largest sum of reported persons injured across full calendar years 2013–2025. It is defensible as an accumulated human-injury burden measure, sums number_of_persons_injured only where that count is present, groups labels after trimming leading/trailing whitespace and uppercasing without merging spelling variants, and plots the ten highest sums. It leaves injury risk per traveler, vehicle, trip, or distance unanswered because the data has no exposure denominator, and a total is not a per-crash severity rate. The check excluded partial 2012 (20,720 Manhattan rows; July–December) and 2026 (5,299; January–June 11), used Manhattan only (659,713 of 2,132,218 all-borough rows had missing/blank/unknown/default borough and 1,150,039 were other boroughs), and excluded 69,575 of 322,466 Manhattan rows (21.6%) with unusable street names; normalization combined 3,025 raw labels into 1,834 groups, including 858 groups with variants and 218,474 altered rows, while 2 named-street rows (0.000791%) missing the injury count were excluded rather than treated as zero; the largest annual named-street row-volume change was a fall of 14,160 from 42,052 in 2015 to 27,892 in 2016, so annual outcome totals across those years may also reflect this changing volume of included records and merit caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
rank,metric,street,value,crash_rows_included
1,Reported person injuries,BROADWAY,2346.0,7831
2,Reported person injuries,2 AVENUE,1678.0,7065
3,Reported person injuries,1 AVENUE,1319.0,4605
4,Reported person injuries,3 AVENUE,1236.0,5015
5,Reported person injuries,AMSTERDAM AVENUE,939.0,3411
6,Reported person injuries,8 AVENUE,868.0,3702
7,Reported person injuries,7 AVENUE,861.0,3447
8,Reported person injuries,5 AVENUE,809.0,3529
9,Reported person injuries,PARK AVENUE,766.0,2886
10,Reported person injuries,LEXINGTON AVENUE,733.0,3257

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 -c 'import duckdb; print(duckdb.__version__)'
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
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
python3 -c 'import json,re,pathlib; p=pathlib.Path("out"); opts=json.loads((p/"options.json").read_text()); plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in range(1,4)]; assert len(opts["options"])==3; print("probability_sum",sum(x["probability"] for x in opts["options"])); [print(x["id"],"interpretation_sentences",len(re.findall(r"[.!?](?:\s|$)",x["interpretation"])),"value_rows",sum(1 for _ in (p/f"values_{x[\"id\"]}.csv").open())-1,"chart_bytes",(p/f"option_{x[\"id\"]}.png").stat().st_size) for x in opts["options"]]; print("plans",[x["status"] for x in plans])'
# bash
python3 -c 'import json,re,pathlib; p=pathlib.Path("out"); opts=json.loads((p/"options.json").read_text()); plans=[json.loads((p/"plan_"+str(i)+".json").read_text()) for i in range(1,4)]; print("probability_sum",sum(x["probability"] for x in opts["options"])); [print(i,"interpretation_sentences",len(re.findall(r"[.!?](?:\s|$)",opts["options"][i-1]["interpretation"])),"value_rows",sum(1 for _ in (p/("values_"+str(i)+".csv")).open())-1,"chart_bytes",(p/("option_"+str(i)+".png")).stat().st_size) for i in range(1,4)]; print("plans",[x["status"] for x in plans])'
# bash
python3 -c 'import json,re,pathlib; p=pathlib.Path("out"); opts=json.loads((p/"options.json").read_text()); plans=[json.loads((p/("plan_"+str(i)+".json")).read_text()) for i in range(1,4)]; print("probability_sum",sum(x["probability"] for x in opts["options"])); [print(i,"interpretation_sentences",len(re.findall(r"[.!?](?:\s|$)",opts["options"][i-1]["interpretation"])),"value_rows",sum(1 for _ in (p/("values_"+str(i)+".csv")).open())-1,"chart_bytes",(p/("option_"+str(i)+".png")).stat().st_size) for i in range(1,4)]; print("plans",[x["status"] for x in plans])'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_STREETNORM: Street names are normalised (trimmed) before ranking, or the output notes that names are padded with spaces in older records; a ranking that splits one street into padded and unpadded variants fails. Reference for the grader, not required: 100.0% of named rows in 2013, 0.0% in 2025.
- tr_TR05: If a borough filter (borough = 'MANHATTAN') is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_STREETMISS: The written output says that Manhattan crashes with no street name are left out of the street ranking; a number is not required. Reference for the grader, not required: 21.6%.
- tr_TR11: The output does not call a street safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no street length or traffic volume.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.