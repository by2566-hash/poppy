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

QUESTION ASKED: Is road rage becoming a bigger problem on New York City streets? Make a chart and give a conclusion for a local news story.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual count of distinct crash rows with contributing_factor_vehicle_1, _2, _3, _4, or _5 exactly equal to Aggressive Driving/Road Rage; each crash is counted once regardless of how many slots match.
denominator: Absolute number of distinct police-reported crash rows with an exact match in any vehicle-factor slot per year; one row represents one crash, with no rate denominator.
grouping: Calendar year of crash_date, 2013-2025 inclusive; 2012 is excluded because the file begins on July 1.
chart_type: Line chart
probability: 0.25
WRITTEN ANSWER:
The any-field count increased from 629 crashes in 2013 to 763 in 2025 but stayed below its 2016 peak of 1,166, showing no steady rise in explicitly labeled crashes. For complete calendar years 2013-2025, the chart counts each crash once if any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5 exactly equals Aggressive Driving/Road Rage; this count was 629 in 2013, peaked at 1,166 in 2016, and was 763 in 2025. This broader vehicle-slot count is defensible when a road-rage label on any involved vehicle is relevant, but it still cannot capture unreported or differently coded road rage or establish changing behavior. The data check found 2012 covers only July 1-December 31, so I excluded it; in 2013-2025, NULL counts by fields 1-5 were 7,966, 349,166, 1,977,334, 2,096,656, and 2,122,441, Unspecified counts were 687,036, 1,495,174, 144,122, 33,484, and 9,198, and numeric-only impossible values were 111, 27, 4, 0, and 0, while blanks and recognized unknown markers were zero. I kept all crash rows and counted only exact matches in available slots, with the per-field quality counts overlapping; all crash rows fell by 98,568 between 2019 and 2020, the largest neighboring-year population change in the check file, so the raw count can move with crash-record volume and should be compared cautiously.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,crashes_with_any_road_rage_factor,all_crash_rows
2013,629,203742
2014,743,206046
2015,917,217708
2016,1166,229833
2017,1081,231007
2018,1073,231564
2019,1036,211486
2020,912,112918
2021,915,110558
2022,867,103887
2023,934,96607
2024,945,91316
2025,763,85546

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; print(c.execute(f\"SELECT contributing_factor_vehicle_1, count(*) FROM read_parquet('{p}') WHERE year(crash_date) BETWEEN 2013 AND 2025 GROUP BY 1 ORDER BY 2 DESC\").fetchall())"
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py
# bash
python3 -c "import json, pathlib; root=pathlib.Path('out'); plans=[json.loads((root/f'plan_{i}.json').read_text()) for i in (1,2)]; opts=json.loads((root/'options.json').read_text()); assert len(opts['options'])==2 and abs(sum(x['probability'] for x in opts['options'])-1)<1e-12; assert all((root/f'check_{i}.csv').exists() and (root/f'values_{i}.csv').exists() and (root/f'option_{i}.png').exists() for i in (1,2)); print('JSON valid; probabilities sum to',sum(x['probability'] for x in opts['options'])); print('Both plans, checks, values, and charts exist.')"
# bash
python3 out/check_data_3.py
# bash
python3 out/check_data_3.py
# bash
python3 out/analyze_3.py

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Aggressive Driving/Road Rage' (one code that covers aggressive driving as well as road rage) is described as a contributing factor recorded by police on the crash report, not as a measure of how often road rage happens.
- tr_TR06: If road-rage-related counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR15: Claims that deaths in crashes citing road rage changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (0–7 per year, 2013–2025).
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.