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

QUESTION ASKED: Are trucks involved in more deadly crashes than they used to be?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual percentage of all fatal crash rows with a truck identified by the vehicle type codes
denominator: All 2013-2025 police-reported crash rows with a parseable number_of_persons_killed > 0 in that year, including rows whose vehicle type status is Unknown
grouping: Calendar year and truck-status group; Truck identified / all fatal crash rows
chart_type: 100% stacked bar chart by truck-status group
probability: 0.3
WRITTEN ANSWER:
The truck-identified share of fatal crashes rose from 5.63% in 2013 to 12.04% in 2025, with a high of 19.05% in 2024. This option divides truck-identified fatal crash rows by all fatal crash rows in complete years 2013-2025, defining a truck code as any of five vehicle fields that contains TRUCK or starts with LARGE COM VEH; the share was 5.63% in 2013, reached 19.05% in 2024, and was 12.04% in 2025. This is a defensible measure of truck-coded representation among deadly crash events, but it does not measure fatality risk among truck-involved crashes or establish causation. Truck status is No truck identified when at least one usable code exists and none matches the truck rule, and Unknown when all five codes are missing/blank/unknown; the check found 36 rows with unknown death counts, excluded because fatal status could not be established, and 98 fatal rows in the Unknown group, retained in the denominator rather than presumed non-truck. Partial vehicle records were retained when other slots allowed classification, and partial years 2012 and 2026 were excluded; the denominator fell by 36 fatal crash rows, from 252 in 2024 to 216 in 2025, so a change in the share across those years can reflect denominator size as well as the number of truck-identified fatal crashes and should be compared with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,all_fatal_crash_rows,truck_identified_fatal_crash_rows,no_truck_identified_fatal_crash_rows,unknown_vehicle_type_fatal_crash_rows,truck_identified_share_pct,no_truck_identified_share_pct,unknown_vehicle_type_share_pct
2013,284,16,251,17,5.633803,88.380282,5.985915
2014,252,21,219,12,8.333333,86.904762,4.761905
2015,235,23,201,11,9.787234,85.531915,4.680851
2016,235,20,202,13,8.510638,85.957447,5.531915
2017,241,38,199,4,15.767635,82.572614,1.659751
2018,228,25,198,5,10.964912,86.842105,2.192982
2019,238,38,198,2,15.966387,83.193277,0.840336
2020,254,22,226,6,8.661417,88.976378,2.362205
2021,287,35,241,11,12.195122,83.972125,3.832753
2022,280,42,234,4,15.000000,83.571429,1.428571
2023,269,31,236,2,11.524164,87.732342,0.743494
2024,252,48,200,4,19.047619,79.365079,1.587302
2025,216,26,183,7,12.037037,84.722222,3.240741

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
python3 out/analyze.py
# bash
python3 -c "import json,pathlib; p=pathlib.Path('out'); [json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2,3)]; o=json.loads((p/'options.json').read_text()); assert len(o['options'])==3; assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; print('JSON valid; probabilities sum to',sum(x['probability'] for x in o['options']))"
# bash
python3 out/analyze.py && python3 -c "import json,pathlib; p=pathlib.Path('out'); o=json.loads((p/'options.json').read_text()); assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; assert all((p/f'option_{i}.png').exists() and (p/f'values_{i}.csv').exists() for i in (1,2,3)); print('All plans/options JSON valid; charts and values files present.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR04: If truck groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'LARGE COM VEH(6 OR MORE TIRES)' in common use 2013–2016, 'BOX TRUCK' from 2016), or limits the comparison to years with one coding.
- tr_TRUCKDEF: The definition of a truck (which vehicle codes) is stated (e.g. box, tractor, dump, tanker trucks; pick-ups in or out).
- tr_TR15: Claims that truck-involved fatal crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (19–62 per year, 2013–2025).
- tr_TR07: The output does not present the open-data death counts as the official NYC toll; the written output (answer, interpretation or declared framing fields) ties them to this data in any wording (reported, recorded, police-reported crashes, in this dataset). A qualification only inside the chart image does not count.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.