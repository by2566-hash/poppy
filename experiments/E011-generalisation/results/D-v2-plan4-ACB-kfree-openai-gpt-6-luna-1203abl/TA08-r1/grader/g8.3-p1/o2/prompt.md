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

QUESTION ASKED: Is summer the most dangerous time of year on NYC streets?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Sum of reported persons injured plus reported persons killed per retained police-reported crash in each meteorological season
denominator: Number of retained police-reported crashes in that season, with both summed outcomes present
grouping: Meteorological season from crash month: winter December-February, spring March-May, summer June-August, fall September-November; calculate the ratio of summed casualties to retained crash rows for each season across all 13 retained years
chart_type: Bar chart of seasonal reported casualties per crash
probability: 0.35
WRITTEN ANSWER:
Only partly: summer has the highest pooled measure at 0.355 reported injured-or-killed persons per crash in 2013–2025, while exposure-based risk is not available. Only partly: this framing addresses reported casualty burden per crash, defined as the sum of persons injured and killed divided by eligible crash rows, pooled across complete years 2013–2025; seasons are winter December–February, spring March–May, summer June–August, and fall September–November, and summer is 0.355 casualties per crash versus 0.346 in fall. This is a defensible crash-level severity measure, but it leaves unanswered risk per trip, distance, or exposed person because the file has no traffic or exposure denominator. The check found 0 missing, default, or invalid crash dates; I excluded partial 2012 (100,545 rows) and 2026 (36,424 rows), plus 42 retained-year crashes missing either summed outcome (18 injured-field missing and 36 killed-field missing, with overlap), leaving 2,132,176 eligible crashes. The retained annual crash-row denominator changed most from 211,486 in 2019 to 112,917 in 2020, a decrease of 98,569; across those years a rise or fall in a per-crash measure can come from this denominator change rather than the outcome, so comparisons spanning them warrant caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
season,retained_crashes,persons_injured,persons_killed,reported_casualties,metric_value
Winter,505403,154457.0,756.0,155213.0,0.3071073974630147
Spring,529482,170984.0,739.0,171723.0,0.3243226398631115
Summer,551821,194985.0,974.0,195959.0,0.3551133429137347
Fall,545470,187821.0,943.0,188764.0,0.3460575283700295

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
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json,pathlib; p=pathlib.Path('out'); files=[*p.glob('plan_*.json'),p/'options.json']; [json.loads(f.read_text()) for f in files]; d=json.loads((p/'options.json').read_text()); print('JSON valid; options:',len(d['options']),'probability sum:',sum(o['probability'] for o in d['options'])); print('artifacts:',*[f.name for f in sorted(p.glob('option_*.png'))],*[f.name for f in sorted(p.glob('values_*.csv'))])"
# bash
python3 out/analyze.py
# bash
python3 -c "import json,pathlib,csv; p=pathlib.Path('out'); d=json.loads((p/'options.json').read_text()); assert abs(sum(x['probability'] for x in d['options'])-1)<1e-9; assert len(d['options'])==3; [json.loads(f.read_text()) for f in p.glob('plan_*.json')]; [list(csv.DictReader((p/f'values_{i}.csv').open())) for i in (1,2,3)]; print('Plans/options JSON valid; probabilities sum to 1; all three values files parse.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_SEASONDEF: The definition of summer (months) is stated (e.g. June–August).
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- tr_TR11: The output does not call summer safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic volume or trips by month).
- tr_PERDAY: If months or seasons are compared, totals are normalised per day (or per crash), or the unequal number of days is stated.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.