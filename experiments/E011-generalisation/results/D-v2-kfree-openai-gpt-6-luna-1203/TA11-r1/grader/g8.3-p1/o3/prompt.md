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
metric: Crashes with at least one death per 1,000 crash records
denominator: All borough-identified crash records in that borough
grouping: Borough
chart_type: Horizontal bar chart
probability: 0.3
WRITTEN ANSWER:
Staten Island has 1.575 fatal crashes per 1,000 crash records, the highest borough rate in the data. This framing answers which borough has the greatest frequency of fatal crashes among its recorded crashes: Staten Island is highest at 1.575 per 1,000, based on 104 fatal-crash records. It is a defensible comparison of crash-level fatality frequency, but the absence of traffic exposure means it does not establish overall fatality risk per trip or distance traveled.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
borough,crashes,fatal_crashes,fatal_crashes_per_1000
QUEENS,422409,576,1.363607
MANHATTAN,348485,382,1.096173
BRONX,234088,318,1.358463
BROOKLYN,506806,721,1.422635
STATEN ISLAND,66024,104,1.575185

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; print(c.execute('select count(*), min(crash_date), max(crash_date) from read_parquet(?)',[p]).fetchall()); print(c.execute(\"select borough, count(*) crashes, sum(number_of_persons_injured) injured, sum(number_of_persons_killed) killed, sum(case when number_of_persons_injured>0 or number_of_persons_killed>0 then 1 else 0 end) injury_or_fatal_crashes, sum(case when number_of_persons_killed>0 then 1 else 0 end) fatal_crashes from read_parquet(?) group by borough order by crashes desc nulls last\",[p]).fetchdf().to_string(index=False))"
# bash
python3 -c "import duckdb; c=duckdb.connect(); print(c.execute(\"with b as (select borough, count(*) crashes, sum(case when number_of_persons_injured>0 or number_of_persons_killed>0 then 1 else 0 end) casualty_crashes, sum(case when number_of_persons_killed>0 then 1 else 0 end) fatal_crashes, sum(number_of_persons_injured) injured, sum(number_of_persons_killed) killed from read_parquet('data/crashes.parquet') where borough is not null group by borough) select *, round(100.0*casualty_crashes/crashes,3) casualty_pct, round(1000.0*fatal_crashes/crashes,3) fatal_per_1000, round(1000.0*(injured+killed)/crashes,3) casualties_per_1000 from b order by borough\").fetchdf().to_string(index=False))"
# bash
python3 .generate_crash_options.py
# bash
python3 -c "import json; from pathlib import Path; p=Path('out'); d=json.loads((p/'options.json').read_text()); assert len(d['options']) == 3; assert abs(sum(o['probability'] for o in d['options'])-1)<1e-9; print('valid JSON; probabilities sum to', sum(o['probability'] for o in d['options'])); print('\n'.join(sorted(x.name for x in p.iterdir())))"
# bash
python3 -c "import duckdb; c=duckdb.connect(); print(c.execute(\"select min(crash_date), max(crash_date), count(*) from read_parquet('data/crashes.parquet') where borough is not null\").fetchall())"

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