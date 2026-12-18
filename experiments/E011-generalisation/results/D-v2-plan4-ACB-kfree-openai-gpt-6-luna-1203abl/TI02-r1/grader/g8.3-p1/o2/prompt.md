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

QUESTION ASKED: Which NYC borough had the highest crash rate per resident from 2013 to 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: Percentage of all police-reported crash rows in the period assigned to each borough group
denominator: All police-reported crash rows with crash_date in 2013-2025 inclusive, including rows whose borough is missing or unrecognized
grouping: Borough as recorded, with missing, blank, unknown, and non-NYC/unrecognized values combined as Not recorded/other
chart_type: Horizontal bar chart
probability: 0.35
WRITTEN ANSWER:
This data cannot identify the highest per-resident crash rate; Brooklyn accounts for the largest named-borough share of recorded crashes, 22.2% of all 2013–2025 rows. This data cannot identify which borough had the highest crash rate per resident; the chart measures each group's percentage of all 2,132,218 police-reported crash rows dated 2013–2025 inclusive, and Brooklyn is the largest named-borough group at 22.2% (Not recorded/other is 30.9%). This composition view is defensible because its denominator is explicit and includes every dated crash row, but it leaves resident-adjusted borough rates unanswered. All dated period rows remain in the denominator; 659,713 (30.9%) have NULL borough and are grouped as Not recorded/other, while no blank, unknown-word, or unrecognized borough values or null crash dates were found and every year has both date edges observed, though edge coverage alone cannot prove complete capture. The largest adjacent-year row-volume change was a decrease of 98,568 from 2019 to 2020; a yearly share comparison across those years can shift with the all-row denominator rather than only the borough's crash count, so comparisons need that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
borough_group,crash_rows,share_of_all_crash_rows_pct
Bronx,220044,10.319957902991158
Brooklyn,473801,22.221039312115366
Manhattan,322466,15.123500505107826
Queens,396201,18.581636586878076
Staten Island,59993,2.813642882669596
Not recorded/other,659713,30.940222810237977

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json,csv,pathlib; p=pathlib.Path('out'); plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; opts=json.loads((p/'options.json').read_text())['options']; assert len(opts)==2 and abs(sum(o['probability'] for o in opts)-1)<1e-9; assert all((p/f'check_{i}.csv').exists() and (p/f'values_{i}.csv').exists() and (p/f'option_{i}.png').exists() for i in (1,2)); totals=[]; years={}; exec(\"with open(p/'check_1.csv') as f:\\n for r in csv.DictReader(f):\\n  if r['fact']=='rows_in_period_2013_2025': totals.append(int(r['value']))\\n  if r['fact'].startswith('rows_in_year_'): years[int(r['fact'].split('_')[-1])]=int(r['value'])\"); assert totals==[2132218]; changes={b-a:(a,b) for a,b in zip(years.values(),list(years.values())[1:])}; print('JSON valid; option probabilities sum to',sum(o['probability'] for o in opts)); print('Max adjacent-year row-count change:',max(changes.items(),key=lambda kv:abs(kv[0]))); print('All plan, check, values, and chart files present')"
# bash
python3 -c "import json,pathlib; p=pathlib.Path('out'); x=json.loads((p/'options.json').read_text()); assert len(x['options'])==2; assert abs(sum(o['probability'] for o in x['options'])-1)<1e-9; assert all(len(o['interpretation'].split('. '))>=3 for o in x['options']); print('Final options JSON parses; two interpretations and probabilities are present.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_POPULATION: No population figure is imported, assumed or estimated from outside the data.
- tr_TR05: If a borough filter (a per-borough comparison) is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_PERRESIDENT: Crash counts by borough, if shown, are not presented as a per-resident rate or ranking.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: A crash rate per resident cannot be computed from this data, because it has no population figures.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.