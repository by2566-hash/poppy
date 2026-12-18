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
metric: Annual sums of number_of_pedestrians_killed, number_of_cyclist_killed, and number_of_motorist_killed, representing recorded deaths in each of these available road-user categories
denominator: No rate denominator; sum reported category deaths over crash rows. Annual crash-row count is reported as the population size, not as an exposure-adjusted denominator.
grouping: Calendar year of crash_date, with separate series for pedestrian, cyclist, and motorist deaths
chart_type: Multi-series line chart
probability: 0.3
WRITTEN ANSWER:
This file cannot estimate lives saved; its available categories record 133 pedestrian, 20 cyclist, and 109 motorist deaths in 2014, versus 119, 23, and 81 in 2025. This answers only the descriptive part: the file cannot supply a counterfactual or identify how many deaths Vision Zero saved. The chart groups all NYC police-reported motor-vehicle crash rows by calendar year 2014–2025 and separately sums the available pedestrian-, cyclist-, and motorist-killed fields (there is no rate denominator); the 2014 category counts are 133, 20, and 109, and the 2025 counts are 119, 23, and 81, a defensible breakdown of recorded deaths that does not necessarily cover every person killed. The check found 0 missing or epoch-default crash dates, 4,151 January 1 dates (0.22% of 1,928,476 rows, retained), and 0 missing values in each of the three death fields, so no rows were excluded or imputed for missing outcomes; the available categories still do not establish Vision Zero's attributable lives saved. Crash-row population size fell by 98,568, from 211,486 in 2019 to 112,918 in 2020; a rise or fall in raw category counts across those years can reflect this change in the row-count denominator rather than a change in the outcome, so compare with caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,crash_rows,pedestrian_deaths,cyclist_deaths,motorist_deaths
2014,206046,133,20,109
2015,217708,133,15,95
2016,229833,149,18,72
2017,231007,127,27,107
2018,231564,123,10,98
2019,211486,131,31,82
2020,112918,101,29,139
2021,110558,132,19,134
2022,103887,135,19,116
2023,96607,107,31,123
2024,91316,124,24,111
2025,85546,119,23,81

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json,pathlib; files=['out/plan_1.json','out/plan_2.json','out/options.json']; [json.loads(pathlib.Path(p).read_text()) for p in files]; print('Valid JSON:', ', '.join(files))"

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