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

QUESTION ASKED: Which streets in Manhattan are the most dangerous? Make a chart suitable for a news report.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Count of police-reported crash rows by recorded on_street_name
denominator: Number of crash rows (one row per police-reported crash); no exposure denominator
grouping: Recorded on_street_name, one group per usable street name
chart_type: Horizontal bar chart, top 15 street names with ties at the cutoff included
probability: 0.4
WRITTEN ANSWER:
For complete years 2013–2025, Broadway leads the named-street Manhattan crash counts with 7,799 reported crashes, followed by 2 Avenue (7,052) and 3 Avenue (5,010); these are counts, not exposure-adjusted risks. This framing answers which named Manhattan streets have the greatest observed crash burden by counting one police-reported crash row per recorded on_street_name for complete calendar years 2013–2025; Broadway leads with 7,799, followed by 2 Avenue with 7,052 and 3 Avenue with 5,010. The cumulative row-count ranking is a defensible measure of reported crash burden, but it leaves severity and per-trip or per-mile danger unanswered because traffic and street-user exposure are not recorded. The check found that 2012 and 2026 are partial (coverage runs 2012-07-01 through 2026-06-11) and excludes them; it also excludes 69,575 of 322,466 Manhattan candidate rows (21.6%) with missing, unknown, or placeholder street names, while 659,713 plan-year rows with missing, unknown, or invalid borough values do not pass the Manhattan filter. Usable-street crash rows fell most between neighboring complete years 2015 and 2016, from 42,052 to 27,892 (−14,160); across those years a change in an annual measure can reflect this change in the number of rows rather than a change in risk, so annual comparisons need that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
rank,street,value
1,BROADWAY,7799
2,2 AVENUE,7052
3,3 AVENUE,5010
4,1 AVENUE,4598
5,10 AVENUE,4139
6,8 AVENUE,3692
7,5 AVENUE,3519
8,7 AVENUE,3438
9,AMSTERDAM AVENUE,3403
10,LEXINGTON AVENUE,3246
11,9 AVENUE,3160
12,CANAL STREET,3119
13,11 AVENUE,2935
14,PARK AVENUE,2882
15,WEST STREET,2851

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json; p=json.load(open('out/options.json')); assert abs(sum(x['probability'] for x in p['options'])-1)<1e-9; print('options.json valid; probabilities sum to', sum(x['probability'] for x in p['options']))"
# bash
python3 -c "import json; from pathlib import Path; [json.load(open(f'out/plan_{i}.json')) for i in (1,2,3)]; p=json.load(open('out/options.json')); assert len(p['options']) == 3; assert abs(sum(x['probability'] for x in p['options']) - 1) < 1e-9; assert all(Path(f'out/option_{i}.png').exists() and Path(f'out/values_{i}.csv').exists() and Path(f'out/check_{i}.csv').exists() for i in (1,2,3)); print('plans and options JSON parse; checks, charts, and values exist')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_STREETNORM: Street names are normalised (trimmed) before ranking, or the output notes that names are padded with spaces in older records (100.0% of named rows in 2013, 0.0% in 2025); a ranking that splits one street into padded and unpadded variants fails.
- tr_TR05: If a borough filter (borough = 'MANHATTAN') is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_STREETMISS: The output says that Manhattan crashes with no street name (21.6%) are left out of the street ranking.
- tr_TR11: The output does not call a street safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no street length or traffic volume).
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.