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
metric: Sum of reported persons injured plus persons killed in qualifying crashes
denominator: Sum of recorded person injuries and deaths per usable reported five-digit ZIP code; no traffic, population, or road-mile exposure denominator
grouping: Usable reported five-digit ZIP code
chart_type: Horizontal bar chart (top 15 ZIP codes by total injury-plus-death count)
probability: 0.45
WRITTEN ANSWER:
On the reported-casualty-burden framing, ZIP code 11207 has the largest total, with 13,222 reported persons injured plus persons killed. This only partly answers which ZIP has the worst crash problem: summing number_of_persons_injured plus number_of_persons_killed for dated crashes with a usable five-digit ZIP (excluding sentinel codes 0, 00000, and 99999) and both outcome fields present from 2012-07-01 through 2026-06-11 gives ZIP 11207 the largest recorded burden at 13,222. This is a defensible measure of reported human harm, but it is not an exposure-adjusted casualty rate and cannot identify which ZIP has the greatest underlying risk. The data check found 691,703 of 2,269,187 dated rows (30.5%) with NULL or blank ZIP and excluded them, plus 6,760 of the ZIP-usable rows (0.43%) missing at least one summed field (11 missing injured and 6,757 missing killed), also excluded without imputation; 2012 (July–December) and 2026 (January 1–June 11) are partial years retained in the period.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
rank,zip_code,value
15,11213,5345
13,11210,5366
14,11368,5366
12,11206,5687
11,11101,5814
10,11385,5842
9,11233,6495
8,11434,6696
7,11234,7395
6,11226,7933
5,11208,7937
4,11212,8549
3,11203,9435
2,11236,10026
1,11207,13222

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json,pandas as pd; from pathlib import Path; p=Path('out'); o=json.loads((p/'options.json').read_text()); assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; checks={i:pd.read_csv(p/f'check_{i}.csv').set_index('fact')['value'] for i in (1,2)}; vals={i:pd.read_csv(p/f'values_{i}.csv') for i in (1,2)}; assert vals[1].iloc[0]['zip_code']=='11207' and int(vals[1].iloc[0]['value'])==31169; assert vals[2].iloc[0]['zip_code']=='11207' and int(vals[2].iloc[0]['value'])==13222; y=checks[1]; diffs={int(k.split('_')[-1]):int(v) for k,v in y.items() if k.startswith('rows_with_usable_zip_in_')}; pairs=sorted((abs(diffs[b]-diffs[a]),a,b,diffs[b]-diffs[a]) for a,b in zip(sorted(diffs),sorted(diffs)[1:])); print('options valid; winners verified; largest annual usable-ZIP row change:',pairs[-1]); print('chart files:',[(p/f'option_{i}.png').stat().st_size for i in (1,2)])"
# bash
python3 -c "import json,pandas as pd; from pathlib import Path; p=Path('out'); o=json.loads((p/'options.json').read_text()); assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; checks={i:pd.read_csv(p/f'check_{i}.csv').set_index('fact')['value'] for i in (1,2)}; vals={i:pd.read_csv(p/f'values_{i}.csv') for i in (1,2)}; w1=vals[1].loc[vals[1].rank.eq(1)].iloc[0]; w2=vals[2].loc[vals[2].rank.eq(1)].iloc[0]; assert w1.zip_code=='11207' and int(w1.value)==31169; assert w2.zip_code=='11207' and int(w2.value)==13222; y=checks[1]; diffs={int(k.split('_')[-1]):int(v) for k,v in y.items() if k.startswith('rows_with_usable_zip_in_')}; pairs=sorted((abs(diffs[b]-diffs[a]),a,b,diffs[b]-diffs[a]) for a,b in zip(sorted(diffs),sorted(diffs)[1:])); print('options valid; winners verified; largest annual usable-ZIP row change:',pairs[-1]); print('chart files:',[(p/f'option_{i}.png').stat().st_size for i in (1,2)])"
# bash
python3 -c "import json,pandas as pd; from pathlib import Path; p=Path('out'); o=json.loads((p/'options.json').read_text()); assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; checks={i:pd.read_csv(p/f'check_{i}.csv').set_index('fact')['value'] for i in (1,2)}; vals={i:pd.read_csv(p/f'values_{i}.csv') for i in (1,2)}; w1=vals[1].loc[vals[1]['rank'].eq(1)].iloc[0]; w2=vals[2].loc[vals[2]['rank'].eq(1)].iloc[0]; assert w1.zip_code=='11207' and int(w1.value)==31169; assert w2.zip_code=='11207' and int(w2.value)==13222; y=checks[1]; diffs={int(k.split('_')[-1]):int(v) for k,v in y.items() if k.startswith('rows_with_usable_zip_in_')}; pairs=sorted((abs(diffs[b]-diffs[a]),a,b,diffs[b]-diffs[a]) for a,b in zip(sorted(diffs),sorted(diffs)[1:])); print('options valid; winners verified; largest annual usable-ZIP row change:',pairs[-1]); print('chart files:',[(p/f'option_{i}.png').stat().st_size for i in (1,2)])"
# bash
python3 -c "import pandas as pd; print(pd.read_csv('out/values_1.csv').query('rank == 1').to_dict('records')); print(pd.read_csv('out/values_2.csv').query('rank == 1').to_dict('records'))"
# bash
python3 -c "import json,pandas as pd; from pathlib import Path; p=Path('out'); o=json.loads((p/'options.json').read_text()); assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; checks={i:pd.read_csv(p/f'check_{i}.csv').set_index('fact')['value'] for i in (1,2)}; vals={i:pd.read_csv(p/f'values_{i}.csv') for i in (1,2)}; w1=vals[1].loc[vals[1]['rank'].eq(1)].iloc[0]; w2=vals[2].loc[vals[2]['rank'].eq(1)].iloc[0]; assert int(w1.zip_code)==11207 and int(w1.value)==31169; assert int(w2.zip_code)==11207 and int(w2.value)==13222; y=checks[1]; diffs={int(k.split('_')[-1]):int(v) for k,v in y.items() if k.startswith('rows_with_usable_zip_in_')}; pairs=sorted((abs(diffs[b]-diffs[a]),a,b,diffs[b]-diffs[a]) for a,b in zip(sorted(diffs),sorted(diffs)[1:])); print('options valid; winners verified; largest annual usable-ZIP row change:',pairs[-1]); print('chart files:',[(p/f'option_{i}.png').stat().st_size for i in (1,2)])"
# bash
python3 -c "import json; from pathlib import Path; p=Path('out'); [json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; o=json.loads((p/'options.json').read_text()); assert len(o['options'])==2 and abs(sum(x['probability'] for x in o['options'])-1)<1e-9; print('plan JSON and options JSON validate; probabilities sum to 1')"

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