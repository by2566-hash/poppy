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
metric: Annual share of fatal crash rows (number_of_persons_killed > 0) with at least one vehicle type code containing TRUCK; each crash counted once.
denominator: All crash rows in that year with number_of_persons_killed > 0.
grouping: Calendar year of crash_date, complete years 2013–2025 inclusive.
chart_type: Line chart
probability: 0.45
WRITTEN ANSWER:
Truck-coded vehicles account for a larger share of fatal crash records in 2025 than in 2013 (12.04% versus 1.76%), with a volatile peak of 19.05% in 2024. For complete calendar years 2013–2025, the chart divides fatal crash rows (number_of_persons_killed > 0) with a TRUCK-containing code in any of the five vehicle slots by all fatal crash rows; this share rises from 1.76% in 2013 to 12.04% in 2025 and peaks at 19.05% in 2024. This is a defensible compositional framing of how often truck codes appear among deadly crashes, but leaves the absolute count and truck-exposure risk unanswered; the check file shows the broader annual crash-row base fell by 98,568 between 2019 (211,486) and 2020 (112,918), so the measure should be compared across that population shift with caution, while its denominator is specifically fatal crash rows. Vehicle recording also changed: vehicle_type_code1 BOX TRUCK increased from 5 rows in 2015 to 3,399 in 2016 and TRACTOR TRUCK DIESEL from 5 to 1,647, while vehicle_type_code2 missing/unknown rose from 21.02% in 2019 to 30.26% in 2020 and 34.40% in 2025; share changes may reflect coding/completeness, not only outcome changes. Partial 2012 (July–December) and 2026 (through June 11) are excluded, as are 36 complete-year rows with missing killed counts; fatal crashes with unknown/blank truck codes stay in the denominator but not the truck numerator unless another slot matches, and OTHER-only codes are not counted as trucks.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,all_crash_rows,fatal_crash_rows,truck_fatal_crash_rows,truck_share_of_fatal_crashes_pct
2013,203742,284,5,1.7605633802816902
2014,206046,252,7,2.7777777777777777
2015,217708,235,4,1.702127659574468
2016,229833,235,16,6.808510638297872
2017,231007,241,38,15.767634854771785
2018,231564,228,25,10.964912280701755
2019,211486,238,38,15.966386554621849
2020,112918,254,22,8.661417322834646
2021,110558,287,35,12.195121951219512
2022,103887,280,42,15.0
2023,96607,269,31,11.524163568773234
2024,91316,252,48,19.047619047619047
2025,85546,216,26,12.037037037037036

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv'); m=d[d.fact.str.startswith('missing_or_unknown_share_vehicle_type_code')]; print(m.to_string(index=False)); print('--- truck values across 2015/16 ---'); x=d[d.fact.str.contains('selected_truck_code_rows') & d.fact.str.contains(r'_(2015|2016)_')]; print(x.to_string(index=False))"
# bash
python3 out/data_check.py
# bash
python3 out/analysis.py
# bash
python3 -c "import json, pathlib, pandas as pd; p=pathlib.Path('out'); o=json.loads((p/'options.json').read_text()); assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; assert len(o['options'])==2; [json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; [pd.read_csv(p/f'values_{i}.csv') for i in (1,2)]; [pd.read_csv(p/f'check_{i}.csv') for i in (1,2)]; assert all((p/f'option_{i}.png').exists() for i in (1,2)); print('Validated options, plans, checks, values, and chart files.')"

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