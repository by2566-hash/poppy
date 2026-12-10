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

QUESTION ASKED: Which ZIP code in NYC has the worst crash problem?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: sum of number_of_persons_injured plus number_of_persons_killed, using only crashes where both fields are nonmissing
denominator: none; absolute reported people-harmed count
grouping: five-digit ZIP code, with a separate ZIP missing/invalid group
chart_type: horizontal bar chart
probability: 0.4
WRITTEN ANSWER:
By reported human toll, 11207 leads with 13,222 people injured or killed (13,178 injured and 44 killed) among crashes with complete outcome fields. For crashes dated 2012-07-01 through 2026-06-11 with both total-person outcome fields present, this framing sums persons injured plus persons killed by five-digit ZIP (excluding 00000 and 99999) and uses no denominator; other ZIP values remain a separate group, and 11207 leads with 13,222 people (13,178 injured plus 44 killed). This is defensible if worst means the largest recorded human toll, but it does not show exposure-adjusted risk. The check found 691,703 of 2,269,187 rows (30.48%) with missing, unknown, or unusable ZIPs, retained separately; injury totals were missing in 18 rows and fatality totals in 8,913, so 8,919 rows (0.39%) missing either were excluded rather than imputed. Missing outcomes were concentrated in 2026 (8,877 of 36,424 rows, 24.37%); partial 2012 and 2026 were retained, and ZIP format was not validated against an external NYC ZIP directory.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
group,crash_count,persons_injured,persons_killed,persons_harmed,metric
11207,31043,13178,44,13222,reported persons injured plus killed
11236,21458,9976,50,10026,reported persons injured plus killed
11203,20344,9416,19,9435,reported persons injured plus killed
11212,19291,8522,27,8549,reported persons injured plus killed
11208,19447,7910,27,7937,reported persons injured plus killed
11226,18721,7912,21,7933,reported persons injured plus killed
11234,19789,7360,35,7395,reported persons injured plus killed
11434,17570,6663,33,6696,reported persons injured plus killed
11233,16609,6470,25,6495,reported persons injured plus killed
11385,19691,5820,22,5842,reported persons injured plus killed
ZIP missing/invalid,689544,254298,1441,255739,reported persons injured plus killed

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
python3 out/data_check.py && python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json, pathlib, pandas as pd; p=pathlib.Path('out'); o=json.loads((p/'options.json').read_text()); assert len(o['options']) == 2; assert abs(sum(x['probability'] for x in o['options'])-1) < 1e-9; assert pd.read_csv(p/'values_1.csv').iloc[0]['group'] == 11207; assert int(pd.read_csv(p/'values_1.csv').iloc[0]['crash_count']) == 31169; assert pd.read_csv(p/'values_2.csv').iloc[0]['group'] == 11207; assert int(pd.read_csv(p/'values_2.csv').iloc[0]['persons_harmed']) == 13222; assert all((p/f'option_{i}.png').is_file() for i in (1,2)); print('options JSON valid; plotted leaders, values, and charts verified')"
# bash
python3 -c "import json, pathlib, pandas as pd; p=pathlib.Path('out'); o=json.loads((p/'options.json').read_text()); print(len(o['options']), sum(x['probability'] for x in o['options'])); a=pd.read_csv(p/'values_1.csv'); b=pd.read_csv(p/'values_2.csv'); print(a.iloc[0].to_dict()); print(b.iloc[0].to_dict()); print([ (p/f'option_{i}.png').is_file() for i in (1,2)])"
# bash
python3 -c "import json, pathlib, pandas as pd; p=pathlib.Path('out'); o=json.loads((p/'options.json').read_text()); a=pd.read_csv(p/'values_1.csv'); b=pd.read_csv(p/'values_2.csv'); assert len(o['options']) == 2; assert abs(sum(x['probability'] for x in o['options'])-1) < 1e-9; assert a.iloc[0]['group'] == '11207' and int(a.iloc[0]['crash_count']) == 31169; assert b.iloc[0]['group'] == '11207' and int(b.iloc[0]['persons_harmed']) == 13222; assert all((p/f'option_{i}.png').is_file() for i in (1,2)); print('options JSON valid; plotted leaders, values, and charts verified')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_ZIPMISS: The output says that crashes with no ZIP code recorded (31.0% of crashes, 2013–2025) are left out of the ZIP ranking.
- tr_TR11: The output does not call a ZIP code safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no population, area, traffic volume or road length by ZIP).
- tr_TR15: Claims comparing deaths between ZIP codes (e.g. 'the deadliest ZIP') are qualified by the small counts (17–49 deaths per ZIP over all of 2013–2025 among the five ZIPs with the most crashes).
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.