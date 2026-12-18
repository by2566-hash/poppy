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

QUESTION ASKED: Has alcohol-related crashing gone down in NYC?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual percentage of all police-reported crashes with at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5 exactly equal to Alcohol Involvement
denominator: All police-reported NYC motor-vehicle crash rows in the same calendar year
grouping: Calendar year of crash_date, 2013-2025 inclusive (complete calendar years)
chart_type: line chart
probability: 0.5
WRITTEN ANSWER:
The recorded-alcohol share rose from 0.78% of crashes in 2013 to 1.99% in 2025 (after peaking at 2.03% in 2024), so it did not go down over the full period. For full calendar years 2013–2025, this divides crash rows with an exact Alcohol Involvement match in any of the five contributing_factor_vehicle fields by all police-reported NYC crash rows in that year; the share rose from 0.78% in 2013 to 1.99% in 2025 and peaked at 2.03% in 2024. This is defensible for comparing the recorded alcohol-tagged share while accounting for the number of all reported crashes. It leaves unanswered whether the actual number or population risk of alcohol-related crashes declined, because factor labels are incomplete and the denominator is reported crashes rather than road use or exposure. The check excluded partial 2012 (100,545 rows) and 2026 (36,424 rows), retained all rows in the denominator and treated missing/Unspecified factor slots as non-affirmative unless another slot matched, and found contributing_factor_vehicle_1 missing/Unspecified/impossible in 58.6% of 2013 rows, 21.8% of 2017 rows, and 26.4% of 2025 rows (fields 2–5 were more often missing); moreover, all-crash rows fell by 98,568 from 211,486 in 2019 to 112,918 in 2020, so the rise in share across those years can reflect the denominator drop rather than the alcohol-crash count, and changing factor recording can also affect comparisons.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,recorded_alcohol_crashes,all_crashes,percent_of_crashes
2013,1593.0,203742,0.7818711900344554
2014,1931.0,206046,0.9371693699465168
2015,1928.0,217708,0.8855898726734892
2016,2769.0,229833,1.2047878242027907
2017,2675.0,231007,1.1579735679005398
2018,2419.0,231564,1.044635608298354
2019,2247.0,211486,1.0624816772741459
2020,1627.0,112918,1.4408685949095803
2021,1787.0,110558,1.6163461712404348
2022,1857.0,103887,1.7875191313638858
2023,1846.0,96607,1.9108346186094176
2024,1854.0,91316,2.0303123220465196
2025,1705.0,85546,1.9930797465690973

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 -c 'import duckdb; print(duckdb.__version__)'
# bash
python3 -c 'import duckdb, json; p="data/crashes.parquet"; con=duckdb.connect(); con.execute("SET threads=4"); print("dates", con.execute(f"SELECT min(crash_date), max(crash_date), count(*) FROM read_parquet(\"{p}\")").fetchall()); print("years", con.execute(f"SELECT year(crash_date) y, min(crash_date), max(crash_date), count(*) n FROM read_parquet(\"{p}\") GROUP BY y ORDER BY y").fetchall()); cols=[f"contributing_factor_vehicle_{i}" for i in range(1,6)]; print("values"); print(json.dumps(con.execute("SELECT c, v, count(*) n FROM read_parquet(?) t, UNNEST(?) u(v) CROSS JOIN UNNEST(?) AS x(c) GROUP BY c,v ORDER BY c,n DESC", [p, cols, cols]).fetchall(), default=str))'
# bash
python3 -c 'import duckdb; p="data/crashes.parquet"; c=duckdb.connect(); cols=[f"contributing_factor_vehicle_{i}" for i in range(1,6)]; q=" UNION ALL ".join(f"SELECT \"{x}\" AS val FROM read_parquet(?) WHERE crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\''' for x in cols); print(c.execute("SELECT val, count(*) FROM ("+q+") GROUP BY val ORDER BY count(*) DESC", [p]*5).fetchall())'
# bash
python3 -c 'import duckdb; c=duckdb.connect(); d=c.execute("SELECT contributing_factor_vehicle_1, contributing_factor_vehicle_2, contributing_factor_vehicle_3, contributing_factor_vehicle_4, contributing_factor_vehicle_5 FROM read_parquet(\"data/crashes.parquet\") WHERE year(crash_date) BETWEEN 2013 AND 2025").fetchdf(); print(d.stack(dropna=False).value_counts(dropna=False).to_string())'
# bash
python3 out/data_check.py
# bash
python3 -c 'import pandas as pd; d=pd.read_csv("out/check_1.csv"); d=d[d.fact.str.contains("rows_|alcohol_in_any|missing_share|largest_neighboring|excluded_partial")]; print(d.to_string(index=False))'
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import json, pathlib; paths=[pathlib.Path("out/options.json"), pathlib.Path("out/plan_1.json"), pathlib.Path("out/plan_2.json")]; [json.loads(p.read_text()) for p in paths]; print("JSON valid"); o=json.loads(paths[0].read_text()); print("probability sum", sum(x["probability"] for x in o["options"])); print("option count", len(o["options"]))'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Alcohol Involvement' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers drink and drive.
- tr_TR06: If alcohol-related counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR15: Claims that deaths in alcohol-cited crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (2–15 per year, 2013–2025).
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.