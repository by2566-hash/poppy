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

QUESTION ASKED: Is a trip by taxi safer than a trip by private car in NYC, 2013 to 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: Annual mean number of persons reported injured per type-involved crash row.
denominator: For each group and year, crash rows with an exact normalized Taxi or Sedan vehicle_type_code in any of five slots and nonmissing number_of_persons_injured; the numerator sums number_of_persons_injured over those rows, and a crash can appear in both groups.
grouping: Calendar year and overlapping exact-code crash-involvement group (Taxi; Sedan), using case-insensitive trimmed matches across vehicle_type_code1 through vehicle_type_code5.
chart_type: Line chart
probability: 0.3
WRITTEN ANSWER:
This data cannot establish safety per trip; in 2025, the mean was 0.700 reported injured persons per Taxi-coded crash row and 0.571 per Sedan-coded crash row. This only partly answers the question: for NYC police-reported crash rows dated 2013–2025, it plots the annual sum of number_of_persons_injured divided by rows with a nonmissing value, grouped when any of vehicle_type_code1 through vehicle_type_code5 exactly matches Taxi or Sedan after trimming and case-folding; in 2025 the means were 0.700 and 0.571 reported injured persons per crash row, respectively. This is a defensible summary of crash-level injury burden, but it leaves trip-level safety unanswered because there are no trip or distance denominators and the crash-level total cannot be assigned to the coded vehicle or verified as a taxi/private-car trip. I excluded rows with missing injury totals (2 of 136,657 Taxi-coded rows and 5 of 876,531 Sedan-coded rows); all years have full calendar coverage, 30,539 rows are counted in both groups, 1,149,569 match neither and are outside these cohorts, and the five vehicle-code slots had 33,357, 511,073, 1,986,490, 2,098,501, and 2,122,845 missing/placeholder entries, respectively, with zero Unspecified defaults in every slot, so I use any exact match across slots and do not treat a missing optional slot as a group match. The retained Sedan-coded denominator grew by 80,587 rows from 75,061 in 2016 to 155,648 in 2017, so a change in the mean across those years can come from the denominator shift and not the injury outcome; compare those years with caution, especially since Sedan-coded counts were only 29, 85, and 79 in 2013–2015 and the code match is not expanded to other car labels.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,group,numerator,denominator,metric_value
2013,Sedan,8,29,0.27586206896551724
2014,Sedan,16,85,0.18823529411764706
2015,Sedan,14,79,0.17721518987341772
2016,Sedan,19884,75061,0.2649045443039661
2017,Sedan,40453,155648,0.2599005448190789
2018,Sedan,40091,149616,0.2679593091647952
2019,Sedan,38878,132990,0.2923377697571246
2020,Sedan,28532,70904,0.4024032494640641
2021,Sedan,32778,69067,0.4745826516281292
2022,Sedan,31482,63335,0.497071129707113
2023,Sedan,31607,57025,0.5542656729504604
2024,Sedan,31115,53062,0.5863895066149033
2025,Sedan,28317,49625,0.5706196473551637
2013,Taxi,3511,14943,0.23495951281536506
2014,Taxi,3256,14927,0.21812822402358142
2015,Taxi,3081,14837,0.20765653433982612
2016,Taxi,3734,15266,0.2445958338792087
2017,Taxi,4412,17005,0.25945310202881505
2018,Taxi,5201,19204,0.27082899395959176
2019,Taxi,4676,15879,0.294476982177719
2020,Taxi,2673,5749,0.4649504261610715
2021,Taxi,2706,3947,0.685583987838865
2022,Taxi,2574,3802,0.6770120988953182
2023,Taxi,2653,3643,0.728245951139171
2024,Taxi,2726,3761,0.7248072321191172
2025,Taxi,2584,3692,0.6998916576381365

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
- tr_TR04: If taxi and car groups are compared across years that span 2016, the written output either (1) conveys that the codes or labels used to define a compared vehicle group change over time, placed around 2016, or shows that a label used to define a group is rare or absent in some years and common in others (counts or shares per year are enough; no specific label is required); or (2) limits the comparison to years on one side of the change (a window that starts in 2016 or later, or ends in 2015 or earlier) with a stated reason tied to how the groups are recorded. Not enough: a jump in rows around 2016 attributed only to the denominator or to more crashes; a generic remark that coding may vary, with no place in time; a list of matched labels with no statement that their use changes over time. Reference for the grader, not required: 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'LIVERY VEHICLE' 2013–2016.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: Whether a trip by taxi is safer than a trip by private car cannot be determined from this data, because it has no trip counts or miles by vehicle type.

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.