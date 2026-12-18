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
metric: eligible crashes with number_of_pedestrians_injured + number_of_pedestrians_killed greater than zero per 100 eligible crashes
denominator: all NYC police-reported crashes in each time category with valid date/time and nonmissing pedestrian injury and death counts
grouping: Saturday/Sunday 22:00–03:59; Saturday/Sunday at all other times; Monday–Friday 22:00–03:59; Monday–Friday at all other times, with weekend assigned by calendar date
chart_type: horizontal bar chart
probability: 0.4
WRITTEN ANSWER:
This dataset cannot establish whether weekend late nights are NYC pedestrians’ most dangerous hours per pedestrian; 4.76 of every 100 eligible weekend late-night crashes had a recorded pedestrian casualty, compared with 6.21 per 100 weekday other-hours crashes. Because pedestrian trips or exposure are unavailable, this chart cannot establish individual pedestrian risk; it shows that 4.76 per 100 eligible weekend late-night crashes had a recorded pedestrian injury or death, versus 6.21 per 100 weekday other-hours crashes. The numerator is eligible police-reported crashes with at least one recorded pedestrian injury or death and the denominator is all eligible crashes in that category, for complete years 2013–2025; the four groups are Saturday/Sunday 22:00–03:59, Saturday/Sunday at other times, Monday–Friday 22:00–03:59, and Monday–Friday at other times, with weekend assigned by crash calendar date so Friday late evening is weekday. This crash-level proportion is defensible because it adjusts the observed casualty-crash count for the number of reported crashes in each category, but it does not adjust for pedestrian volume or risk per trip. The check found 2012 (100,545 eligible rows) and 2026 (36,424) were partial and excluded; 2,132,218 eligible complete-year rows remain with no missing date, time, injury, or death values, and 23,787 midnight records were retained in late night despite possible default coding.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
time_category,casualty_crash_share_per_100,numerator,denominator
Weekend late night,4.760646729367008,5406.0,113556
Weekend other hours,5.1469924994622644,22254.0,432369
Weekday late night,5.14195219320675,9351.0,181857
Weekday other hours,6.214665531216801,87281.0,1404436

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
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c "import csv,json,pathlib; out=pathlib.Path('out'); opts=json.loads((out/'options.json').read_text()); plans=[json.loads((out/f'plan_{i}.json').read_text()) for i in (1,2,3)]; assert len(opts['options'])==3 and abs(sum(o['probability'] for o in opts['options'])-1)<1e-9; assert all((out/f'option_{i}.png').is_file() for i in (1,2,3)); assert all(len((out/f'values_{i}.csv').read_text().splitlines())==5 for i in (1,2,3)); assert all(len(next(csv.reader((out/f'values_{i}.csv').open())))==len(set(next(csv.reader((out/f'values_{i}.csv').open())))) for i in (1,2,3)); print('JSON, plans, chart files, four-group value files, and unique CSV headers validated; probabilities sum to 1.')"
# bash
python3 -c "import json,pathlib; out=pathlib.Path('out'); opts=json.loads((out/'options.json').read_text()); plans=[json.loads((out/f'plan_{i}.json').read_text()) for i in (1,2,3)]; assert len(opts['options'])==3; assert abs(sum(o['probability'] for o in opts['options'])-1)<1e-9; assert all(p['final_plan']['years']=='2013–2025 inclusive' for p in plans); assert all((out/f'option_{i}.png').is_file() for i in (1,2,3)); print('Final JSON, plans, charts, and probabilities validated.')"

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