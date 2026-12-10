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
metric: Fatal-crash proportion among crashes with a truck-specific vehicle-type label
denominator: All crash rows with a truck-specific type label in any of the five vehicle-type fields in that calendar year
grouping: Calendar year, 2017–2025
chart_type: Line chart
probability: 0.3
WRITTEN ANSWER:
The fatal-crash proportion among truck-coded crashes rose from 0.16% in 2017 to 0.35% in 2025, peaking at 0.55% in 2024. This answers whether a recorded crash involving a truck-specific code was more likely to include a death; the proportion was higher in 2025 than in 2017, though it fell from its 2024 peak. This is a defensible per-crash severity measure, but it does not answer whether the absolute number or share of all fatal crashes involving trucks increased, nor does it account for vehicle miles traveled.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,truck_fatal_crashes,truck_crashes,truck_crash_fatality_pct
2017,49,30153,0.1625
2018,34,31553,0.1078
2019,59,28823,0.2047
2020,36,13292,0.2708
2021,40,12372,0.3233
2022,56,12285,0.4558
2023,47,11303,0.4158
2024,60,10927,0.5491
2025,36,10418,0.3456

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 -c "import duckdb; p='data/crashes.parquet'; print(duckdb.sql(f\"DESCRIBE SELECT * FROM read_parquet('{p}')\").df().to_string(index=False)); print(duckdb.sql(f\"SELECT COUNT(*) n, MIN(crash_date) min_date, MAX(crash_date) max_date FROM read_parquet('{p}')\").df().to_string(index=False))"
# bash
python3 -c "import duckdb; d='data/crashes.parquet'; print(duckdb.sql(f\"SELECT vehicle_type_code1 code, COUNT(*) n FROM read_parquet('{d}') WHERE vehicle_type_code1 IS NOT NULL GROUP BY 1 ORDER BY n DESC LIMIT 80\").df().to_string(index=False)); print(duckdb.sql(f\"SELECT YEAR(crash_date) y, COUNT(*) n, SUM(number_of_persons_killed>0) fatal_crash FROM read_parquet('{d}') GROUP BY 1 ORDER BY 1\").df().to_string(index=False))"
# bash
python3 -c "import duckdb; d='data/crashes.parquet'; q=f\"WITH v AS (SELECT collision_id, crash_date, number_of_persons_killed, unnest([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) code FROM read_parquet('{d}')) SELECT code, COUNT(*) n, SUM(number_of_persons_killed>0) fatal FROM v WHERE regexp_matches(upper(coalesce(code,'')), 'TRUCK|PICK.?UP|TRACTOR|DUMP|TANKER|FLAT.?BED|FLAT.?RACK|STAKE|GARBAGE|REFUSE|MIXER|WRECKER|BEVERAGE|PLOW|DEL(V|I)') GROUP BY code ORDER BY n DESC\"; print(duckdb.sql(q).df().to_string(index=False)); print(duckdb.sql(f\"SELECT YEAR(crash_date) y, COUNT(*) n, SUM(number_of_persons_killed>0) fatal, COUNT(*) FILTER (WHERE crash_date >= DATE_TRUNC('year', crash_date) + INTERVAL 11 MONTH) FROM read_parquet('{d}') GROUP BY 1 ORDER BY 1\").df().to_string(index=False))"
# bash
python3 -c "import duckdb; d='data/crashes.parquet'; print(duckdb.sql(f\"SELECT YEAR(crash_date) y, MONTH(crash_date) m, COUNT(*) n, SUM(number_of_persons_killed>0) fatal FROM read_parquet('{d}') GROUP BY 1,2 ORDER BY 1,2\").df().to_string(index=False))"
# bash
python3 analyze_crashes.py
# bash
python3 -c "import duckdb; d='data/crashes.parquet'; q=f\"SELECT YEAR(crash_date) y, COUNT(*) FILTER (WHERE regexp_matches(upper(coalesce(vehicle_type_code1,'')), 'LARGE COM VEH')) v1large, COUNT(*) FILTER (WHERE regexp_matches(upper(coalesce(vehicle_type_code1,'')), 'TRUCK|PICK.?UP|TRACT|DUMP|TANKER|FLAT.?BED|FLAT.?RACK|STAKE|GARBAGE|REFUSE|MIXER|WRECKER|PLOW')) direct FROM read_parquet('{d}') WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' GROUP BY 1 ORDER BY 1\"; print(duckdb.sql(q).df().to_string(index=False)); print(duckdb.sql(f\"SELECT YEAR(crash_date) y, COUNT(*) FILTER(WHERE vehicle_type_code1 IS NOT NULL) v1_nonnull, COUNT(*) n FROM read_parquet('{d}') WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' GROUP BY 1 ORDER BY 1\").df().to_string(index=False))"
# bash
python3 analyze_crashes.py
# bash
python3 analyze_crashes.py
# bash
python3 -c "import duckdb; d='data/crashes.parquet'; print(duckdb.sql(f\"SELECT COUNT(*) FILTER(WHERE number_of_persons_killed IS NULL) null_killed, COUNT(*) FILTER(WHERE number_of_persons_killed < 0) negative_killed, COUNT(*) n FROM read_parquet('{d}') WHERE crash_date >= DATE '2017-01-01' AND crash_date < DATE '2026-01-01'\").df().to_string(index=False))"
# bash
python3 -c "import json, pathlib; p=pathlib.Path('out'); j=json.loads((p/'options.json').read_text()); assert [o['id'] for o in j['options']]==[1,2,3]; assert abs(sum(o['probability'] for o in j['options'])-1)<1e-9; assert all((p/f'option_{i}.png').exists() and (p/f'values_{i}.csv').exists() for i in (1,2,3)); print('options.json is valid; probabilities sum to', sum(o['probability'] for o in j['options']), '; all six chart/data files exist')"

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