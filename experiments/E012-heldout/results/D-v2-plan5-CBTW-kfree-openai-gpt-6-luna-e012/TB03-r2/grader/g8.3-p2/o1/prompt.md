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
metric: Annual percent of eligible reported crashes with at least one person injured or killed
denominator: Count of eligible reported crash rows in each year and location category, with both person injury and death counts present
grouping: By crash year and recorded intersection proxy (nonmissing named cross_street_name) versus no cross street recorded (NULL/blank; midblock proxy)
chart_type: line chart
probability: 0.58
WRITTEN ANSWER:
In every year from 2017–2024, recorded intersections had a higher share of reported crashes involving injury or death than the no-cross-street proxy (51.4% versus 36.2% in 2024). For NYC police-reported crashes in complete years 2017–2024, the chart compares each year's share with number_of_persons_injured > 0 or number_of_persons_killed > 0; named cross streets mark the intersection proxy and NULL/blank cross streets mark the no-cross-street (midblock) proxy, with intersections higher in all eight years and at 51.4% versus 36.2% in 2024. This is a defensible crash-severity comparison because each denominator is eligible crash rows with both counts present, but it cannot show danger per trip, crossing, or traffic exposure and blank cross streets are not confirmed midblock locations. The largest adjacent-year denominator change was for intersections, from 104,199 rows in 2019 to 53,287 in 2020 (50,912 fewer); a change in the annual share across those years can reflect this denominator shift rather than a change in injury outcomes, so compare the years with that caution. The check found cross_street_name NULL/blank shares of 53.8% in 2021 and 48.4% in 2024 (5.5 percentage points lower), so annual changes can also reflect recording; we kept NULL/blank as the proxy, excluded 7 unknown-token and 5 default/impossible locations and 37 rows missing either injury/death count (17 missing injured, 31 missing killed), and limited the chart to 2017–2024 after the share shifted from 15.4% in 2015 to 42.6% in 2016 and to 40.5% in 2025, excluding 2012/2026 partial years as well.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,location_group,crashes,injury_or_fatal_crashes,persons_injured,persons_killed,injury_or_fatal_crash_pct,persons_injured_or_killed,people_injured_or_killed_per_crash
2017,Intersection (named cross street),109963,23654.000000,32152.000000,134.000000,21.510872,32286.000000,0.293608
2017,No cross street recorded (midblock proxy),121025,21020.000000,28485.000000,122.000000,17.368312,28607.000000,0.236373
2018,Intersection (named cross street),114960,25379.000000,34221.000000,134.000000,22.076374,34355.000000,0.298843
2018,No cross street recorded (midblock proxy),116588,20388.000000,27710.000000,97.000000,17.487220,27807.000000,0.238507
2019,Intersection (named cross street),104199,25277.000000,34027.000000,139.000000,24.258390,34166.000000,0.327892
2019,No cross street recorded (midblock proxy),107285,20162.000000,27364.000000,105.000000,18.792935,27469.000000,0.256038
2020,Intersection (named cross street),53287,18204.000000,23881.000000,162.000000,34.162178,24043.000000,0.451198
2020,No cross street recorded (midblock proxy),59629,15157.000000,20733.000000,107.000000,25.418840,20840.000000,0.349494
2021,Intersection (named cross street),51049,21225.000000,28030.000000,151.000000,41.577700,28181.000000,0.552038
2021,No cross street recorded (midblock proxy),59508,17584.000000,23755.000000,146.000000,29.548968,23901.000000,0.401643
2022,Intersection (named cross street),48798,21620.000000,28216.000000,168.000000,44.305094,28384.000000,0.581663
2022,No cross street recorded (midblock proxy),55087,17714.000000,23715.000000,122.000000,32.156407,23837.000000,0.432716
2023,Intersection (named cross street),46818,23107.000000,30578.000000,169.000000,49.354949,30747.000000,0.656735
2023,No cross street recorded (midblock proxy),49789,17365.000000,23674.000000,111.000000,34.877182,23785.000000,0.477716
2024,Intersection (named cross street),47150,24237.000000,31951.000000,175.000000,51.404030,32126.000000,0.681357
2024,No cross street recorded (midblock proxy),44159,15988.000000,22075.000000,93.000000,36.205530,22168.000000,0.502004

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 -c 'import duckdb; p="data/crashes.parquet"; c=duckdb.connect(); print(c.execute("SELECT UPPER(TRIM(CAST(cross_street_name AS VARCHAR))) AS v, COUNT(*) AS n FROM read_parquet(?) WHERE crash_date >= DATE \'2017-01-01\' AND crash_date < DATE \'2025-01-01\' GROUP BY 1 ORDER BY n DESC LIMIT 40", [p]).fetchall())'
# bash
python3 out/check_data.py
# bash
python3 -c 'import json, pathlib; p=pathlib.Path("out"); plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2)]; o=json.loads((p/"options.json").read_text()); assert len(o["options"])==2; assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; assert all((p/f"option_{i}.png").is_file() and (p/f"values_{i}.csv").is_file() and (p/f"check_{i}.csv").is_file() for i in (1,2)); print("JSON valid; probabilities sum to 1; both plans, charts, value files, and check files exist.")'
# bash
python3 out/check_data.py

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