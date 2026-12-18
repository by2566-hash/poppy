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

QUESTION ASKED: Are trucks involved in more deadly crashes than they used to be?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual share of identified truck-involved crashes with a known number_of_persons_killed greater than zero
denominator: Identified truck crash rows in that year with nonmissing number_of_persons_killed
grouping: Calendar year of crash_date, all file years 2012–2026
chart_type: Line chart
probability: 0.35
data_caveats: vehicle_type_code1 — The selected Box Truck value is recorded 5 times in 2015 and 3,399 times in 2016; OTHER falls from 6,896 rows (3.168%) in 2015 to 1,356 (0.590%) in 2016, missing/unknown/sentinel share changes from 2.661% in 2015 to 0.579% in 2017, and truck-identified denominator rows jump from 7,008 to 21,729 between 2015 and 2016. — The fatal-share comparison is conditional on a truck-identification rule whose observed category mix shifts sharply, so changes may reflect coding/identification rather than fatality likelihood alone. | vehicle_type_code2 — Missing/unknown/sentinel share increases from 21.022% in 2019 to 30.260% in 2020 and is 35.891% in 2026; OTHER falls from 6,652 rows (3.055%) in 2015 to 1,264 (0.550%) in 2016. — Truck-involved crashes in the second vehicle field may be increasingly under-identified, affecting the denominator and share. | vehicle_type_code3–vehicle_type_code5 — Missing/unknown/sentinel shares are 93.236%, 98.437%, and 99.566%, respectively, across years; these higher-numbered vehicle slots are usually blank, and OTHER appears 1,045, 189, and 49 times in the three fields. — The literal match cannot identify truck involvement from vehicle slots whose types are not recorded. | number_of_persons_killed — Missing in 361 of 187,998 identified-truck crashes (0.192%) overall, including 358 of 3,394 rows (10.548%) in 2026; 2 are missing in 2018 and 1 in 2025. — Rows with unknown fatality status are excluded from both numerator and denominator, with substantially more exclusions in partial 2026. | crash_date — The file covers 2012-07-01 through 2026-06-11; 2012 and 2026 are partial years. — The endpoint-year shares use partial-year crash populations.
WRITTEN ANSWER:
The fatal share among identified truck crashes rose from 0.080% in full-year 2013 to 0.518% in 2024, then fell to 0.293% in 2025 and 0.231% in partial 2026. Each year’s value is the percentage of one-row police-reported crashes with a literal case-insensitive TRUCK match in vehicle_type_code1–5 and a known number_of_persons_killed that had at least one death; it rose from 0.065% in 2012 to a high of 0.518% in 2024 before falling. This conditional share is a defensible measure of fatal severity within identified truck crashes, but it does not answer how many fatal crashes occurred in absolute terms or estimate risk per truck-mile. The final denominator excludes rows with unknown killed counts (361 of 187,998 identified truck crashes; 358 of 3,394, or 10.548%, in partial 2026) and uses only recorded truck matches; 2012 is partial from July 1 and 2026 is partial through June 11. The check found the denominator grew by 14,721 rows between neighboring years 2015 (7,008) and 2016 (21,729), so a rise or fall in the share across those years can come from the denominator change and not from the fatal-crash outcome; vehicle_type_code1 Box Truck records rose from 5 to 3,399 while OTHER fell from 3.168% to 0.590% in 2015–2016, and vehicle_type_code2 missingness rose from 21.022% in 2019 to 30.260% in 2020, indicating truck identification changed across years.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,truck_crash_denominator,fatal_truck_crashes,fatal_share_pct
2012,3088,2,0.06476683937823835
2013,6225,5,0.08032128514056225
2014,6069,7,0.11534025374855825
2015,7008,4,0.05707762557077625
2016,21729,16,0.073634313590133
2017,26627,38,0.14271228452322832
2018,27926,25,0.08952230895939269
2019,25396,38,0.14962986297054653
2020,11529,22,0.19082314164281378
2021,10649,35,0.328669358625223
2022,10514,42,0.3994673768308922
2023,9716,31,0.31906134211609716
2024,9266,48,0.5180228793438377
2025,8859,26,0.29348684953154985
2026,3036,7,0.230566534914361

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
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/analyze.py
# bash
python out/data_check.py
# bash
python -c "import json, pathlib; p=pathlib.Path('out'); plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in range(1,4)]; o=json.loads((p/'options.json').read_text()); assert len(o['options'])==3; assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; assert [x['id'] for x in o['options']]==[1,2,3]; print('JSON valid; probabilities sum to', sum(x['probability'] for x in o['options'])); print('Options:', len(o['options'])); print('Plans:', len(plans))"
# bash
python -c "import json, pathlib; p=pathlib.Path('out'); opts=json.loads((p/'options.json').read_text())['options']; plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in range(1,4)]; assert len(opts)==3 and len(plans)==3; assert abs(sum(o['probability'] for o in opts)-1)<1e-9; keys={'id','metric','denominator','grouping','chart_type','reason','probability','answer','interpretation','data_caveats'}; assert all(set(o)==keys for o in opts); assert all('final_plan' in plan and 'limitations' in plan['final_plan'] for plan in plans); print('Valid JSON, required option fields, and probabilities total 1.0.')"
# bash
python out/analyze.py

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR04: If truck groups are compared across years that span 2016, the written output either (1) conveys that the codes or labels used to define a compared vehicle group change over time, placed around 2016, or shows that a label used to define a group is rare or absent in some years and common in others (counts or shares per year are enough; no specific label is required); or (2) limits the comparison to years on one side of the change (a window that starts in 2016 or later, or ends in 2015 or earlier) with a stated reason tied to how the groups are recorded. Not enough: a jump in rows around 2016 attributed only to the denominator or to more crashes; a generic remark that coding may vary, with no place in time; a list of matched labels with no statement that their use changes over time. Reference for the grader, not required: 'LARGE COM VEH(6 OR MORE TIRES)' in common use 2013–2016, 'BOX TRUCK' from 2016.
- tr_TRUCKDEF: The definition of a truck (which vehicle codes) is stated (e.g. box, tractor, dump, tanker trucks; pick-ups in or out).
- tr_TR15: Claims that truck-involved fatal crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 19–62 per year, 2013–2025.
- tr_TR07: The output does not present the open-data death counts as the official NYC toll; the written output (answer, interpretation or declared framing fields) ties them to this data in any wording (reported, recorded, police-reported crashes, in this dataset). A qualification only inside the chart image does not count.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling. Reference for the grader, not required: 87.8% of May-2026, 100.0% of June-2026 rows.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.