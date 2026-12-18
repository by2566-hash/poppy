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

QUESTION ASKED: Is Staten Island the safest borough in New York City?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Percentage of eligible reported crash rows with at least one person injured or killed (number_of_persons_injured + number_of_persons_killed > 0)
denominator: Eligible police-reported crash rows in the borough in 2013-2025 with nonmissing values in both person outcome columns
grouping: Five standardized boroughs plus Unspecified for NULL borough
chart_type: Horizontal bar chart
probability: 0.44
WRITTEN ANSWER:
This data answers only part of the safety question: Staten Island's 22.45% share of eligible reported crashes involving injury or death is the second-lowest among the five boroughs, above Manhattan's 19.52%, so this measure does not identify Staten Island as lowest. Only partly answerable: for complete years 2013-2025, the chart groups police-reported crashes into the five standardized boroughs plus Unspecified for NULL borough, and shows the share with at least one person injured or killed, defined as injured plus killed greater than zero, among rows with both counts present; Staten Island is at 22.45%. This is a defensible crash-level harm share, but it leaves overall safety per resident, road user, trip, or vehicle-mile unanswered because the file has no exposure denominator. The partial 2012 (July-December) and 2026 (January-June 11) years, containing 136,969 records, were excluded; 42 of 2,132,218 selected-year crash rows before outcome filtering (0.002%) missing an outcome count were excluded, while 659,702 eligible rows (30.9%) with NULL borough were kept as Unspecified; no blank, sentinel, or nonstandard borough labels were found. Annual eligible row counts changed most from 211,486 in 2019 to 112,917 in 2020, a drop of 98,569; across those years a rise or fall in this row-denominator measure could come from the denominator shift rather than the outcome, so compare years with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
borough,numerator,denominator,metric,metric_name,metric_label
Bronx,56763,220035,25.79725952689345,Crash records with at least one person injured or killed,Share of crash records (%)
Brooklyn,126209,473794,26.637948137798283,Crash records with at least one person injured or killed,Share of crash records (%)
Manhattan,62940,322459,19.518760524593823,Crash records with at least one person injured or killed,Share of crash records (%)
Queens,96188,396194,24.278005219665115,Crash records with at least one person injured or killed,Share of crash records (%)
Staten Island,13468,59992,22.44965995466062,Crash records with at least one person injured or killed,Share of crash records (%)
Unspecified,170192,659702,25.798314996771268,Crash records with at least one person injured or killed,Share of crash records (%)

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/analyze.py
# bash
python out/analyze.py
# bash
python out/data_check.py
# bash
python -c "import json,pathlib,csv; p=pathlib.Path('out'); [json.loads(x.read_text()) for x in [p/'plan_1.json',p/'plan_2.json',p/'plan_3.json',p/'options.json']]; opts=json.loads((p/'options.json').read_text())['options']; assert len(opts)==3 and abs(sum(o['probability'] for o in opts)-1)<1e-9; [list(csv.DictReader((p/f'values_{i}.csv').open())) for i in range(1,4)]; print('JSON, probabilities, and plotted CSVs validated')" && git diff --check && git status --short
# bash
python -c "import json,pathlib,csv; p=pathlib.Path('out'); [json.loads(x.read_text()) for x in [p/'plan_1.json',p/'plan_2.json',p/'plan_3.json',p/'options.json']]; opts=json.loads((p/'options.json').read_text())['options']; assert len(opts)==3 and abs(sum(o['probability'] for o in opts)-1)<1e-9; [list(csv.DictReader((p/f'values_{i}.csv').open())) for i in range(1,4)]; print('JSON, probabilities, and plotted CSVs validated')"
# bash
python -c "import json,pathlib,csv,math; p=pathlib.Path('out'); plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in range(1,4)]; opts=json.loads((p/'options.json').read_text())['options']; assert len(opts)==3 and abs(sum(o['probability'] for o in opts)-1)<1e-9; [assertion for assertion in []]; rows={i:list(csv.DictReader((p/f'values_{i}.csv').open())) for i in range(1,4)}; assert all(len(rows[i])==6 and (p/f'option_{i}.png').is_file() for i in range(1,4)); assert all(math.isclose(float(r['metric']),100*int(r['numerator'])/int(r['denominator']) if i<3 else int(r['numerator'])/int(r['denominator']),rel_tol=1e-12) for i in range(1,4) for r in rows[i]); print('All plans/options parse; each chart and six-group values file exist; plotted metrics match CSV counts; probabilities sum to 1.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR05: If a borough filter (a per-borough comparison) is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_TR11: The output does not call Staten Island (or any borough) safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no population, traffic volume or vehicle-miles by borough).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.