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

QUESTION ASKED: Are crashes in NYC getting more severe over time? Make a chart and summarize the findings.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: For each calendar year, sum the reported number of persons injured and persons killed across eligible crashes and divide by eligible crash rows; units are reported injured-or-killed people per crash.
denominator: Eligible police-reported crash rows in the full calendar year with both person injury and person death counts nonmissing.
grouping: Calendar year of crash_date, 2013-2025 inclusive.
chart_type: line chart
probability: 0.6
WRITTEN ANSWER:
This data can only partly answer whether NYC crashes are getting more severe: the reported injured-plus-killed count averaged 0.272 people per eligible crash in 2013, 0.237 in 2015, reached 0.595 in 2024, and was 0.583 in 2025. This is only a partial answer to whether NYC crashes are getting more severe: for each full calendar year from 2013 through 2025, the chart sums reported injured people and killed people and divides by crash rows with both counts present; the metric was 0.272 people per crash in 2013, reached 0.595 in 2024, and was 0.583 in 2025. This is a defensible casualty-burden measure because it includes multiple injured or killed people in one crash, but it does not show the full severity distribution or adjust for reporting and crash mix. The file covers only part of 2012 (100,545 rows) and 2026 (36,424 rows), so those years were excluded; within 2013-2025, 42 of 2,132,218 rows (0.002%) with a missing injury or death count were excluded, while no crash dates were missing. The eligible-row denominator changed most between neighboring years from 211,486 in 2019 to 112,917 in 2020, a decrease of 98,569; across those years a change in the measure can come from this denominator change and not from the outcome, so compare them with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,eligible_crash_rows,persons_injured,persons_killed,persons_with_injury_or_death,persons_per_crash
2013,203742,55128.0,297.0,55425.0,0.27203522101481287
2014,206046,51230.0,262.0,51492.0,0.2499053609388195
2015,217708,51369.0,243.0,51612.0,0.23706983666195086
2016,229831,60317.0,246.0,60563.0,0.26351101461508675
2017,230988,60637.0,256.0,60893.0,0.2636197551387951
2018,231548,61931.0,231.0,62162.0,0.2684626945600912
2019,211486,61391.0,244.0,61635.0,0.29143773110276805
2020,112917,44614.0,269.0,44883.0,0.39748664948590556
2021,110557,51785.0,297.0,52082.0,0.4710873124270738
2022,103887,51933.0,290.0,52223.0,0.5026904232483371
2023,96607,54252.0,280.0,54532.0,0.5644725537486932
2024,91316,54030.0,268.0,54298.0,0.5946164965613913
2025,85543,49630.0,229.0,49859.0,0.5828530680476486


CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python -c "import csv; rows=list(csv.DictReader(open('out/check_1.csv'))); d={r['fact']:r['value'] for r in rows}; ys=range(2013,2026); print(sum(int(d[f'{y}_crash_rows']) for y in ys), sum(int(d[f'{y}_rows_eligible_after_outcome_missing_filter']) for y in ys), sum(int(d[f'{y}_rows_missing_either_outcome_count']) for y in ys)); print([(y,int(d[f'{y}_rows_eligible_after_outcome_missing_filter'])) for y in ys])"
# bash
python out/analyze.py
# bash
python -c "import json,csv; from pathlib import Path; p=Path('out'); plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; options=json.loads((p/'options.json').read_text()); assert len(options['options'])==2; assert abs(sum(o['probability'] for o in options['options'])-1)<1e-9; [(json.loads((p/f'plan_{i}.json').read_text()), list(csv.DictReader((p/f'values_{i}.csv').open()))) for i in (1,2)]; print('JSON valid; options probabilities sum to 1; both value tables contain annual data.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_SEVERITYDEF: The definition of severity is stated (e.g. injuries per crash; deaths per crash; share of crashes with an injury or death. The file has no injury-severity field).
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.