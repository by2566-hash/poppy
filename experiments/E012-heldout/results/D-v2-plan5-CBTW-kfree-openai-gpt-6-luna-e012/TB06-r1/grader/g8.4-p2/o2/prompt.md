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

QUESTION ASKED: Where in New York City are crashes rising the fastest?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Ordinary-least-squares linear-trend slope of annual crash-row counts by reported five-digit ZIP code over 2013–2025, in crash rows per year; rank ZIP codes by slope to identify the fastest increase.
denominator: Count of police-reported crash rows in each ZIP-year; no exposure denominator is available.
grouping: Reported five-digit ZIP values other than anomalous 10000; missing values grouped as Unknown and malformed/default values (including 10000) as Invalid ZIP; only geographic ZIP values are ranked, and Unknown/Invalid are not charted.
chart_type: Line chart of annual counts for the five reported ZIP codes with the highest OLS slopes.
probability: 0.55
WRITTEN ANSWER:
Among eligible reported ZIPs, 11430 has the fastest positive fitted trend at about 1.38 additional crash rows per year (16 rows in 2013 and 53 in 2025). At ZIP scale, this compares OLS slopes of annual police-reported crash-row counts in complete years 2013–2025 and ranks reported five-digit ZIP labels, excluding anomalous 10000; ZIP 11430 leads with +1.38 rows per year, from 16 rows in 2013 to 53 in 2025. This is a defensible finer-grained view, although these are small counts and no traffic-exposure denominator is available. The check excludes partial 2012 and 2026 (100,545 and 36,424 rows), retains rows with missing/unusable ZIP in Unknown or Invalid ZIP groups but does not rank or plot them (660,670 rows, or 30.985% of the final-plan population), finds the missing/invalid share rises from 24.923% in 2015 to 38.171% in 2017 (+13.247 percentage points), and finds anomalous 10000 counts shift from 46 in 2024 to 180 in 2025 (644 final-plan rows, grouped as Invalid ZIP); these changes can reflect ZIP recording rather than crashes, while total annual rows also fall by 98,568 from 2019 to 2020, so count changes across those years can come from the denominator shift and not from the outcome and are compared with that caution. This framing leaves street/intersection hotspots and risk per trip unanswered.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
zip_group,year,annual_crash_rows,slope_rows_per_year,slope_rank,location
10112,2013,0,0.14835164835165107,5.0,10112
10112,2014,0,0.14835164835165107,5.0,10112
10112,2015,0,0.14835164835165107,5.0,10112
10112,2016,1,0.14835164835165107,5.0,10112
10112,2017,3,0.14835164835165107,5.0,10112
10112,2018,7,0.14835164835165107,5.0,10112
10112,2019,3,0.14835164835165107,5.0,10112
10112,2020,2,0.14835164835165107,5.0,10112
10112,2021,1,0.14835164835165107,5.0,10112
10112,2022,2,0.14835164835165107,5.0,10112
10112,2023,3,0.14835164835165107,5.0,10112
10112,2024,3,0.14835164835165107,5.0,10112
10112,2025,1,0.14835164835165107,5.0,10112
10120,2013,0,0.2142857142856995,4.0,10120
10120,2014,0,0.2142857142856995,4.0,10120
10120,2015,0,0.2142857142856995,4.0,10120
10120,2016,0,0.2142857142856995,4.0,10120
10120,2017,2,0.2142857142856995,4.0,10120
10120,2018,3,0.2142857142856995,4.0,10120
10120,2019,3,0.2142857142856995,4.0,10120
10120,2020,0,0.2142857142856995,4.0,10120
10120,2021,5,0.2142857142856995,4.0,10120
10120,2022,1,0.2142857142856995,4.0,10120
10120,2023,3,0.2142857142856995,4.0,10120
10120,2024,3,0.2142857142856995,4.0,10120
10120,2025,1,0.2142857142856995,4.0,10120
10278,2013,0,0.3681318681318888,3.0,10278
10278,2014,0,0.3681318681318888,3.0,10278
10278,2015,0,0.3681318681318888,3.0,10278
10278,2016,15,0.3681318681318888,3.0,10278
10278,2017,11,0.3681318681318888,3.0,10278
10278,2018,11,0.3681318681318888,3.0,10278
10278,2019,11,0.3681318681318888,3.0,10278
10278,2020,4,0.3681318681318888,3.0,10278
10278,2021,1,0.3681318681318888,3.0,10278
10278,2022,4,0.3681318681318888,3.0,10278
10278,2023,8,0.3681318681318888,3.0,10278
10278,2024,7,0.3681318681318888,3.0,10278
10278,2025,10,0.3681318681318888,3.0,10278
11359,2013,1,0.4615384615384096,2.0,11359
11359,2014,0,0.4615384615384096,2.0,11359
11359,2015,2,0.4615384615384096,2.0,11359
11359,2016,2,0.4615384615384096,2.0,11359
11359,2017,1,0.4615384615384096,2.0,11359
11359,2018,1,0.4615384615384096,2.0,11359
11359,2019,1,0.4615384615384096,2.0,11359
11359,2020,6,0.4615384615384096,2.0,11359
11359,2021,5,0.4615384615384096,2.0,11359
11359,2022,4,0.4615384615384096,2.0,11359
11359,2023,3,0.4615384615384096,2.0,11359
11359,2024,5,0.4615384615384096,2.0,11359
11359,2025,7,0.4615384615384096,2.0,11359
11430,2013,16,1.3846153846153357,1.0,11430
11430,2014,18,1.3846153846153357,1.0,11430
11430,2015,21,1.3846153846153357,1.0,11430
11430,2016,26,1.3846153846153357,1.0,11430
11430,2017,30,1.3846153846153357,1.0,11430
11430,2018,41,1.3846153846153357,1.0,11430
11430,2019,44,1.3846153846153357,1.0,11430
11430,2020,26,1.3846153846153357,1.0,11430
... (truncated)

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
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
python3 -c 'import json,csv,pathlib; p=pathlib.Path("out"); o=json.loads((p/"options.json").read_text()); assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; assert len(o["options"])==2; assert all((p/f"option_{i}.png").is_file() and (p/f"values_{i}.csv").is_file() and (p/f"check_{i}.csv").is_file() and (p/f"plan_{i}.json").is_file() for i in (1,2)); rows=list(csv.DictReader((p/"values_2.csv").open())); z=max(rows,key=lambda r:float(r["slope_rows_per_year"])); assert z["location"]=="11430"; print("JSON valid; probabilities sum to 1; both plans, checks, charts, and values exist; ZIP leader:",z["location"],z["slope_rows_per_year"])'
# bash
python3 -c 'import json,pathlib; p=pathlib.Path("out"); o=json.loads((p/"options.json").read_text()); plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2)]; assert all(x["status"]=="final" and x.get("plan_changes") for x in plans); assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; print("Final plans and options.json parse successfully; both plans record post-check changes.")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_MISSTREND: If crash counts by borough, ZIP code or mapped location are compared across years, the output says that the share of crashes with no borough or ZIP recorded changes over time (35.2% in 2019, 28.6% in 2024, 19.9% in 2025; 26.9% in October 2024, 18.5% in November 2024), so part of a rise in an area reflects more crashes being located rather than more crashes (all 5 boroughs have more crashes in 2025 than in 2024 while the citywide total falls from 91,316 to 85,546; 124 of 199 ZIP codes with crashes in both years rise).
- tr_TR05: If a borough filter (a per-borough comparison) is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_ZIPMISS: If a ZIP-code grouping is used, the output says that crashes with no ZIP code recorded (31.0% of crashes, 2013–2025) are left out.
- tr_TR15: Claims that crashes in an area rose sharply (e.g. doubled, a large percentage rise) are qualified where the counts are small (42 of the 211 ZIP codes with a crash in 2025 have fewer than 50 crashes that year).
- tr_TR11: The output does not call an area safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no population, traffic volume or road length by area.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_STREETNORM: If street names are compared across years that span 2021, names are normalised (trimmed) first, or the output notes that names are padded with spaces in older records (99.7% of named rows in 2020, 23.4% in 2021, 0.0% in 2022); a comparison that splits one street into padded and unpadded variants fails.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.