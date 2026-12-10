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

QUESTION ASKED: Is distracted driving getting worse in New York City?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: For each year, distinct crash rows with at least one of ten explicit distraction-related contributing-factor labels in fields 1–5 divided by all crash rows that year, as a percentage.
denominator: All police-reported crash rows in that complete calendar year, including rows with missing, Unspecified, or no selected factor label.
grouping: Calendar year, 2013–2025.
chart_type: Annual line chart of the percentage of crash rows coded with distraction-related factors.
probability: 0.55
data_caveats: crash_date — 2012 covers 2012-07-01 through 2012-12-31 (100,545 rows); 2026 covers 2026-01-01 through 2026-06-11 (36,424 rows). — Both partial years are excluded, so the comparison covers complete years 2013–2025 only. | contributing_factor_vehicle_1 — Missing/Unspecified values were 58.6% of 2013 rows and 21.8% of 2017 rows, then ranged from 21.9% to 26.4% in 2018–2025. — The sharp recording-availability change can make the coded share rise or fall even if actual distraction does not change. | contributing_factor_vehicle_2 through contributing_factor_vehicle_5 — Across complete years, missing/Unspecified shares ranged from 84.2%–90.5% for field 2, 99.31%–99.67% for field 3, 99.84%–99.94% for field 4, and 99.95%–99.98% for field 5. — Unrecorded factor values remain in the denominator and cannot be counted in the coded-distraction numerator, limiting the share to observed police coding. | contributing_factor_vehicle_1 through contributing_factor_vehicle_3 — The check found 283 numeric-only field entries and 2,057 entries spelled 'illnes' across the file years; these are noncanonical values rather than selected labels. — Some factor entries cannot be interpreted as the selected categories and may be misclassified as non-distraction under the exact-label definition. | crash_date — Annual crash-row counts decreased by 98,568 between neighboring years 2019 (211,486) and 2020 (112,918). — The denominator varies substantially, so the percentage answers the share-of-crashes question, not a per-person or exposure-adjusted risk question.
WRITTEN ANSWER:
The coded share rose from 13.76% in 2013 to 28.15% in 2019, then fell to 27.31% in 2020 and fluctuated between 25.81% and 27.13% in 2021–2025, showing an earlier rise but no continuing deterioration in the recent years. For complete years 2013–2025, the chart divides the number of distinct crash rows with any of five factor fields matching one of ten labels—Driver Inattention/Distraction, Cell Phone (hand-Held), Cell Phone (hands-free), Texting, Other electronic device, Listening/using headphones, Outside car distraction, Passenger distraction, Eating or drinking, or Using on board navigation device (case-insensitive after whitespace trimming)—by all police-reported crash rows in that year; the share rises from 13.76% in 2013 to 28.15% in 2019 and then fluctuates around 25.8%–27.1% during 2021–2025. This is a defensible comparison of the recorded share rather than absolute counts, but it does not measure unreported distraction or show that distraction caused crashes. The check excluded 100,545 partial-year rows from 2012 and 36,424 from 2026, kept missing/Unspecified factor rows in the denominator and outside the numerator unless another slot matched, and found contributing_factor_vehicle_1 missing/Unspecified in 58.6% of 2013 rows versus 21.8% of 2017 rows (a 36.8-point shift), while fields 2–5 were missing/Unspecified in 84.2%–99.98% of rows; this recording change can affect the share independently of actual distraction. Total crash rows fell by 98,568 from 211,486 in 2019 to 112,918 in 2020, so a change across those years can reflect the denominator changing rather than the outcome, and the comparison uses the full years with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,total_crash_rows,distraction_coded_crash_rows,share_distraction_coded_percent
2013,203742,28032,13.758577023883145
2014,206046,31145,15.115556720344001
2015,217708,39471,18.130247854924946
2016,229833,54526,23.72418234109114
2017,231007,59012,25.545546238858563
2018,231564,61892,26.727816068128035
2019,211486,59543,28.15458233641943
2020,112918,30841,27.312740218565683
2021,110558,28531,25.806364080392193
2022,103887,27767,26.728079547970392
2023,96607,26208,27.128468951525253
2024,91316,24230,26.534232774103117
2025,85546,22915,26.78675800154303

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
python3 -c 'import pandas as pd; p="out/check_1.csv"; d=pd.read_csv(p).set_index("fact")["value"]; years=range(2013,2026); print("missing shares:"); [print(c, min(float(d[f"contributing_factor_vehicle_{c}_year_{y}_missing_or_unknown"].split("(")[1].split(")")[0]) for y in years), max(float(d[f"contributing_factor_vehicle_{c}_year_{y}_missing_or_unknown"].split("(")[1].split(")")[0]) for y in years)) for c in range(1,6)]; print("numeric total",sum(int(d[f"contributing_factor_vehicle_{c}_numeric_only_nonmissing_labels_all_years"]) for c in range(1,6))); print("typo total",sum(int(d[f"contributing_factor_vehicle_{c}_illnes_typo_all_years"]) for c in range(1,6)))'
# bash
python3 -c 'import json, pathlib; p=pathlib.Path("out"); [json.loads((p/f).read_text()) for f in ("options.json","plan_1.json","plan_2.json")]; o=json.loads((p/"options.json").read_text()); assert [x["id"] for x in o["options"]]==[1,2]; assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; print("JSON valid; option IDs and probabilities verified")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Driver Inattention/Distraction' is described as a factor label recorded on the crash report (a recorded or cited contributing factor, in any wording), not as a measure of how often drivers are distracted; who recorded it need not be named. FAIL if the output presents the share or count as how often drivers are distracted. Reference for the grader, not required: 'police', 'crash report'.
- tr_TR06: If distraction-related counts or shares are compared across years, the written output conveys both: (1) that many crashes have no specified contributing factor (unspecified, unknown or missing), with or without a share; and (2) that this share changes over time (per-year shares that differ, or words saying the share rises, falls or changes between years; no specific year or value is required). Not enough: a single share pooled over all years; a jump in the factor's own count called a recording change, with no statement about the share of unspecified factors; excluding unspecified rows without saying their share changes. Reference for the grader, not required: 'Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.