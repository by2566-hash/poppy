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
metric: Annual mean number of people injured plus killed per reported crash
denominator: Crash rows in the same year and location-recording group with both total persons injured and total persons killed reported
grouping: Cross street recorded (intersection proxy) versus no cross street recorded (unknown location; not assumed to be midblock)
chart_type: line chart
probability: 0.35
WRITTEN ANSWER:
In 2025, crashes with a recorded cross street averaged 0.664 people injured or killed per crash versus 0.464 among records without a usable cross street, with the recorded group higher from 2016 onward; this is severity per crash, not exposure-adjusted risk. For full calendar years 2013–2025, this plots the annual mean of total persons injured plus killed per police-reported crash among rows with both totals reported; the recorded-cross-street group is higher from 2016 onward and averages 0.664 harmed people per crash in 2025 versus 0.464 in the no-cross-street-recorded group. This is a defensible severity-per-crash comparison that counts multiple people harmed in one crash, but it cannot estimate per-trip danger and the no-cross-street group is not confirmed to be midblock. The check found 18 missing injured counts and 36 missing killed counts among 2,132,218 candidate rows, with 42 rows missing either and excluded; among 2,132,176 retained rows, 838,764 cross_street_name values were NULL, 17 blank, and 76 placeholders and were kept as a separate unknown-location group, whose missing-or-placeholder share rose from 15.4% in 2015 to 42.6% in 2016, so changes can reflect how cross_street_name was recorded rather than outcomes. The valid row denominator fell by 98,569 from 211,486 in 2019 to 112,917 in 2020, so comparisons across that change in row population need caution; we excluded the 100,545 rows in partial 2012 and 36,424 in partial 2026.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,location_recording_group,denominator_crash_rows,people_injured_or_killed,mean_people_injured_or_killed_per_crash
2013,Cross street recorded,174822,47408,0.2711786846049124
2013,No cross street recorded,28920,8017,0.2772130013831259
2014,Cross street recorded,175388,43654,0.24889958263963327
2014,No cross street recorded,30658,7838,0.25565920803705394
2015,Cross street recorded,184165,43075,0.23389351939836558
2015,No cross street recorded,33543,8537,0.25450913752496795
2016,Cross street recorded,131909,36398,0.275932650539387
2016,No cross street recorded,97922,24165,0.24677804783399032
2017,Cross street recorded,109963,32286,0.2936078499131526
2017,No cross street recorded,121025,28607,0.236372650278868
2018,Cross street recorded,114960,34355,0.29884307585247044
2018,No cross street recorded,116588,27807,0.238506535835592
2019,Cross street recorded,104199,34166,0.32789182237833375
2019,No cross street recorded,107287,27469,0.256032883760381
2020,Cross street recorded,53287,24043,0.45119822846097546
2020,No cross street recorded,59630,20840,0.3494885124937112
2021,Cross street recorded,51049,28181,0.5520382377715528
2021,No cross street recorded,59508,23901,0.4016434765073604
2022,Cross street recorded,48798,28384,0.5816631829173327
2022,No cross street recorded,55089,23839,0.4327361179182777
2023,Cross street recorded,46818,30747,0.6567345892605408
2023,No cross street recorded,49789,23785,0.47771596135692623
2024,Cross street recorded,47150,32126,0.6813573700954401
2024,No cross street recorded,44166,22172,0.5020151247566002
2025,Cross street recorded,50811,33750,0.6642262502214088
2025,No cross street recorded,34732,16109,0.4638085915006334

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls -ld . data && mkdir -p out
# bash
python3 -c "import duckdb, pandas, matplotlib; print('ready')"
# bash
python3 -c "import duckdb, pandas, matplotlib; print('ready')"
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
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
python3 -c "import json, pathlib; p=pathlib.Path('out'); opts=json.loads((p/'options.json').read_text())['options']; plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2,3)]; print('JSON valid; options:',len(opts),'probability sum:',sum(x['probability'] for x in opts),'plans valid:',len(plans)); print('interpretation sentence counts:',[x['interpretation'].count('.')+x['interpretation'].count('?')+x['interpretation'].count('!') for x in opts])"
# bash
python3 out/analyze.py && python3 -c "import json, pathlib; p=pathlib.Path('out'); o=json.loads((p/'options.json').read_text())['options']; [json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2,3)]; print('options:',len(o),'probability sum:',sum(x['probability'] for x in o))"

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