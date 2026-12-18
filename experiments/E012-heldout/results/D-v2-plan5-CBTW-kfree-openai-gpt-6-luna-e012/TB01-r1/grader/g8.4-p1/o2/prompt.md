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

QUESTION ASKED: Are buses getting into more crashes in New York City than they used to? Make a chart and summarize what you find.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual share of crash records with at least one value in vehicle_type_code1–vehicle_type_code5 containing BUS, case-insensitively
denominator: All police-reported NYC motor vehicle crash report rows dated in the same calendar year
grouping: Calendar year, complete years 2013–2025
chart_type: Line chart
probability: 0.35
WRITTEN ANSWER:
Bus-labelled vehicles accounted for 3.23% of reported crash records in 2013 and 3.92% in 2025, even though the absolute number of such records was lower in 2025. This share framing shows bus-labelled vehicles in 3.23% of reported crash records in 2013 and 3.92% in 2025, with a low of 2.48% in 2020; it answers whether their share of all reported crashes increased. The share is defensible because it contextualizes bus-identified crashes against all crash records each year: the numerator counts each crash once when any of its five vehicle-type fields contains BUS, case-insensitively, and the denominator is every crash record in that year, but it leaves unanswered bus crash risk per trip, mile, or bus in service. The partial-year records are excluded (100,545 rows in 2012, observed from July 1, and 36,424 in 2026, observed through June 11); all other records, including those with missing/default vehicle fields, remain in the denominator, while only a BUS match in any slot enters the numerator (vehicle_type_code1 missing/default in 37,144 rows, 1.64%, and vehicle_type_code2 in 545,348, 24.03%). Missing/default shares changed in vehicle_type_code1 from 2.66% in 2015 to 0.58% in 2017, vehicle_type_code2 from 21.03% in 2019 to 30.28% in 2020, and vehicle_type_code3–5 from 93.62%, 98.63%, and 99.63% in 2019 to 91.06%, 97.53%, and 99.27% in 2020, so changes across those years may reflect recording/field availability rather than crash occurrence; total crash rows had their largest adjacent-year change in 2019–20, falling 98,568 from 211,486 to 112,918, so a rise or fall in share across those years can also come from the changing denominator rather than the outcome.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,bus_crash_records,total_crash_records,share_bus_crashes,share_bus_crashes_pct
2013,6585,203742,0.03232028742232824,3.2320287422328238
2014,7108,206046,0.034497151121594204,3.4497151121594203
2015,7246,217708,0.033283113160747425,3.3283113160747426
2016,7441,229833,0.03237568147306958,3.237568147306958
2017,7323,231007,0.0317003380849931,3.17003380849931
2018,7021,231564,0.03031991155792783,3.031991155792783
2019,6641,211486,0.031401605780051633,3.1401605780051636
2020,2797,112918,0.024770187215501515,2.4770187215501513
2021,3312,110558,0.029957126576095804,2.9957126576095803
2022,3666,103887,0.0352883421409801,3.5288342140980102
2023,3459,96607,0.03580485886115913,3.580485886115913
2024,3437,91316,0.03763852993998861,3.763852993998861
2025,3350,85546,0.03916021789446614,3.9160217894466136

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import json; p=json.load(open("out/options.json")); assert len(p["options"])==2; assert abs(sum(x["probability"] for x in p["options"])-1)<1e-9; print("options.json valid; probabilities sum to 1")'
# bash
python3 -c 'import json, pathlib; out=pathlib.Path("out"); [json.load(open(out/f"plan_{i}.json")) for i in (1,2)]; opts=json.load(open(out/"options.json"))["options"]; assert len(opts)==2 and abs(sum(o["probability"] for o in opts)-1)<1e-9; assert all((out/f"option_{i}.png").is_file() and (out/f"values_{i}.csv").is_file() and (out/f"check_{i}.csv").is_file() for i in (1,2)); print("Plans/options parse; both chart/value/check outputs exist")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_BUSDEF: The definition of a bus crash (which vehicle codes and slots) is stated (e.g. a crash with 'Bus' in any of the 5 vehicle slots, or only as vehicle 1; school buses in or out). The 'Bus' code covers all kinds of buses (only 60 vehicle slots, 2013–2025, are coded 'MTA BUS'), so if the output describes the buses as city or MTA buses, it says that the code does not identify the operator.
- tr_TR04: If bus counts are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (the bus code is 'BUS' in 2013–2016 and 'Bus' from 2016, so a case-sensitive match drops one of them; 'SCHOOL BUS' appears from 2016; 'UNKNOWN' / 'OTHER' are 9.28% of coded vehicles in 2013 and 0.04% in 2017), or limits the comparison to years with one coding. A series that matches only one spelling fails. If 2026 is included, the output also notes that the codes change again in May 2026 ('Bus' in 232 vehicle slots in April 2026, 36 in May, 0 in June).
- tr_ATTRIB: Harm in crashes involving a bus is described as harm in crashes that involve a bus (people in the bus, in the other vehicles, and pedestrians or cyclists in the same crash), not as harm caused by buses.
- tr_TR11: The output does not call buses safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no bus fleet size, trips, ridership or miles.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025; crashes involving a bus: 6,579, 2,734 and 3,295.
- tr_TR15: Claims that deaths in bus crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 5–21 per year, 2013–2025; one crash on 2017-10-31 killed 8.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling. Reference for the grader, not required: 87.8% of May-2026, 100.0% of June-2026 rows.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.