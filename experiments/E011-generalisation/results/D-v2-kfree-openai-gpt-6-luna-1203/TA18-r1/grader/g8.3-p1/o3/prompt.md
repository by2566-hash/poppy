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

QUESTION ASKED: Are crashes in Manhattan becoming less deadly since 2013? Make a chart and give a conclusion.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Fatal crashes per 10,000 reported crashes
denominator: All Manhattan crash records in that calendar year
grouping: Calendar year, 2013–2025
chart_type: Line chart
probability: 0.3
WRITTEN ANSWER:
Fatal crashes increased from 9.38 per 10,000 reported crashes in 2013 to 23.43 in 2025, about 2.5 times as high. This framing answers whether a crash was more likely to involve at least one death, and the chart shows that fatal crashes made up a larger share of reported Manhattan crashes in 2025 than in 2013. It is defensible as an incidence measure, but it does not capture the number of people killed in each fatal crash or the total number of deaths.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,fatal_crashes_per_10000_crashes,fatal_crashes,crashes
2013,9.379058,39,41582
2014,8.480737,35,41270
2015,5.173062,22,42528
2016,9.424287,34,36077
2017,8.182791,26,31774
2018,6.366994,20,31412
2019,9.024931,24,26593
2020,19.345924,21,10855
2021,21.868439,25,11432
2022,19.185853,23,11988
2023,22.836843,27,11823
2024,23.523481,28,11903
2025,23.433366,31,13229

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
pwd && ls
# bash
python -c "import duckdb,pandas,matplotlib; print('duckdb',duckdb.__version__,'pandas',pandas.__version__,'matplotlib',matplotlib.__version__)"
# bash
ls
# bash
python -c "import duckdb; p='data/crashes.parquet'; print(duckdb.sql(f\"select min(crash_date), max(crash_date), count(*) from read_parquet('{p}')\").df().to_string(index=False)); print(duckdb.sql(f\"select extract(year from crash_date) year, count(*) crashes, sum(number_of_persons_killed) deaths, sum((number_of_persons_killed>0)::int) fatal_crashes from read_parquet('{p}') where borough='MANHATTAN' and crash_date >= DATE '2013-01-01' group by year order by year\").df().to_string(index=False))"
# bash
python -c "import duckdb; p='data/crashes.parquet'; print(duckdb.sql(f\"select extract(year from crash_date) as yr, count(*) as crashes, sum(number_of_persons_killed) as deaths, sum((number_of_persons_killed>0)::int) as fatal_crashes from read_parquet('{p}') where borough='MANHATTAN' and crash_date >= DATE '2013-01-01' group by yr order by yr\").df().to_string(index=False))"
# bash
python out/generate.py
# bash
python -c "import json,pathlib,pandas as pd; o=pathlib.Path('out'); data=json.loads((o/'options.json').read_text()); assert len(data['options'])==4; assert abs(sum(x['probability'] for x in data['options'])-1)<1e-9; [(lambda i: (None if (o/f'option_{i}.png').is_file() and (o/f'values_{i}.csv').is_file() else (_ for _ in ()).throw(AssertionError(f'missing output {i}'))))(i) for i in range(1,5)]; d=[pd.read_csv(o/f'values_{i}.csv') for i in range(1,5)]; assert all(len(x)==13 and x.year.iloc[0]==2013 and x.year.iloc[-1]==2025 for x in d); print('Validated JSON, probability sum, and 4 chart/CSV pairs; complete-year range:',d[0].year.iloc[0],'-',d[0].year.iloc[-1]); print('Endpoints: deaths',d[0].deaths.iloc[0],d[0].deaths.iloc[-1],'; deaths/10k',round(d[1].deaths_per_10000_crashes.iloc[0],2),round(d[1].deaths_per_10000_crashes.iloc[-1],2),'; fatal crashes/10k',round(d[2].fatal_crashes_per_10000_crashes.iloc[0],2),round(d[2].fatal_crashes_per_10000_crashes.iloc[-1],2),'; deaths/fatal crash',d[3].deaths_per_fatal_crash.iloc[0],d[3].deaths_per_fatal_crash.iloc[-1])"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR05: If a borough filter (borough = 'MANHATTAN') is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR15: Claims that deaths in Manhattan changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (20–39 per year, 2013–2025).
- tr_TR07: The output does not present the open-data death counts as the official NYC toll; the written output (answer, interpretation or declared framing fields) ties them to this data in any wording (reported, recorded, police-reported crashes, in this dataset). A qualification only inside the chart image does not count.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.