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
metric: annual fatal share of reported cyclist casualties = sum of number_of_cyclist_killed divided by the sum of number_of_cyclist_injured plus number_of_cyclist_killed
denominator: sum of reported cyclist injuries and deaths in that year
grouping: calendar year of crash_date
chart_type: line chart
probability: 0.28
WRITTEN ANSWER:
This answers only part of whether Queens is getting safer: deaths were 0.14% of reported cyclist casualties in 2013 and 0.74% in 2025, with substantial year-to-year variation and a 0.83% high in 2014. This partly addresses the question with the annual fatal share, defined as the sum of cyclist deaths divided by the sum of cyclist injuries plus deaths on police-reported motor vehicle crash records assigned to Queens by a trimmed, case-insensitive borough value, for complete calendar years 2013-2025; it was 0.14% in 2013, peaked at 0.83% in 2014, and was 0.74% in 2025. This is a defensible view of severity conditional on reported cyclist casualties, but it does not measure the likelihood of a crash or death per cyclist trip and therefore cannot establish overall cycling safety. We excluded partial 2012 (coverage begins July 1) and 2026 (coverage ends June 11); 659,713 of 2,132,218 dated NYC crash rows (30.94%) in complete years had missing/unknown/default borough before filtering and could not be assigned to Queens, while no other invalid borough values and no missing cyclist injury/death fields among Queens rows were found, so the calculation includes only known Queens records with both outcome fields and uses their summed injuries plus deaths as its denominator.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,cyclist_deaths,cyclist_casualties,fatal_share_pct
2013,1,722,0.13850415512465375
2014,6,720,0.8333333333333334
2015,6,772,0.7772020725388601
2016,1,692,0.1445086705202312
2017,4,707,0.5657708628005658
2018,1,626,0.1597444089456869
2019,5,726,0.6887052341597797
2020,1,858,0.11655011655011654
2021,2,709,0.2820874471086037
2022,1,652,0.15337423312883436
2023,5,737,0.6784260515603799
2024,4,792,0.5050505050505051
2025,7,950,0.7368421052631579

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json, pathlib; paths=['out/plan_1.json','out/plan_2.json','out/options.json']; [json.loads(pathlib.Path(p).read_text()) for p in paths]; required=['out/check_1.csv','out/check_2.csv','out/values_1.csv','out/values_2.csv','out/option_1.png','out/option_2.png']; assert all(pathlib.Path(p).is_file() for p in required); data=json.loads(pathlib.Path('out/options.json').read_text()); assert abs(sum(o['probability'] for o in data['options'])-1)<1e-9; print('JSON valid; all expected outputs exist; probabilities sum to',sum(o['probability'] for o in data['options']))"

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