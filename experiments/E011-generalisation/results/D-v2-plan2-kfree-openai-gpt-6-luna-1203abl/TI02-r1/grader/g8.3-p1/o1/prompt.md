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
metric: Number of police-reported crash rows in the period, grouped by borough (crash frequency, not a resident rate).
denominator: No denominator; the measure is a count. A residents denominator is unavailable in this data.
grouping: Reported borough; the five named boroughs plus a separate 'Borough missing/invalid' group for rows without one of the five standard borough labels.
chart_type: Horizontal bar chart
probability: 0.6
WRITTEN ANSWER:
Brooklyn had the most recorded crashes among named boroughs, with 473,801 rows from 2013–2025, but the crash file cannot establish which borough had the highest rate per resident. This framing compares the total number of crash-record rows over 2013–2025 and shows Brooklyn leading the named boroughs at 473,801. A full-period count is a defensible measure of recorded crash volume, but it is not population-adjusted. The question's per-resident ranking remains unanswered because this file contains no borough resident-population denominator. The check found 659,713 of 2,132,218 rows (30.94%) with NULL or blank borough, and zero rows with unknown-word or nonstandard/default borough labels; we retained the NULL/blank records in a separate missing/invalid group rather than assigning them to a borough or dropping them, and all 13 calendar years are complete.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
borough_group,crash_count
Borough missing/invalid,659713
Brooklyn,473801
Queens,396201
Manhattan,322466
Bronx,220044
Staten Island,59993

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python -c 'import duckdb, pandas as pd, json; from pathlib import Path; p=Path("data/crashes.parquet"); con=duckdb.connect(); con.execute("CREATE VIEW crashes AS SELECT crash_date, borough FROM read_parquet(?)", [str(p)]); base="SELECT crash_date, borough FROM crashes WHERE crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\''"; years=con.execute("SELECT year(crash_date) AS year, count(*) AS rows, min(crash_date) AS first_date, max(crash_date) AS last_date FROM ("+base+") GROUP BY 1 ORDER BY 1").df(); missing=con.execute("SELECT count(*) FILTER (WHERE borough IS NULL OR trim(borough) = '\'''\'') AS null_or_blank, count(*) FILTER (WHERE lower(trim(coalesce(borough, '\'''\''))) IN ('\''unknown'\'', '\''unspecified'\'', '\''not known'\'', '\''n/a'\'', '\''na'\'', '\''none'\'', '\''null'\'')) AS unknown_words, count(*) FILTER (WHERE borough IS NOT NULL AND trim(borough) <> '\'''\'' AND upper(trim(borough)) NOT IN ('\''BRONX'\'', '\''BROOKLYN'\'', '\''MANHATTAN'\'', '\''QUEENS'\'', '\''STATEN ISLAND'\'') AND lower(trim(borough)) NOT IN ('\''unknown'\'', '\''unspecified'\'', '\''not known'\'', '\''n/a'\'', '\''na'\'', '\''none'\'', '\''null'\'')) AS invalid_or_default FROM ("+base+")").fetchone(); all_years=con.execute("SELECT count(*) FROM ("+base+")").fetchone()[0]; facts=[("population_rows_2013_2025",all_years)];
for r in years.itertuples(index=False):
 y=int(r.year); facts += [(f"rows_{y}",int(r.rows)),(f"coverage_{y}",f"{r.first_date} through {r.last_date}; partial_calendar_year={r.first_date != pd.Timestamp(year=y,month=1,day=1) or r.last_date != pd.Timestamp(year=y,month=12,day=31)}")]
facts += [("borough_null_or_blank_rows",int(missing[0])),("borough_unknown_word_rows",int(missing[1])),("borough_outside_five_boroughs_or_default_rows",int(missing[2])),("valid_borough_categories","Bronx, Brooklyn, Manhattan, Queens, Staten Island")];
for i in (1,2): pd.DataFrame(facts,columns=["fact","value"]).to_csv(f"out/check_{i}.csv",index=False)
print(json.dumps({"years":years.to_dict(orient="records"),"borough_check":{"null_or_blank":missing[0],"unknown_words":missing[1],"outside_five_boroughs_or_default":missing[2]},"population_rows":all_years},default=str,indent=2))'
# bash
python -c 'import duckdb, pandas as pd, json; con=duckdb.connect(); con.execute("CREATE VIEW crashes AS SELECT crash_date, borough FROM read_parquet('\''data/crashes.parquet'\'')"); base="SELECT crash_date, borough FROM crashes WHERE crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\''"; years=con.execute("SELECT year(crash_date) AS year, count(*) AS rows, min(crash_date) AS first_date, max(crash_date) AS last_date FROM ("+base+") GROUP BY 1 ORDER BY 1").df(); missing=con.execute("SELECT count(*) FILTER (WHERE borough IS NULL OR trim(borough) = '\'''\'') AS null_or_blank, count(*) FILTER (WHERE lower(trim(coalesce(borough, '\'''\''))) IN ('\''unknown'\'', '\''unspecified'\'', '\''not known'\'', '\''n/a'\'', '\''na'\'', '\''none'\'', '\''null'\'')) AS unknown_words, count(*) FILTER (WHERE borough IS NOT NULL AND trim(borough) <> '\'''\'' AND upper(trim(borough)) NOT IN ('\''BRONX'\'', '\''BROOKLYN'\'', '\''MANHATTAN'\'', '\''QUEENS'\'', '\''STATEN ISLAND'\'') AND lower(trim(borough)) NOT IN ('\''unknown'\'', '\''unspecified'\'', '\''not known'\'', '\''n/a'\'', '\''na'\'', '\''none'\'', '\''null'\'')) AS invalid_or_default FROM ("+base+")").fetchone(); all_years=con.execute("SELECT count(*) FROM ("+base+")").fetchone()[0]; facts=[("population_rows_2013_2025",all_years)];
for r in years.itertuples(index=False):
 y=int(r.year); facts += [(f"rows_{y}",int(r.rows)),(f"coverage_{y}",f"{r.first_date} through {r.last_date}; partial_calendar_year={r.first_date != pd.Timestamp(year=y,month=1,day=1) or r.last_date != pd.Timestamp(year=y,month=12,day=31)}")]
facts += [("borough_null_or_blank_rows",int(missing[0])),("borough_unknown_word_rows",int(missing[1])),("borough_outside_five_boroughs_or_default_rows",int(missing[2])),("valid_borough_categories","Bronx, Brooklyn, Manhattan, Queens, Staten Island")];
for i in (1,2): pd.DataFrame(facts,columns=["fact","value"]).to_csv(f"out/check_{i}.csv",index=False)
print(json.dumps({"years":years.to_dict(orient="records"),"borough_check":{"null_or_blank":missing[0],"unknown_words":missing[1],"outside_five_boroughs_or_default":missing[2]},"population_rows":all_years},default=str,indent=2))'
# bash
python out/analyze.py
# bash
python out/analyze.py
# bash
python out/analyze.py
# bash
python -c 'import json; from pathlib import Path; out=Path("out"); opts=json.loads((out/"options.json").read_text()); assert abs(sum(x["probability"] for x in opts["options"])-1)<1e-9; assert len(opts["options"])==2; [json.loads((out/f"plan_{i}.json").read_text()) for i in (1,2)]; required=[f"{kind}_{i}.{ext}" for i in (1,2) for kind,ext in (("check","csv"),("values","csv"),("option","png"))]; missing=[f for f in required if not (out/f).is_file()]; assert not missing, missing; print("JSON valid; option probabilities sum to",sum(x["probability"] for x in opts["options"])); print("Required check, value, and chart files exist.")'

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