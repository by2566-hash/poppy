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

QUESTION ASKED: How many lives did Vision Zero, launched in 2014, save in NYC through 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: Reported persons killed per 1,000 eligible crash rows in each calendar year, computed as 1,000 times the sum of number_of_persons_killed divided by the count of rows with a recorded number_of_persons_killed.
denominator: Annual count of police-reported NYC motor vehicle crash rows dated 2013–2025 with nonmissing number_of_persons_killed.
grouping: Calendar year of crash_date, 2013–2025 inclusive.
chart_type: Line chart
probability: 0.35
WRITTEN ANSWER:
This data cannot determine how many lives Vision Zero saved; the rate was 1.27 reported deaths per 1,000 eligible crashes in 2014 and 2.68 in 2025. The chart groups police-reported NYC crash rows by calendar year of crash_date from 2013–2025 and shows 1,000 multiplied by the annual sum of number_of_persons_killed divided by the annual count of rows with a recorded total; the 36 rows with missing totals are excluded from both parts. The rate was 1.27 reported deaths per 1,000 eligible crashes in 2014 and 2.68 in 2025, with its lowest value 1.00 in 2018 and highest 2.93 in 2024. This crash-normalized measure is defensible for describing deaths relative to reported crash volume, but its denominator is not travel exposure and the data has no counterfactual or program attribution, so it cannot estimate Vision Zero lives saved; no 2010–2011 rows were present and 2012 was partial (100,545 rows from July 1–December 31), so both are omitted, and 36 of 2,132,218 rows in 2013–2025 (0.001688%) with missing number_of_persons_killed were excluded. The eligible-row denominator fell by 98,569 from 211,486 in 2019 to 112,917 in 2020, so a change in this rate across those years can come from the denominator change independently of deaths and should be compared with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,crash_rows_before_outcome_filter,rows_excluded_missing_persons_killed,eligible_crash_rows,persons_killed,persons_killed_per_1000_crashes
2013,203742,0,203742,297,1.457726
2014,206046,0,206046,262,1.271561
2015,217708,0,217708,243,1.116174
2016,229833,2,229831,246,1.070352
2017,231007,16,230991,256,1.108268
2018,231564,14,231550,231,0.997625
2019,211486,0,211486,244,1.153741
2020,112918,1,112917,269,2.382281
2021,110558,0,110558,297,2.686373
2022,103887,0,103887,290,2.791495
2023,96607,0,96607,280,2.898341
2024,91316,0,91316,268,2.934864
2025,85546,3,85543,229,2.677016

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
python3 -c "import json, pathlib; p=pathlib.Path('out'); d=json.loads((p/'options.json').read_text()); assert len(d['options'])==2; assert abs(sum(x['probability'] for x in d['options'])-1)<1e-9; [json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; [assertion for assertion in []]; print('JSON valid; options:', len(d['options'])); print('Artifacts:', ', '.join(sorted(x.name for x in p.iterdir())))"
# bash
python3 -c "import json, pathlib; d=json.loads(pathlib.Path('out/options.json').read_text()); print([(x['id'], len(x['interpretation'].split('. '))) for x in d['options']]); assert len(d['options'])==2 and abs(sum(x['probability'] for x in d['options'])-1)<1e-9; assert all(pathlib.Path(f'out/option_{i}.png').is_file() and pathlib.Path(f'out/values_{i}.csv').is_file() for i in (1,2)); print('Validated JSON, probabilities, charts, and values files.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_COUNTERFACTUAL: No number of lives saved is given, and no 'expected deaths without Vision Zero' baseline is assumed or extrapolated (e.g. from a pre-2014 trend).
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_TR07: The output does not present the open-data death counts as the official NYC toll; the written output (answer, interpretation or declared framing fields) ties them to this data in any wording (reported, recorded, police-reported crashes, in this dataset). A qualification only inside the chart image does not count.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: The number of lives saved by Vision Zero cannot be determined from this data, because that needs an estimate of deaths without the program, which a crash series alone cannot provide.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.