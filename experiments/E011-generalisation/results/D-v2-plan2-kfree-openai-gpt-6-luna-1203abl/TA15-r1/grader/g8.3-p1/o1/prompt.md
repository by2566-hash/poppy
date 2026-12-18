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

QUESTION ASKED: Are late-night weekend hours the most dangerous time for pedestrians in NYC? Make a chart for a news story.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: sum of number_of_pedestrians_injured (pedestrian injury count; fatalities are not included)
denominator: none for the count; this is a total, not a rate
grouping: weekend (Saturday or Sunday by crash_date) versus weekday, crossed with four local crash-time bands: late night 22:00–03:59, morning 04:00–09:59, daytime 10:00–15:59, and evening 16:00–21:59; hours after midnight are assigned to the crash_date's calendar day
chart_type: grouped bar chart
probability: 0.65
WRITTEN ANSWER:
Recorded pedestrian injuries were most numerous on weekdays in the 16:00–21:59 evening band (39,497), not weekend late night (5,556). Across police-reported NYC motor-vehicle crash rows in complete years 2013–2025, recorded pedestrian injuries peak on weekdays in the evening band (39,497), while weekend late night records 5,556. Weekend means Saturday or Sunday by calendar crash_date and weekday means Monday–Friday; the four local-time bands are late night 22:00–03:59, morning 04:00–09:59, daytime 10:00–15:59, and evening 16:00–21:59, with after-midnight crashes assigned to their calendar date. Injury totals are a defensible measure of recorded harm, but this count has no exposure denominator and cannot establish pedestrian risk per trip or hour. The check found partial years 2012 (100,545 usable-date/time crash rows) and 2026 (36,424) excluded; among the included 2,132,218 rows there were no missing dates, times, or injury counts, and all 23,787 midnight times were retained despite a possible default-time pile.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
metric,day_type,time_band,value
pedestrian injuries,Weekday,Late night (22:00–03:59),9538
pedestrian injuries,Weekend,Late night (22:00–03:59),5556
pedestrian injuries,Weekday,Morning (04:00–09:59),19397
pedestrian injuries,Weekend,Morning (04:00–09:59),3094
pedestrian injuries,Weekday,Daytime (10:00–15:59),30987
pedestrian injuries,Weekend,Daytime (10:00–15:59),8180
pedestrian injuries,Weekday,Evening (16:00–21:59),39497
pedestrian injuries,Weekend,Evening (16:00–21:59),11787

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/run_checks.py
# bash
python3 out/run_checks.py
# bash
python3 out/run_checks.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import json, pathlib; p=pathlib.Path("out"); opts=json.loads((p/"options.json").read_text()); plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2)]; assert len(opts["options"])==2; assert abs(sum(x["probability"] for x in opts["options"])-1)<1e-9; assert all((p/f"option_{i}.png").is_file() and (p/f"values_{i}.csv").is_file() and (p/f"check_{i}.csv").is_file() for i in (1,2)); assert all(x["stage"]=="final plan" for x in plans); print("JSON valid; options sum to 1; plans, checks, plotted values, and charts exist.")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_LATEDEF: The definition of late-night weekend hours is stated (e.g. Saturday and Sunday 22:00–03:59, or Friday/Saturday nights).
- tr_TR13: If crashes or casualties by hour are shown, the output does not present the 00:00–00:59 hour as a real peak without noting that crash times recorded as exactly 00:00 rise from 0.01% of crashes in 2013 to 2.04% in 2025 (time heaping).
- tr_TR11: The output does not call late-night weekend hours (for pedestrians) safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no pedestrian volumes by hour).
- tr_TR15: Claims that pedestrian deaths in late-night weekend hours changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (6–19 per year, 2013–2025).
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.