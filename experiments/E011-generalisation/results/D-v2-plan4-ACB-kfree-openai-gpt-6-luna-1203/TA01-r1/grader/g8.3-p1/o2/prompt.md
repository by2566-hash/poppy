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

QUESTION ASKED: Is Queens getting safer for cyclists? Make a chart for a local news story and summarize what you find.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual share of Queens crash rows with at least one cyclist injury or death, defined by number_of_cyclist_injured > 0 or number_of_cyclist_killed > 0.
denominator: All police-reported crash rows with borough normalized to Queens in that calendar year.
grouping: Calendar year of crash_date, complete years 2013-2025; borough normalized by trimming whitespace and ignoring case to Queens.
chart_type: Line chart
probability: 0.42
WRITTEN ANSWER:
This file answers only part of whether Queens is getting safer: cyclist-harm crashes made up 1.49% of Queens crash rows in 2018 and 5.19% in 2025, but this is not risk per cycling trip. This file answers only part of whether Queens is getting safer for cyclists because police crash records do not measure cyclist exposure. The chart shows, for complete calendar years 2013-2025, the share of all normalized-Queens crash rows with at least one cyclist injured or killed (either cyclist outcome field greater than zero), ranging from 1.49% in 2018 to 5.19% in 2025. This share is a defensible way to contextualize cyclist-harm crash rows within all reported Queens crashes, but it is not a cyclist-risk rate; the denominator fell by 19,198 rows between neighboring years 2019 (39,865) and 2020 (20,667), the largest such change, so a rise or fall in the share across those years can come from that denominator change rather than the cyclist outcome and should be compared with caution. The check excludes partial 2012 (19,138 Queens crash rows) and 2026 (7,070), normalizes case/spacing for all 422,409 Queens-labeled rows, excludes missing/unknown borough records (17,031–88,053 citywide rows per complete year before the Queens filter), and found 0 missing cyclist injury/death values in the dated Queens population.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,queens_crash_rows,crashes_with_cyclist_harm,share_pct
2013,39312,716,1.8213268213268212
2014,41023,718,1.750237671550106
2015,42493,765,1.800296519426729
2016,41396,683,1.6499178664605276
2017,38627,702,1.8173816242524659
2018,41278,616,1.4923203643587384
2019,39865,713,1.7885363100464067
2020,20667,849,4.1079982580926115
2021,19564,704,3.5984461255367
2022,18427,644,3.494871655722581
2023,17786,730,4.104351737321489
2024,17813,778,4.367596699040027
2025,17950,932,5.192200557103064

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/analyze.py
# bash
python -c "import json,csv, pathlib; p=pathlib.Path('out'); opts=json.loads((p/'options.json').read_text()); plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; rows=list(csv.DictReader((p/'values_2.csv').open())); diffs=[(abs(int(b['queens_crash_rows'])-int(a['queens_crash_rows'])),int(a['year']),int(b['year'])) for a,b in zip(rows,rows[1:])]; print('probability_sum=',sum(x['probability'] for x in opts['options'])); print('largest_adjacent_denominator_change=',max(diffs)); print('option1_points=',sum(1 for _ in csv.DictReader((p/'values_1.csv').open()))); print('option2_points=',len(rows)); print('plans_and_options_valid=',len(plans)==2 and len(opts['options'])==2 and all((p/f'option_{i}.png').exists() for i in (1,2)))" && python -m json.tool out/options.json

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR05: If a borough filter (borough = 'QUEENS') is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_TR11: The output does not call Queens (for cyclists) safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no cyclist trips, riders or miles).
- tr_TR15: Claims that cyclist deaths in Queens changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (1–7 per year, 2013–2025).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.