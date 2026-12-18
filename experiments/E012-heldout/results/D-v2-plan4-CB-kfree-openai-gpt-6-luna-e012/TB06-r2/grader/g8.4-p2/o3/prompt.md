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
metric: Ordinary least-squares slope of annual crash-row counts from 2013 through 2025, expressed as crashes per year; rank valid ZIP codes by descending slope.
denominator: None; the plotted metric is the annual count of crash records, not a rate.
grouping: Five-digit NYC ZIP code within standard NYC ZIP ranges, with NULL/blank/unknown, impossible, and out-of-range values assigned to Unknown/invalid; Unknown/invalid is retained in the values data but excluded from the geographic chart ranking.
chart_type: Horizontal bar chart of the 15 valid NYC ZIP codes with the highest OLS slopes (crash records per year).
probability: 0.3
WRITTEN ANSWER:
Among valid NYC ZIP codes, 11430 had the highest 2013–2025 trend slope, about 1.38 additional crash rows per year. This framing answers the finer-grained part of where by defining fastest as the OLS slope of annual crash-row counts for valid NYC ZIP codes from 2013–2025; ZIP 11430 ranked highest at +1.38 crash rows per year. ZIP codes are a defensible geographic proxy available in this data, but they are not neighborhood boundaries and the chart cannot establish exposure-adjusted risk or causes. The check excludes 136,969 partial-year rows and retains 661,800 of 2,132,218 complete-year rows (31.1%) without a valid NYC ZIP as Unknown/invalid, including 644 rows coded 10000 and 1,130 other out-of-range values. Total file rows fell by 98,568 from 2019 to 2020, so changes in yearly counts may reflect changing row volume rather than underlying crashes; comparisons across those years require caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
geography,slope_crashes_per_year,crashes_2013,crashes_2014,crashes_2015,crashes_2016,crashes_2017,crashes_2018,crashes_2019,crashes_2020,crashes_2021,crashes_2022,crashes_2023,crashes_2024,crashes_2025,is_named_location
11430,1.384615,16,18,21,26,30,41,44,26,41,24,17,27,53,True
11359,0.461538,1,0,2,2,1,1,1,6,5,4,3,5,7,True
10278,0.368132,0,0,0,15,11,11,11,4,1,4,8,7,10,True
10120,0.214286,0,0,0,0,2,3,3,0,5,1,3,3,1,True
10112,0.148352,0,0,0,1,3,7,3,2,1,2,3,3,1,True
10041,0.142857,0,0,0,0,4,5,5,2,0,1,0,2,4,True
11251,0.137363,0,0,0,1,0,0,0,1,0,0,1,1,3,True
10115,0.115385,0,0,0,5,0,0,1,0,2,0,2,0,4,True
10045,0.082418,0,0,0,0,3,1,0,1,1,1,1,0,2,True
10055,0.071429,0,0,0,0,0,0,1,0,0,1,1,0,1,True
10168,0.060440,0,0,1,27,25,29,26,3,6,9,8,7,11,True
10179,0.060440,0,0,0,0,0,1,1,0,0,2,0,0,1,True
10103,0.054945,0,0,0,1,1,2,2,2,1,1,1,0,1,True
10105,0.038462,0,0,0,6,7,0,7,2,1,1,1,2,3,True
10044,0.038462,0,0,0,0,0,0,0,0,1,0,0,1,0,True
10171,0.032967,0,0,0,0,2,1,2,0,0,0,0,1,1,True
10176,0.032967,0,0,0,0,0,1,0,0,0,1,1,0,0,True
10279,0.027473,0,0,0,2,3,1,4,0,1,0,1,0,2,True
10154,0.027473,0,0,0,0,1,4,4,0,1,1,0,0,1,True
10170,0.027473,0,0,0,1,3,3,2,0,0,0,3,1,0,True
10173,0.027473,0,0,0,1,1,0,1,0,0,0,0,2,0,True
10122,0.027473,0,0,0,0,0,1,1,0,1,0,1,0,0,True
11371,0.021978,0,0,0,0,0,0,0,0,0,0,1,0,0,True
10162,0.021978,0,0,0,0,0,0,0,0,0,0,1,0,0,True
10158,0.016484,0,0,0,0,0,2,0,0,1,1,0,0,0,True
10107,0.010989,0,0,0,1,1,1,1,0,1,0,0,0,1,True
10271,0.005495,0,0,0,1,4,4,3,1,1,3,1,0,0,True
10177,0.000000,0,0,0,0,2,3,5,0,1,0,0,1,0,True
10153,-0.005495,0,1,0,4,4,3,5,1,0,1,3,1,1,True
10152,-0.005495,0,0,0,0,3,0,1,0,0,0,0,1,0,True
10178,-0.010989,0,0,0,3,4,2,1,0,0,0,0,1,2,True
10167,-0.010989,0,0,0,1,1,0,3,1,1,0,0,0,0,True
11241,-0.010989,0,0,0,0,1,0,0,0,0,0,0,0,0,True
10106,-0.016484,0,0,0,1,1,2,1,0,0,0,1,0,0,True
10166,-0.016484,0,0,0,1,0,0,0,0,0,0,0,0,0,True
11242,-0.027473,0,0,0,1,1,0,0,0,0,0,0,0,0,True
10155,-0.032967,0,0,0,3,2,6,1,0,1,1,2,0,0,True
10174,-0.054945,0,0,0,3,3,2,0,0,0,1,1,0,0,True
10151,-0.054945,0,0,0,2,2,0,1,0,0,0,0,0,0,True
10110,-0.076923,0,0,0,5,5,2,2,0,2,0,1,1,0,True
10165,-0.137363,0,0,0,11,18,12,7,2,1,1,3,5,2,True
10123,-0.170330,0,0,0,4,9,8,6,1,0,0,0,0,1,True
10172,-0.203297,0,0,0,34,21,21,24,2,3,6,5,8,7,True
11695,-0.214286,4,3,2,0,2,0,0,1,1,1,0,0,1,True
10169,-0.307692,0,0,0,17,16,16,11,2,1,4,1,1,3,True
10111,-0.340659,3,5,4,5,1,1,1,0,0,1,0,0,2,True
10118,-0.384615,0,0,0,18,15,12,6,1,2,2,1,1,1,True
10281,-0.626374,9,7,7,18,12,12,13,8,4,3,5,6,3,True
10121,-0.631868,0,0,0,24,22,26,18,1,0,2,1,2,1,True
10048,-0.670330,0,0,26,7,0,0,0,0,0,1,0,0,0,True
10282,-0.912088,13,13,11,22,22,28,32,7,9,9,10,5,7,True
11005,-0.945055,9,12,18,14,18,13,9,3,1,4,3,8,6,True
11109,-1.120879,13,21,23,14,17,17,15,13,10,6,7,5,10,True
11697,-1.203297,19,15,21,14,24,25,15,11,2,10,9,8,8,True
10280,-2.225275,30,30,33,34,34,33,18,14,12,12,16,10,12,True
10069,-2.483516,31,51,35,26,16,30,18,14,14,15,13,8,15,True
10119,-3.258242,33,38,35,35,30,32,21,3,4,5,6,8,7,True
10464,-5.659341,96,111,75,102,107,124,123,65,52,46,64,52,37,True
11239,-6.857143,140,190,280,288,299,300,310,203,190,175,140,146,171,True
11692,-7.686813,177,162,211,212,202,206,206,125,127,122,106,130,124,True
... (truncated)

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python out/check_plans.py
# bash
python out/check_plans.py
# bash
python out/check_plans.py
# bash
python out/analyze.py
# bash
python out/check_plans.py
# bash
python out/check_plans.py
# bash
python out/check_plans.py
# bash
python out/analyze.py
# bash
python -c "import json,pathlib; p=pathlib.Path('out'); [json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2,3)]; d=json.loads((p/'options.json').read_text()); print('options',len(d['options']),'probability_sum',sum(x['probability'] for x in d['options'])); print('all JSON valid')" && ls out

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