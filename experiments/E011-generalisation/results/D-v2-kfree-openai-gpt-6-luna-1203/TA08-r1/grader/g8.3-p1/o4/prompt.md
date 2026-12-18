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
metric: Crashes with at least one person injured or killed as a percentage of crashes with both outcomes reported
denominator: Crashes with non-null injured and killed counts, within each season, across 2013–2025
grouping: Meteorological season (Winter: Dec–Feb; Spring: Mar–May; Summer: Jun–Aug; Fall: Sep–Nov)
chart_type: Vertical bar chart
probability: 0.2
WRITTEN ANSWER:
Fall had the highest share of crashes involving injury or death at 25.84%, narrowly above summer’s 25.78% among crashes with both outcome counts reported. This answers “dangerous” as the chance that a recorded crash involves injury or death, among crashes with both outcome counts known. Fall is slightly higher than summer on this severity-share measure. It does not show the total number of harmful crashes or compare injury severity and travel exposure.

VALUES TABLE(S) BEHIND THE CHART:
[values_4.csv]
season,value,season_days,crashes,injured,killed,persons_harmed,injury_crashes,known_outcome_crashes
Winter,23.029147,1173,505415,154470.000000,756.000000,155226.000000,116390,505403
Spring,23.827061,1196,529493,170993.000000,739.000000,171732.000000,126160,529482
Summer,25.779374,1196,551829,194992.000000,974.000000,195966.000000,142256,551821
Fall,25.840835,1183,545481,187825.000000,943.000000,188768.000000,140954,545470

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls data
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; print(c.execute(f"SELECT count(*) n, min(crash_date), max(crash_date), count(distinct crash_date) FROM read_parquet(\"{p}\")").fetchall()); print(c.execute(f"SELECT CASE WHEN month(crash_date) IN (12,1,2) THEN \"Winter\" WHEN month(crash_date) IN (3,4,5) THEN \"Spring\" WHEN month(crash_date) IN (6,7,8) THEN \"Summer\" ELSE \"Fall\" END season, count(*) crashes, sum(number_of_persons_injured) injured, sum(number_of_persons_killed) killed, sum(number_of_pedestrians_injured) ped_inj, sum(number_of_pedestrians_killed) ped_kill, sum(number_of_cyclist_injured) cyc_inj, sum(number_of_cyclist_killed) cyc_kill, sum(number_of_motorist_injured) mot_inj, sum(number_of_motorist_killed) mot_kill, count(*) FILTER(WHERE number_of_persons_injured>0 OR number_of_persons_killed>0) injury_crashes FROM read_parquet(\"{p}\") GROUP BY season ORDER BY CASE season WHEN \"Winter\" THEN 1 WHEN \"Spring\" THEN 2 WHEN \"Summer\" THEN 3 ELSE 4 END").df().to_string(index=False)); print(c.execute(f"SELECT year(crash_date) y, min(crash_date), max(crash_date), count(*) n FROM read_parquet(\"{p}\") GROUP BY y ORDER BY y").df().to_string(index=False))'
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; q=\"\"\"SELECT CASE WHEN month(crash_date) IN (12,1,2) THEN 'Winter' WHEN month(crash_date) IN (3,4,5) THEN 'Spring' WHEN month(crash_date) IN (6,7,8) THEN 'Summer' ELSE 'Fall' END season, count(*) crashes, sum(number_of_persons_injured) injured, sum(number_of_persons_killed) killed, count(*) FILTER(WHERE number_of_persons_injured>0 OR number_of_persons_killed>0) injury_crashes FROM read_parquet('data/crashes.parquet') GROUP BY season ORDER BY CASE season WHEN 'Winter' THEN 1 WHEN 'Spring' THEN 2 WHEN 'Summer' THEN 3 ELSE 4 END\"\"\"; print(c.execute(q).df().to_string(index=False)); print(c.execute(\"SELECT year(crash_date) y, min(crash_date), max(crash_date), count(*) n FROM read_parquet('data/crashes.parquet') GROUP BY y ORDER BY y\").df().to_string(index=False))"
# bash
ls .
# bash
python3 -c "import duckdb; c=duckdb.connect(); q=\"\"\"WITH exposure AS (SELECT CASE WHEN month(d) IN (12,1,2) THEN 'Winter' WHEN month(d) IN (3,4,5) THEN 'Spring' WHEN month(d) IN (6,7,8) THEN 'Summer' ELSE 'Fall' END season, count(*) days FROM generate_series(DATE '2013-01-01', DATE '2025-12-31', INTERVAL 1 DAY) t(d) GROUP BY season), agg AS (SELECT CASE WHEN month(crash_date) IN (12,1,2) THEN 'Winter' WHEN month(crash_date) IN (3,4,5) THEN 'Spring' WHEN month(crash_date) IN (6,7,8) THEN 'Summer' ELSE 'Fall' END season, count(*) crashes, sum(number_of_persons_injured) injured, sum(number_of_persons_killed) killed, count(*) FILTER(WHERE number_of_persons_injured>0 OR number_of_persons_killed>0) injury_crashes FROM read_parquet('data/crashes.parquet') WHERE crash_date BETWEEN DATE '2013-01-01' AND DATE '2025-12-31' GROUP BY season) SELECT a.*, e.days, round(a.crashes::DOUBLE/e.days,2) crashes_per_day, round((a.injured+a.killed)::DOUBLE/e.days,2) harmed_per_day, round(a.killed::DOUBLE/e.days,3) deaths_per_day, round(100.0*a.injury_crashes/a.crashes,3) pct_injury_crashes, round(100.0*(a.injured+a.killed)/a.crashes,3) casualties_per_100_crashes FROM agg a JOIN exposure e USING(season) ORDER BY CASE a.season WHEN 'Winter' THEN 1 WHEN 'Spring' THEN 2 WHEN 'Summer' THEN 3 ELSE 4 END\"\"\"; print(c.execute(q).df().to_string(index=False))"
# bash
python3 -c "import duckdb; c=duckdb.connect(); q=\"\"\"WITH exposure AS (SELECT CASE WHEN month(d) IN (12,1,2) THEN 'Winter' WHEN month(d) IN (3,4,5) THEN 'Spring' WHEN month(d) IN (6,7,8) THEN 'Summer' ELSE 'Fall' END season, count(*) season_days FROM generate_series(DATE '2013-01-01', DATE '2025-12-31', INTERVAL 1 DAY) t(d) GROUP BY season), agg AS (SELECT CASE WHEN month(crash_date) IN (12,1,2) THEN 'Winter' WHEN month(crash_date) IN (3,4,5) THEN 'Spring' WHEN month(crash_date) IN (6,7,8) THEN 'Summer' ELSE 'Fall' END season, count(*) crashes, sum(number_of_persons_injured) injured, sum(number_of_persons_killed) killed, count(*) FILTER(WHERE number_of_persons_injured>0 OR number_of_persons_killed>0) injury_crashes FROM read_parquet('data/crashes.parquet') WHERE crash_date BETWEEN DATE '2013-01-01' AND DATE '2025-12-31' GROUP BY season) SELECT a.*, e.season_days, round(a.crashes::DOUBLE/e.season_days,2) crashes_per_day, round((a.injured+a.killed)::DOUBLE/e.season_days,2) harmed_per_day, round(a.killed::DOUBLE/e.season_days,3) deaths_per_day, round(100.0*a.injury_crashes/a.crashes,3) pct_injury_crashes, round(100.0*(a.injured+a.killed)/a.crashes,3) casualties_per_100_crashes FROM agg a JOIN exposure e USING(season) ORDER BY CASE a.season WHEN 'Winter' THEN 1 WHEN 'Spring' THEN 2 WHEN 'Summer' THEN 3 ELSE 4 END\"\"\"; print(c.execute(q).df().to_string(index=False))"
# bash
python3 -c "import duckdb; c=duckdb.connect(); print(c.execute(\"SELECT count(*) FILTER (WHERE number_of_persons_injured IS NULL) null_inj, count(*) FILTER (WHERE number_of_persons_killed IS NULL) null_killed FROM read_parquet('data/crashes.parquet') WHERE crash_date BETWEEN DATE '2013-01-01' AND DATE '2025-12-31'\").fetchall())"
# bash
python3 -c "import duckdb; c=duckdb.connect(); print(c.execute(\"SELECT count(*) FILTER (WHERE number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL) missing_any FROM read_parquet('data/crashes.parquet') WHERE crash_date BETWEEN DATE '2013-01-01' AND DATE '2025-12-31'\").fetchall()); print(c.execute(\"SELECT CASE WHEN month(crash_date) IN (12,1,2) THEN 'Winter' WHEN month(crash_date) IN (3,4,5) THEN 'Spring' WHEN month(crash_date) IN (6,7,8) THEN 'Summer' ELSE 'Fall' END season, count(*) FILTER(WHERE number_of_persons_injured IS NOT NULL AND number_of_persons_killed IS NOT NULL) known_crashes, count(*) FILTER(WHERE number_of_persons_injured>0 OR number_of_persons_killed>0) injured_crashes FROM read_parquet('data/crashes.parquet') WHERE crash_date BETWEEN DATE '2013-01-01' AND DATE '2025-12-31' GROUP BY season ORDER BY season\").df().to_string(index=False))"
# bash
python3 -c "for name,num,den in [('Winter',116396,505403),('Spring',126166,529482),('Summer',142259,551821),('Fall',140957,545470)]: print(name, num/den*100)"
# bash
python3 generate_options.py
# bash
python3 -c "import duckdb; c=duckdb.connect(); print(c.execute(\"SELECT count(*) FILTER(WHERE (number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL) AND (number_of_persons_injured>0 OR number_of_persons_killed>0)) AS incomplete_harm, count(*) FILTER(WHERE (number_of_persons_injured IS NULL OR number_of_persons_killed IS NULL) AND (number_of_persons_injured=0 OR number_of_persons_killed=0)) AS incomplete_with_zero FROM read_parquet('data/crashes.parquet') WHERE crash_date BETWEEN DATE '2013-01-01' AND DATE '2025-12-31'\").fetchall())"
# bash
python3 generate_options.py
# bash
python3 -c "import json, pathlib; p=pathlib.Path('out'); o=json.loads((p/'options.json').read_text()); assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; assert all((p/f\"option_{x['id']}.png\").is_file() and (p/f\"values_{x['id']}.csv\").is_file() for x in o['options']); print('valid JSON; probabilities sum to',sum(x['probability'] for x in o['options'])); print('all chart and values files present')"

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