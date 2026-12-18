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
metric: Percentage of NYC police-reported crash rows with at least one pedestrian injury or death, 2013-2025
denominator: All qualifying police-reported crash rows in each day/time group
grouping: Four groups: weekend (Saturday/Sunday calendar dates) or weekday (Monday-Friday), crossed with late night (22:00-04:59) or other hours (05:00-21:59), assigned using the crash calendar date and clock hour
chart_type: Bar chart of the percent of crash rows involving pedestrian casualties across four day/time groups
probability: 0.5
WRITTEN ANSWER:
This dataset cannot establish which time is most dangerous per pedestrian exposure; pedestrian casualties occurred in 4.67% of weekend late-night crash rows, below the 6.23% weekday-other-hours high and all other groups. This answers only part of the question: among police-reported crash rows in 2013-2025, the share with at least one pedestrian injury or death was 4.67% in weekend late night, compared with 6.23% in weekday other hours, 5.19% in weekend other hours, and 5.08% in weekday late night; weekend means Saturday/Sunday calendar dates, weekday means Monday-Friday, late night means 22:00-04:59, and other hours means 05:00-21:59 by the crash calendar date and clock hour. This crash-level share is defensible because it divides casualty-involving crash rows by all reported crash rows in each of the four groups, but it does not measure pedestrian exposure or risk per pedestrian trip and cannot establish which hours are most dangerous to pedestrians. The check found 2012 was observed only from July 1 and 2026 only through June 11, so 100,545 and 36,424 rows respectively (136,969 total) were excluded as partial years; among the 2,132,218 rows in complete years, no required date, time, injury, or death values were missing, and 23,787 midnight timestamps were kept as valid times despite possible default use. The annual denominator fell by 98,568 crash rows from 2019 (211,486) to 2020 (112,918), the largest adjacent-year change in the plan, so a change in this share across those years can arise from the changing crash-row denominator rather than pedestrian outcomes and should be compared with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
time_category,crash_rows,crashes_with_pedestrian_casualty,share_percent
Weekday · other hours,1390511,86696,6.234830217092853
Weekday · late night,195782,9936,5.075032434033773
Weekend · other hours,416967,21634,5.188420186729405
Weekend · late night,128958,6026,4.672839218970518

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
python3 -c "import json, pathlib; p=pathlib.Path('out'); plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; opts=json.loads((p/'options.json').read_text()); assert len(opts['options'])==2 and abs(sum(x['probability'] for x in opts['options'])-1)<1e-9; assert all((p/f'check_{i}.csv').exists() and (p/f'values_{i}.csv').exists() and (p/f'option_{i}.png').exists() for i in (1,2)); print('JSON valid; probabilities sum to 1; plan/check/value/chart outputs exist.')"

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