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

QUESTION ASKED: Are intersections more dangerous than the middle of the block on NYC streets? Make a chart suitable for a news story.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: annual sum of number_of_persons_injured plus number_of_persons_killed divided by the number of eligible crash records, expressed as reported injured-or-killed people per crash
denominator: crash rows in the same year and cross-street group with nonmissing values for both number_of_persons_injured and number_of_persons_killed
grouping: year and cross-street status: usable named cross street (intersection proxy) versus missing/unknown/default cross street (location not established)
chart_type: line chart
probability: 0.55
WRITTEN ANSWER:
This data cannot establish whether intersections are riskier than mid-block locations, but reported injured-or-killed people per crash were higher for the named-cross-street proxy from 2016 onward (0.664 versus 0.464 in 2025). This framing compares annual reported injured people plus killed people per crash in complete calendar years 2013–2025, dividing by crash rows with both totals present and treating usable named cross streets only as an intersection proxy; the proxy’s rate is higher from 2016 onward and is 0.664 versus 0.464 people per crash in 2025. A casualty-per-crash rate is a defensible severity measure because it accounts for the number of eligible crashes, but it is not a road-user or exposure-based risk rate. Confirmed mid-block locations are unavailable: 838,881 of 2,132,218 rows (39.343116%) have missing/unknown/default cross-street information and remain a separate group, partial 2012 (100,545 rows) and 2026 (36,424 rows) are excluded, and 42 complete-year rows (0.001970%) with at least one missing injury/death total are excluded from both numerator and denominator. The eligible-row denominator fell by 98,569 from 211,486 in 2019 to 112,917 in 2020, so a rate change across those years can partly reflect the change in denominator rows and should be compared with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,location_group,eligible_crashes,people_injured,people_killed,reported_casualties,casualties_per_crash
2013,Cross street missing/unknown,28920,7971,46,8017,0.277213
2013,Named cross street (intersection proxy),174822,47157,251,47408,0.271179
2014,Cross street missing/unknown,30658,7783,55,7838,0.255659
2014,Named cross street (intersection proxy),175388,43447,207,43654,0.248900
2015,Cross street missing/unknown,33543,8504,33,8537,0.254509
2015,Named cross street (intersection proxy),184165,42865,210,43075,0.233894
2016,Cross street missing/unknown,97921,24062,102,24164,0.246770
2016,Named cross street (intersection proxy),131910,36255,144,36399,0.275938
2017,Cross street missing/unknown,121025,28485,122,28607,0.236373
2017,Named cross street (intersection proxy),109963,32152,134,32286,0.293608
2018,Cross street missing/unknown,116588,27710,97,27807,0.238507
2018,Named cross street (intersection proxy),114960,34221,134,34355,0.298843
2019,Cross street missing/unknown,107287,27364,105,27469,0.256033
2019,Named cross street (intersection proxy),104199,34027,139,34166,0.327892
2020,Cross street missing/unknown,59630,20733,107,20840,0.349489
2020,Named cross street (intersection proxy),53287,23881,162,24043,0.451198
2021,Cross street missing/unknown,59508,23755,146,23901,0.401643
2021,Named cross street (intersection proxy),51049,28030,151,28181,0.552038
2022,Cross street missing/unknown,55089,23717,122,23839,0.432736
2022,Named cross street (intersection proxy),48798,28216,168,28384,0.581663
2023,Cross street missing/unknown,49789,23674,111,23785,0.477716
2023,Named cross street (intersection proxy),46818,30578,169,30747,0.656735
2024,Cross street missing/unknown,44166,22079,93,22172,0.502015
2024,Named cross street (intersection proxy),47150,31951,175,32126,0.681357
2025,Cross street missing/unknown,34732,16057,52,16109,0.463809
2025,Named cross street (intersection proxy),50811,33573,177,33750,0.664226

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/data_checks.py
# bash
python3 out/data_checks.py
# bash
python3 out/data_checks.py
# bash
python3 out/data_checks.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py && python3 -c "import json; json.load(open('out/options.json')); json.load(open('out/plan_1.json')); json.load(open('out/plan_2.json')); print('JSON files valid')"
# bash
python3 out/analyze.py
# bash
python3 out/data_checks.py && python3 out/analyze.py && python3 -c "import json; [json.load(open(p)) for p in ('out/plan_1.json','out/plan_2.json','out/options.json')]; print('Plans and options JSON are valid')"
# bash
python3 out/data_checks.py
# bash
python3 out/analyze.py && python3 -c "import json; [json.load(open(p)) for p in ('out/plan_1.json','out/plan_2.json','out/options.json')]; print('Plans and options JSON are valid')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_INTERSECTDEF: The output states how a crash at an intersection is identified (e.g. both on_street_name and cross_street_name filled) and what it is compared with (one street name only, or an off-street location such as a house address in off_street_name); the data has no field that records whether a crash happened at an intersection.
- tr_LOCFORMAT: If crashes or harm by location type are compared across years, or pooled over a period, that spans March 2016 or November 2024, the output says that the way locations are recorded changes: rows with both an on-street and a cross-street name are 85.8% of crashes in 2013, 47.6% in 2017, 51.6% in 2024 and 59.5% in 2025. Rows with one street name only appear from March 2016 (0.1% of crashes in February 2016, 8.3% in March 2016), rows with an off-street location rise from 3.5% of crashes in 2015 to 23.0% in 2017 (entries starting with a house number: 41.3% in 2015, 98.7% in 2017), the one-street-only share drops in November 2024 (17.9% in October, 10.0% in November), and 11.6% of 2013 crashes have no street name at all (0.2% in 2017).
- tr_TR11: The output does not call intersections or mid-block stretches safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic or pedestrian volumes, number of intersections or street length).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.