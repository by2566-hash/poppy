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

QUESTION ASKED: Where in New York City are crashes rising the fastest?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Percent change in reported crash count from 2024 to 2025
denominator: ZIP code's 2024 reported crash count; non-null ZIP codes with at least 100 crashes in both years
grouping: ZIP code (top 10 eligible ZIP codes by percentage increase)
chart_type: Horizontal bar chart
probability: 0.25
WRITTEN ANSWER:
Among ZIP codes with at least 100 reported crashes in both years, 11216 had the fastest percentage increase, from 323 in 2024 to 635 in 2025 (+96.6%). This gives a neighborhood-scale view of where crash counts rose fastest in relative terms; ZIP code 11216 had the largest percentage gain among the eligible ZIP codes. The 100-crash cutoff in each year reduces small-baseline swings, but the dataset has no traffic or population denominator and ZIP codes are only a geographic proxy.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
location,crashes_2024,crashes_2025,change,percent_change
11216,323,635,312,96.59442724458205
10025,230,394,164,71.30434782608695
10024,141,232,91,64.53900709219859
11357,161,244,83,51.5527950310559
11356,188,278,90,47.87234042553192
11213,539,796,257,47.680890538033395
10031,251,366,115,45.81673306772908
11354,452,656,204,45.13274336283186
10014,218,302,84,38.53211009174312
11238,406,550,144,35.467980295566505

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 -c "import duckdb; print(duckdb.__version__)"
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; print(c.execute(f\"SELECT min(crash_date), max(crash_date), count(*), count(DISTINCT year(crash_date)) FROM read_parquet('{p}')\").fetchall()); print(c.execute(f\"SELECT year(crash_date) yr, count(*) n, min(crash_date), max(crash_date) FROM read_parquet('{p}') GROUP BY yr ORDER BY yr\").fetchdf().to_string(index=False))"
# bash
ls
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; print(c.execute(f\"SELECT min(crash_date), max(crash_date), count(*), count(DISTINCT year(crash_date)) FROM read_parquet('{p}')\").fetchall()); print(c.execute(f\"SELECT year(crash_date) yr, count(*) n, min(crash_date), max(crash_date) FROM read_parquet('{p}') GROUP BY yr ORDER BY yr\").fetchdf().to_string(index=False))"
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; q=f\"SELECT year(crash_date) yr, coalesce(borough,'(Unknown)') geo, count(*) crashes FROM read_parquet('{p}') WHERE crash_date >= DATE '2022-01-01' AND crash_date < DATE '2026-01-01' GROUP BY 1,2 ORDER BY 2,1\"; print(c.execute(q).fetchdf().to_string(index=False)); q2=f\"SELECT zip_code, count(*) FILTER (WHERE year(crash_date)=2022) y22, count(*) FILTER (WHERE year(crash_date)=2023) y23, count(*) FILTER (WHERE year(crash_date)=2024) y24, count(*) FILTER (WHERE year(crash_date)=2025) y25 FROM read_parquet('{p}') WHERE year(crash_date) BETWEEN 2022 AND 2025 GROUP BY zip_code HAVING count(*) FILTER (WHERE year(crash_date)=2022)>=200 AND count(*) FILTER (WHERE year(crash_date)=2025)>=200 ORDER BY ((count(*) FILTER (WHERE year(crash_date)=2025))::DOUBLE / nullif(count(*) FILTER (WHERE year(crash_date)=2022),0)-1) DESC LIMIT 20\"; print(c.execute(q2).fetchdf().to_string(index=False))"
# bash
python3 -c "import duckdb; d=duckdb.connect().execute(\"SELECT year(crash_date) yr, borough, count(*) n FROM read_parquet('data/crashes.parquet') WHERE year(crash_date) BETWEEN 2022 AND 2025 GROUP BY 1,2 ORDER BY 2,1\").fetchdf(); print(d.to_string(index=False))"
# bash
python3 -c "import duckdb; d=duckdb.connect().execute(\"SELECT CAST(zip_code AS VARCHAR) zip, count(*) FILTER (WHERE year(crash_date)=2022) y22, count(*) FILTER (WHERE year(crash_date)=2023) y23, count(*) FILTER (WHERE year(crash_date)=2024) y24, count(*) FILTER (WHERE year(crash_date)=2025) y25 FROM read_parquet('data/crashes.parquet') WHERE year(crash_date) BETWEEN 2022 AND 2025 AND zip_code IS NOT NULL GROUP BY 1 HAVING count(*) FILTER (WHERE year(crash_date)=2024)>=100 AND count(*) FILTER (WHERE year(crash_date)=2025)>=100 ORDER BY (count(*) FILTER (WHERE year(crash_date)=2025)-count(*) FILTER (WHERE year(crash_date)=2024)) DESC LIMIT 15\").fetchdf(); print(d.to_string(index=False)); print('COUNT',len(d))"
# bash
python3 -c "import duckdb; d=duckdb.connect().execute(\"SELECT year(crash_date) yr, count(*) FILTER (WHERE borough='BRONX') bronx, count(*) FILTER (WHERE borough='BROOKLYN') brooklyn, count(*) FILTER (WHERE borough='MANHATTAN') manhattan, count(*) FILTER (WHERE borough='QUEENS') queens, count(*) FILTER (WHERE borough='STATEN ISLAND') staten_island, count(*) FILTER (WHERE borough IS NULL) unknown FROM read_parquet('data/crashes.parquet') WHERE year(crash_date) BETWEEN 2013 AND 2025 GROUP BY 1 ORDER BY 1\").fetchdf(); print(d.to_string(index=False))"
# bash
python3 -c "import duckdb; d=duckdb.connect().execute(\"SELECT year(crash_date) yr, count(*) FILTER (WHERE borough='BRONX') bronx, count(*) FILTER (WHERE borough='BROOKLYN') brooklyn, count(*) FILTER (WHERE borough='MANHATTAN') manhattan, count(*) FILTER (WHERE borough='QUEENS') queens, count(*) FILTER (WHERE borough='STATEN ISLAND') staten_island, count(*) FILTER (WHERE borough IS NULL) unknown_borough FROM read_parquet('data/crashes.parquet') WHERE year(crash_date) BETWEEN 2013 AND 2025 GROUP BY 1 ORDER BY 1\").fetchdf(); print(d.to_string(index=False))"
# bash
python3 -c "import duckdb; c=duckdb.connect(); q=\"WITH a AS (SELECT borough, count(*) FILTER(WHERE year(crash_date)=2024) n24, count(*) FILTER(WHERE year(crash_date)=2025) n25 FROM read_parquet('data/crashes.parquet') WHERE year(crash_date) BETWEEN 2024 AND 2025 AND borough IS NOT NULL GROUP BY borough) SELECT *, n25-n24 delta, 100.0*(n25-n24)/n24 pct FROM a ORDER BY pct DESC\"; print(c.execute(q).fetchdf().to_string(index=False)); q=\"WITH a AS (SELECT zip_code, count(*) FILTER(WHERE year(crash_date)=2024) n24, count(*) FILTER(WHERE year(crash_date)=2025) n25 FROM read_parquet('data/crashes.parquet') WHERE year(crash_date) BETWEEN 2024 AND 2025 AND zip_code IS NOT NULL GROUP BY zip_code) SELECT *, n25-n24 delta, 100.0*(n25-n24)/n24 pct FROM a WHERE n24>=100 AND n25>=100 ORDER BY pct DESC LIMIT 10\"; print(c.execute(q).fetchdf().to_string(index=False))"
# bash
python3 out/create_analysis.py
# bash
python3 -c "import json, pathlib; p=pathlib.Path('out'); o=json.loads((p/'options.json').read_text()); assert len(o['options'])==3; assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; assert all((p/f'option_{x[\"id\"]}.png').is_file() and (p/f'values_{x[\"id\"]}.csv').is_file() for x in o['options']); print('Valid JSON; probabilities sum to', sum(x['probability'] for x in o['options'])); print('Required charts and CSVs exist.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_MISSTREND: If crash counts by borough, ZIP code or mapped location are compared across years, the output says that the share of crashes with no borough or ZIP recorded changes over time (35.2% in 2019, 28.6% in 2024, 19.9% in 2025; 26.9% in October 2024, 18.5% in November 2024), so part of a rise in an area reflects more crashes being located rather than more crashes (all 5 boroughs have more crashes in 2025 than in 2024 while the citywide total falls from 91,316 to 85,546; 124 of 199 ZIP codes with crashes in both years rise).
- tr_TR05: If a borough filter (a per-borough comparison) is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_ZIPMISS: If a ZIP-code grouping is used, the output says that crashes with no ZIP code recorded (31.0% of crashes, 2013–2025) are left out.
- tr_TR15: Claims that crashes in an area rose sharply (e.g. doubled, a large percentage rise) are qualified where the counts are small (42 of the 211 ZIP codes with a crash in 2025 have fewer than 50 crashes that year).
- tr_TR11: The output does not call an area safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no population, traffic volume or road length by area).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_STREETNORM: If street names are compared across years that span 2021, names are normalised (trimmed) first, or the output notes that names are padded with spaces in older records (99.7% of named rows in 2020, 23.4% in 2021, 0.0% in 2022); a comparison that splits one street into padded and unpadded variants fails.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.