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
metric: percentage of eligible police-reported crashes with at least one pedestrian injured or killed
denominator: number of eligible police-reported crash rows in the time group
grouping: six mutually exclusive groups crossing calendar weekend status and time: weekend midnight timestamp, weekend other late-night, weekend other hours, weekday midnight timestamp, weekday other late-night, weekday other hours; weekend is Saturday/Sunday by crash date, exact 00:00:00 is separated, other late-night is hours 22, 23, and 00–05 excluding exact 00:00:00, and other hours are 06:00–21:59
chart_type: horizontal bar chart
probability: 0.35
WRITTEN ANSWER:
This data cannot establish danger per pedestrian; 6.24% of weekday 06:00–21:59 crashes had a pedestrian injury or death, versus 4.48% of weekend other late-night crashes. This answers only what share of eligible NYC police-reported crash rows involved at least one pedestrian injury or death in complete years 2013–2025: the share is 6.24% for weekday other hours (06:00–21:59) and 4.48% for weekend other late-night, with weekend defined as Saturday/Sunday by calendar crash date and late-night as hours 22, 23, and 00–05 except exact 00:00:00, which is charted separately. This crash-level proportion is a defensible measure of how often pedestrian casualties occur within reported crashes, but no pedestrian exposure data are available to establish risk per pedestrian trip or hour walked. The check excludes partial 2012 (100,545 rows) and 2026 (36,424 rows), found no missing date, time, or pedestrian outcome values in included years, and shows 23,787 exact-midnight rows (1.1%) separately because their sharp increase from 24 in 2015 to 2,895 in 2016 could indicate defaults but cannot be resolved. Included crash rows fell by 98,568 from 211,486 in 2019 to 112,918 in 2020; across those years a rise or fall in the share can come from this denominator change and not the pedestrian outcome, so compare across them cautiously.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
time_group,crash_rows,pedestrian_injuries,pedestrian_deaths,pedestrian_casualties,crashes_with_pedestrian_casualty,crash_share_with_ped_casualty_percent
Weekend — other late-night,134767,6188,192,6380,6043,4.484035409261911
Weekend — exactly 00:00,6477,327,0,327,315,4.863362667901806
Weekend — other hours,404681,22102,255,22357,21302,5.263899219385145
Weekday — other late-night,197966,10081,310,10391,9995,5.048846771667862
Weekday — exactly 00:00,17310,1088,0,1088,1044,6.031195840554593
Weekday — other hours,1371017,88250,933,89183,85593,6.243029809258383

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 -c "import csv; d=dict(csv.reader(open('out/check_1.csv'))[1:]); ys=range(2013,2026); print('complete_rows',sum(int(d[f'year_{y}_rows_with_nonnull_crash_date']) for y in ys)); print('midnight_rows',sum(int(d[f'year_{y}_rows_with_midnight_time_default_candidate_before_time_filter']) for y in ys)); pairs=[(abs(int(d[f'year_{y+1}_rows_with_nonnull_crash_date'])-int(d[f'year_{y}_rows_with_nonnull_crash_date'])),y,y+1,int(d[f'year_{y}_rows_with_nonnull_crash_date']),int(d[f'year_{y+1}_rows_with_nonnull_crash_date'])) for y in range(2013,2025)]; print('max_neighbor_change',max(pairs))"
# bash
python3 -c "import csv; rows=list(csv.reader(open('out/check_1.csv'))); d=dict(rows[1:]); ys=range(2013,2026); print('complete_rows',sum(int(d[f'year_{y}_rows_with_nonnull_crash_date']) for y in ys)); print('midnight_rows',sum(int(d[f'year_{y}_rows_with_midnight_time_default_candidate_before_time_filter']) for y in ys)); pairs=[(abs(int(d[f'year_{y+1}_rows_with_nonnull_crash_date'])-int(d[f'year_{y}_rows_with_nonnull_crash_date'])),y,y+1,int(d[f'year_{y}_rows_with_nonnull_crash_date']),int(d[f'year_{y+1}_rows_with_nonnull_crash_date'])) for y in range(2013,2025)]; print('max_neighbor_change',max(pairs))"
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json,csv,math; o=json.load(open('out/options.json')); assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; assert [x['id'] for x in o['options']]==[1,2,3]; plans=[json.load(open(f'out/plan_{i}.json')) for i in (1,2,3)]; assert all(p['stage']=='final plan' and p['data_check'] and p['limitations'] for p in plans); rows=[list(csv.DictReader(open(f'out/values_{i}.csv'))) for i in (1,2,3)]; assert all(len(r)==6 for r in rows); assert all(sum(int(x['crash_rows']) for x in r)==2132218 for r in rows); print('JSON valid; probabilities sum to',sum(x['probability'] for x in o['options'])); print('population rows across each values file:',*[sum(int(x['crash_rows']) for x in r) for r in rows]); print('all plan/check/value/chart outputs present')" && python3 -m json.tool out/plan_1.json >/dev/null && python3 -m json.tool out/plan_2.json >/dev/null && python3 -m json.tool out/plan_3.json >/dev/null && python3 -m json.tool out/options.json >/dev/null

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