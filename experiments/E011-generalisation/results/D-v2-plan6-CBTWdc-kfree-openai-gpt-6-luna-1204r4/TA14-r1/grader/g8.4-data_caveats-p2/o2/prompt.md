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
metric: Annual percentage of truck-involved crash rows with a known number_of_persons_killed value that have number_of_persons_killed >= 1
denominator: Truck-involved police-reported crash rows with nonmissing number_of_persons_killed in that year
grouping: Calendar year of crash_date, 2012-2026
chart_type: Line chart
probability: 0.45
data_caveats: vehicle_type_code1 — Missing/unknown/blank ranged from 0.58% to 3.08% by year; default-token rows dropped from 5.80% in 2015 to 1.14% in 2016 and 0.0091% in 2017, while truck-labeled slot-1 rows rose from 3,603 to 11,141 between 2015 and 2016. — The truck crash denominator can change because vehicle-type labels were recorded differently, not only because the underlying mix of crashes changed. | vehicle_type_code2 — Missing/unknown/blank was about 19.9%–21.1% in 2012–2019, then 30.3% in 2020 and 33.4%–36.0% in 2021–2026; default-token rows fell from 14.06% in 2015 to 2.91% in 2016 and 0.0225% in 2017. — Changing missing/default patterns can alter which crashes enter the numerator and denominator, limiting year-to-year comparability of the fatal share. | vehicle_type_code3, vehicle_type_code4, vehicle_type_code5 — These later slots were missing/unknown in 93.19%, 98.43%, and 99.56% of all rows, respectively; all five vehicle code slots were missing/unknown on 684–3,434 rows per year (0.58%–1.49%). — Truck involvement may be missed when later vehicle slots are unrecorded; rows with no vehicle label in any slot are excluded from the denominator. | vehicle_type_code1 through vehicle_type_code5 — These columns are free-text vehicle labels, and the supplied schema contains no authoritative list of valid labels, so impossible code values cannot be counted separately. — The literal TRUCK substring rule is reproducible but cannot verify that all labels are valid or that every truck-like label is captured. | number_of_persons_killed — Among truck-involved rows, 361 of 187,998 had this value missing: 2 in 2018, 1 in 2025, and 358 of 3,394 in 2026. — Missing outcomes are excluded from both numerator and denominator, and the 2026 share applies only to known killed counts. | truck-involved denominator rows — The denominator grew by 14,721 from 7,008 in 2015 to 21,729 in 2016, the largest change between neighboring years; this coincides with the vehicle_type_code1 and vehicle_type_code2 default-token shifts. — The fatal share's changes around 2015–2016 may reflect how many rows entered the denominator and how truck involvement was classified, not just a change in fatal outcomes. | crash_date — 2012 covers July 1–December 31 and 2026 covers January 1–June 11; 2013–2025 span full calendar years. — The shares for 2012 and 2026 are based on partial-year populations and should be read as observed-to-date values.
WRITTEN ANSWER:
Among truck-labeled crashes with known killed counts, the fatal share increased from 0.08% in 2013 to 0.29% in 2025 and peaked at 0.52% in 2024, though recording changes cloud the comparison. Each point is the percentage of truck-involved NYC police-reported crash rows in a calendar year with a nonmissing number_of_persons_killed value that have at least one person killed; truck involvement means TRUCK appears after trim and uppercase in any of vehicle_type_code1–5. The share rises from 0.080% in 2013 to 0.293% in 2025, peaks at 0.518% in 2024, and is 0.231% in partial 2026; this is a defensible crash-level fatality fraction, but it does not measure truck exposure or show that trucks caused the deaths. The truck-involved denominator changed by its largest adjacent-year amount, +14,721 rows from 7,008 in 2015 to 21,729 in 2016, so a rise or fall across those years can reflect a denominator change as well as fatal outcomes; vehicle_type_code1 default-token rows also fell from 5.80% in 2015 to 1.14% in 2016 and 0.0091% in 2017, while vehicle_type_code2 fell from 14.06% to 2.91% to 0.0225%, meaning recording changes can also change which crashes are classified as truck-involved. Missing killed counts are excluded from both numerator and denominator (358 of 3,394 truck-labeled rows in 2026, 2 in 2018, and 1 in 2025); 2012 (July–December) and 2026 (January–June) remain included as partial years, all-five-code-missing rows (684–3,434 per year, 0.58%–1.49%) cannot enter the truck denominator, and no authoritative allowed-value list is supplied to check impossible free-text labels.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,fatal_truck_crash_rows,truck_known_killed_rows,truck_involved_crash_rows,truck_missing_killed_rows,fatal_share_pct,partial_year
2012,2,3088,3088,0,0.06476683937823834,True
2013,5,6225,6225,0,0.08032128514056225,False
2014,7,6069,6069,0,0.11534025374855825,False
2015,4,7008,7008,0,0.05707762557077625,False
2016,16,21729,21729,0,0.073634313590133,False
2017,38,26627,26627,0,0.1427122845232283,False
2018,25,27926,27928,2,0.08952230895939269,False
2019,38,25396,25396,0,0.14962986297054653,False
2020,22,11529,11529,0,0.19082314164281378,False
2021,35,10649,10649,0,0.328669358625223,False
2022,42,10514,10514,0,0.3994673768308921,False
2023,31,9716,9716,0,0.31906134211609716,False
2024,48,9266,9266,0,0.5180228793438377,False
2025,26,8859,8860,1,0.29348684953154985,False
2026,7,3036,3394,358,0.230566534914361,True

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 -c "import pandas as pd; from pathlib import Path; p=Path('out');\nfor i in (1,2):\n d=pd.read_csv(p/f'check_{i}.csv');\n print('PLAN',i);\n print(d[d.fact.str.contains('coverage|population_rows|truck_involved_rows|number_of_persons_killed_missing_rows')].to_string(index=False));\n print('MISSING/DEFAULT ALL YEARS'); print(d[d.fact.str.contains('all_years_vehicle_type_code[1-5]_(missing|default)_rows|all_years_number_of_persons_killed')].to_string(index=False))"
# bash
python3 -c "import pandas as pd; from pathlib import Path; p=Path('out'); [(lambda d,i: (print('PLAN',i), print(d[d.fact.str.contains('coverage|population_rows|truck_involved_rows|number_of_persons_killed_missing_rows')].to_string(index=False)), print(d[d.fact.str.contains('all_years_vehicle_type_code[1-5]_(missing|default)_rows|all_years_number_of_persons_killed')].to_string(index=False)) ))(pd.read_csv(p/f'check_{i}.csv'),i) for i in (1,2)]"
# bash
python3 out/data_check.py && python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv'); print(d[d.fact.str.contains('coverage')].to_string(index=False)); print(d[d.fact.str.contains('year_.*vehicle_type_code[1-5]_missing_rows')].to_string(index=False)); print(d[d.fact.str.contains('year_.*vehicle_type_code[1-5]_default_rows')].to_string(index=False)); print(d[d.fact.str.contains('year_.*vehicle_type_code[1-5]_selected_truck_rows')].to_string(index=False))"
# bash
python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv'); f=d[d.fact.str.contains('truck_involved_rows|year_.*number_of_persons_killed_missing_rows|truck_any_group_counts')]; print(f.to_string(index=False))"
# bash
python3 out/data_check.py
# bash
python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv'); print(d[d.fact.str.contains('crash_date_missing|all_vehicle_codes_missing_rows')].to_string(index=False))"
# bash
python3 out/analyze.py
# bash
python3 -c "import json; from pathlib import Path; p=Path('out'); o=json.loads((p/'options.json').read_text()); plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; print('options:', len(o['options']), 'probability_sum:', sum(x['probability'] for x in o['options'])); print('plans:', [x['final_plan']['grouping'] for x in plans]); print('checks:', [(i, len((p/f'check_{i}.csv').read_text().splitlines())-1) for i in (1,2)])"
# bash
python3 out/analyze.py
# bash
python3 -c "import duckdb; p='data/crashes.parquet'; c=duckdb.connect(); c.execute(f\"CREATE VIEW d AS SELECT * FROM read_parquet('{p}')\"); [(print(col, c.execute(f\"SELECT upper(trim({col})), count(*) FROM d WHERE upper(trim(coalesce({col},''))) ~ 'UNK|UNSPEC|NOT SPEC|NOT KNOWN|NOT REPORT|NOT PROVID|N/?A|NONE|NULL|MISSING' GROUP BY 1 ORDER BY 2 DESC\").fetchall())) for col in [f'vehicle_type_code{i}' for i in range(1,6)]]"
# bash
python3 out/data_check.py && python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv'); print(d[d.fact.str.contains('all_years_vehicle_type_code[1-5]_(missing|default)_rows|year_2015_vehicle_type_code[12]_default_rows|year_2016_vehicle_type_code[12]_default_rows|year_2017_vehicle_type_code[12]_default_rows|impossible_value_assessment|crash_date_missing_rows|all_vehicle_codes_missing_rows')].to_string(index=False))"
# bash
python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv');\nfor c in range(1,6):\n x=d[d.fact.str.contains(f'year_.*vehicle_type_code{c}_missing_rows',regex=True)]; vals=x.value.str.extract(r'\(([^%]+)%\)')[0].astype(float); print(c, vals.min(), int(x.fact.iloc[vals.idxmin()] if False else 0), vals.max());\nfor c in (1,2):\n x=d[d.fact.str.contains(f'year_.*vehicle_type_code{c}_default_rows',regex=True)]; print('defaults',c,x[x.fact.str.contains('year_2015|year_2016|year_2017')].to_string(index=False));"
# bash
python3 -c "import pandas as pd; d=pd.read_csv('out/check_1.csv'); print([(c, float((lambda x:x.min())(d[d.fact.str.contains(f'year_.*vehicle_type_code{c}_missing_rows')].value.str.extract(r'\(([^%]+)%\)')[0].astype(float))), float((lambda x:x.max())(d[d.fact.str.contains(f'year_.*vehicle_type_code{c}_missing_rows')].value.str.extract(r'\(([^%]+)%\)')[0].astype(float)))) for c in range(1,6)]); print(d[d.fact.str.contains('year_201[567]_vehicle_type_code[12]_default_rows')].to_string(index=False)); print(d[d.fact.str.contains('year_201[9]|year_202[06]_vehicle_type_code2_missing_rows')].to_string(index=False))"
# bash
python3 -c "import json; from pathlib import Path; p=Path('out'); o=json.loads((p/'options.json').read_text()); [json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; assert len(o['options']) == 2; assert abs(sum(x['probability'] for x in o['options'])-1) < 1e-12; assert all(set(x) == {'id','metric','denominator','grouping','chart_type','reason','probability','answer','interpretation','data_caveats'} for x in o['options']); print('options/plans valid; probabilities sum to 1')"
# bash
python3 out/data_check.py && python3 out/analyze.py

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