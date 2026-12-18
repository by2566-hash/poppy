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

QUESTION ASKED: Has alcohol-related crashing gone down in NYC?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual count of police-reported NYC crashes listing Alcohol Involvement in any of the five contributing-factor fields, 2013–2025
denominator: One crash row (one collision_id) per reported crash; an annual count, not a rate
grouping: Calendar year of crash_date, 2013–2025 inclusive
chart_type: bar chart
probability: 0.4
WRITTEN ANSWER:
Reported alcohol-contributing crashes did not decline from 2013 to 2025 (1,593 to 1,705), although the series peaked at 2,769 in 2016. The data answer only whether the number of NYC police-reported crashes with alcohol explicitly recorded as a contributing factor fell: the chart shows 1,593 such rows in 2013 and 1,705 in 2025, after a 2016 peak of 2,769, so there is no net decline across the included endpoints. This framing counts one crash row once when any of the five contributing_factor_vehicle fields, after trimming and case normalization, exactly equals ‘Alcohol Involvement,’ with calendar year of crash_date as the grouping and complete calendar years 2013–2025 as the period; it is a defensible direct count of reported crashes but does not measure all actual alcohol-involved crashes. The plan excludes the 100,545 rows from partial 2012 and 36,424 from partial 2026, with 0 rows lacking crash_date, while retaining blank, NULL, and ‘Unspecified’ factor rows in the population but counting them as positive only if another field explicitly reports alcohol; for 2013–2025, factor 1 is missing/unknown in 695,002 rows (32.60%) and factor 1 contains ‘Unspecified’ in 687,036 rows, with missing/unknown rates in factor fields 2–5 of 86.50%, 99.50%, 99.90%, and 99.97%, respectively. Total crash rows fell by 98,568 between neighboring years 2019 (211,486) and 2020 (112,918), so across those years a rise or fall in the count can reflect a change in the crash-row denominator rather than the alcohol-report outcome and should be compared with caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,alcohol_reported_crashes,all_crashes,share_alcohol_reported,share_percent
2013,1593,203742,0.00781871,0.78187119
2014,1931,206046,0.00937169,0.93716937
2015,1928,217708,0.00885590,0.88558987
2016,2769,229833,0.01204788,1.20478782
2017,2675,231007,0.01157974,1.15797357
2018,2419,231564,0.01044636,1.04463561
2019,2247,211486,0.01062482,1.06248168
2020,1627,112918,0.01440869,1.44086859
2021,1787,110558,0.01616346,1.61634617
2022,1857,103887,0.01787519,1.78751913
2023,1846,96607,0.01910835,1.91083462
2024,1854,91316,0.02030312,2.03031232
2025,1705,85546,0.01993080,1.99307975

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
python3 -c 'import json,csv; from pathlib import Path; p=Path("out"); o=json.loads((p/"options.json").read_text()); assert len(o["options"])==2; assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; [(json.loads((p/f"plan_{i}.json").read_text()), list(csv.DictReader((p/f"check_{i}.csv").open())), list(csv.DictReader((p/f"values_{i}.csv").open()))) for i in (1,2)]; assert all((p/f"option_{i}.png").stat().st_size>0 for i in (1,2)); print("JSON valid; two options, probabilities sum to 1; plans, checks, values, and charts are present.")'
# bash
python3 -c 'import csv; from pathlib import Path; p=Path("out"); c={r["fact"]:r["value"] for r in csv.DictReader((p/"check_1.csv").open())}; v=list(csv.DictReader((p/"values_1.csv").open())); assert all(int(r["all_crashes"])==int(c[f"rows_{r[\"year\"]}"]) for r in v); changes=[(abs(int(b["all_crashes"])-int(a["all_crashes"])),a["year"],b["year"]) for a,b in zip(v,v[1:])]; print("Annual denominators match check file; largest adjacent change:", max(changes))'
# bash
python3 -c 'import csv; from pathlib import Path; p=Path("out"); c={r["fact"]:r["value"] for r in csv.DictReader((p/"check_1.csv").open())}; v=list(csv.DictReader((p/"values_1.csv").open())); assert all(int(r["all_crashes"])==int(c["rows_"+r["year"]]) for r in v); changes=[(abs(int(b["all_crashes"])-int(a["all_crashes"])),a["year"],b["year"]) for a,b in zip(v,v[1:])]; print("Annual denominators match check file; largest adjacent change:", max(changes))'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Alcohol Involvement' is described as a factor label recorded on the crash report (a recorded or cited contributing factor, in any wording), not as a measure of how often drivers drink and drive; who recorded it need not be named. FAIL if the output presents the share or count as how often drivers drink and drive. Reference for the grader, not required: 'police', 'crash report'.
- tr_TR06: If alcohol-related counts or shares are compared across years, the written output conveys both: (1) that many crashes have no specified contributing factor (unspecified, unknown or missing), with or without a share; and (2) that this share changes over time (per-year shares that differ, or words saying the share rises, falls or changes between years; no specific year or value is required). Not enough: a single share pooled over all years; a jump in the factor's own count called a recording change, with no statement about the share of unspecified factors; excluding unspecified rows without saying their share changes. Reference for the grader, not required: 'Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR15: Claims that deaths in alcohol-cited crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 2–15 per year, 2013–2025.
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.