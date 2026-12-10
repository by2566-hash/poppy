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

QUESTION ASKED: Did rainy weather raise the risk of a crash in NYC from 2013 to 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: Number of police-reported crash rows per calendar year.
denominator: Annual count of eligible crash rows; this is a count, not a rate.
grouping: Calendar year of crash_date, 2013–2025 inclusive.
chart_type: Line chart
probability: 0.65
WRITTEN ANSWER:
Police-reported crash counts peaked at 231,564 in 2018 and then declined to 85,546 in 2025, but these annual counts cannot show whether rain raised crash risk. This chart counts one police-reported crash row per event with crash_date in each 2013–2025 calendar year; it peaks at 231,564 in 2018 and falls to 85,546 in 2025. This is a defensible measure of annual reported crash volume, but it cannot test whether rain raised risk because the file has no weather, traffic-exposure, or non-crash observations. The check found 0 missing crash dates among 2,132,218 rows and observed dates from January 1 through December 31 in each year, so all dated rows were retained; the largest adjacent-year row-count change was a decrease of 98,568 from 2019 to 2020, and a row-based measure can move across those years because of this denominator change rather than its per-crash outcome, so compare with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,crash_rows
2013,203742
2014,206046
2015,217708
2016,229833
2017,231007
2018,231564
2019,211486
2020,112918
2021,110558
2022,103887
2023,96607
2024,91316
2025,85546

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
python3 out/data_check.py
# bash
python3 -c 'import csv,json,pathlib; p=pathlib.Path("out"); unique=lambda pairs: (dict(pairs) if len(dict(pairs))==len(pairs) else (_ for _ in ()).throw(ValueError("duplicate JSON key"))); opts=json.loads((p/"options.json").read_text(),object_pairs_hook=unique); plans=[json.loads((p/f"plan_{i}.json").read_text(),object_pairs_hook=unique) for i in (1,2)]; assert len(opts["options"])==2 and abs(sum(x["probability"] for x in opts["options"])-1)<1e-9; assert all((p/f"option_{i}.png").stat().st_size>0 for i in (1,2)); vals={i:list(csv.DictReader((p/f"values_{i}.csv").open())) for i in (1,2)}; assert vals[1][5]["crash_rows"]=="231564" and vals[1][-1]["crash_rows"]=="85546"; assert vals[2][5]["injured_persons_sum_nonmissing"]=="61940" and vals[2][7]["injured_persons_sum_nonmissing"]=="44615" and vals[2][-1]["injured_persons_sum_nonmissing"]=="49634"; c1={r["fact"]:r["value"] for r in csv.DictReader((p/"check_1.csv").open())}; c2={r["fact"]:r["value"] for r in csv.DictReader((p/"check_2.csv").open())}; assert c1["population_rows_total"]==c2["population_rows_total"]=="2132218" and c1["rows_with_missing_crash_date_excluded_year_unknown"]=="0" and c2["rows_with_missing_number_of_persons_injured_total"]=="18"; assert int(c1["rows_2019"])-int(c1["rows_2020"])==98568; print("Review passed: valid JSON, option probabilities sum to 1, chart/value conclusions match, checks support cited counts, and both charts are present.")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_WEATHER: No weather data (rain days, precipitation) is imported, assumed or estimated from outside the data.
- tr_SLIPPERY: 'Pavement Slippery', if used, is described as a contributing factor recorded by police, not as rain or weather.
- tr_TR06: If slippery-pavement counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: Whether rain raised crash risk cannot be determined from this data, because it has no weather records and no traffic volume.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.