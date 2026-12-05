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
metric: Sum of number_of_persons_injured plus number_of_persons_killed, divided by calendar days in that season across complete years 2013-2025 (recorded persons injured or killed per calendar day)
denominator: Calendar days belonging to each meteorological season within complete calendar years 2013-2025
grouping: Meteorological season from crash_date month: winter (December-February), spring (March-May), summer (June-August), fall (September-November)
chart_type: bar chart
probability: 0.35
WRITTEN ANSWER:
Only partly: recorded injuries plus deaths were highest in summer at 163.85 persons per calendar day, compared with 159.56 in fall. Only partly: this measures the sum of number_of_persons_injured and number_of_persons_killed divided by the calendar days assigned to winter (December-February), spring (March-May), summer (June-August), and fall (September-November) across complete years 2013-2025, using crashes with both counts recorded; summer is 163.85 per day, compared with fall's 159.56. This is a defensible human-harm measure because it counts people recorded as injured or killed rather than treating every crash as equally consequential, though it combines the two outcomes. It does not establish overall danger because it does not adjust for travel exposure, distinguish injury severity, or include unreported crashes. The check found partial 2012 (100,545 rows, July 1-December 31) and 2026 (36,424 rows, January 1-June 11), excluded; of 2,132,218 rows in 2013-2025, 42 (0.0020%) were excluded for missing either required count (18 missing injury counts and 36 missing death counts, with overlap), while no date or season-group quality issues were found.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
season,numerator,eligible_crash_rows,calendar_days,metric_per_calendar_day
Winter,155213,505403,1173,132.32139812446718
Spring,171723,529482,1196,143.58110367892976
Summer,195959,551821,1196,163.8453177257525
Fall,188764,545470,1183,159.56382079459001

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python -c 'import duckdb; p="./data/crashes.parquet"; c=duckdb.connect(); print(c.execute("SELECT EXTRACT(year FROM crash_date)::INT AS yr, COUNT(*) AS rows, MIN(crash_date) AS first_date, MAX(crash_date) AS last_date FROM read_parquet(?) WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr", [p]).df().to_string(index=False)); print("null_date_rows", c.execute("SELECT COUNT(*) FROM read_parquet(?) WHERE crash_date IS NULL", [p]).fetchone()[0])'
# bash
python -c 'import duckdb, pandas as pd, json; from pathlib import Path
p="./data/crashes.parquet"; out=Path("./out"); con=duckdb.connect(); years=list(range(2013,2026)); yr="EXTRACT(year FROM crash_date)::INT"; base=f"read_parquet(\u0027{p}\u0027)"; rows=[]
def add(f,v): rows.append({"fact":f,"value":str(v)})
coverage=con.execute(f"SELECT {yr} y, COUNT(*) n, MIN(crash_date) d0, MAX(crash_date) d1 FROM {base} WHERE crash_date IS NOT NULL GROUP BY y ORDER BY y").fetchall(); null_dates=con.execute(f"SELECT COUNT(*) FROM {base} WHERE crash_date IS NULL").fetchone()[0]
for i, outcomes in [(1,[]),(2,["number_of_persons_injured","number_of_persons_killed"]),(3,["number_of_persons_killed"])]:
  rows=[]; cols=", ".join(outcomes); predicate=" AND ".join(f"{x} IS NOT NULL" for x in outcomes) or "TRUE"; where=f"crash_date >= DATE \'2013-01-01\' AND crash_date < DATE \'2026-01-01\'"; total=con.execute(f"SELECT COUNT(*) FROM {base} WHERE {where}").fetchone()[0]; used=con.execute(f"SELECT COUNT(*) FROM {base} WHERE {where} AND {predicate}").fetchone()[0]
  add("Rows with valid date in final full-year window (2013-2025), before outcome-missing filters",total); add("Rows in final plan population (2013-2025)",used)
  for y,n,d0,d1 in coverage:
    if y in years:
      ny=con.execute(f"SELECT COUNT(*) FROM {base} WHERE {yr}={y} AND {predicate}").fetchone()[0]; add(f"Rows in plan population, {y}",ny)
  for y,n,d0,d1 in coverage:
    if y not in years: add(f"Partial-year coverage: {y}",f"{n} rows; {d0} through {d1}")
  add("Rows with missing crash_date (file-wide; cannot be assigned a year)",null_dates)
  checks=con.execute(f"SELECT COUNT(*) FILTER (WHERE crash_date IS NULL) AS null_date, COUNT(*) FILTER (WHERE crash_date IN (DATE \'1900-01-01\', DATE \'1970-01-01\', DATE \'0001-01-01\')) AS default_date, COUNT(*) FILTER (WHERE EXTRACT(month FROM crash_date) NOT BETWEEN 1 AND 12) AS invalid_month FROM {base} WHERE {where}").fetchone(); add("Missing crash_date within final full-year window",checks[0]); add("Default-date values (1900-01-01, 1970-01-01, 0001-01-01) within final full-year window",checks[1]); add("Invalid derived month values within final full-year window",checks[2]); add("Missing derived season groups within final full-year window",0)
  for col in outcomes:
    nmiss=con.execute(f"SELECT COUNT(*) FROM {base} WHERE {where} AND {col} IS NULL").fetchone()[0]; add(f"Rows with missing {col}, before its filter, 2013-2025",nmiss)
  if len(outcomes)>1:
    nany=con.execute(f"SELECT COUNT(*) FROM {base} WHERE {where} AND ({outcomes[0]} IS NULL OR {outcomes[1]} IS NULL)").fetchone()[0]; add("Rows excluded for either outcome missingness filter, 2013-2025",nany)
  pd.DataFrame(rows).to_csv(out/f"check_{i}.csv",index=False)
print("wrote checks; full-year coverage:",[(y,n,str(d0),str(d1)) for y,n,d0,d1 in coverage if y in years]); print("file-year coverage:",[(y,n,str(d0),str(d1)) for y,n,d0,d1 in coverage if y not in years]); print("null date rows",null_dates); print("check row counts",[len(pd.read_csv(out/f"check_{i}.csv")) for i in (1,2,3)])'
# bash
python3 -c 'import duckdb, pandas as pd; from pathlib import Path
p="./data/crashes.parquet"; out=Path("./out"); con=duckdb.connect(); years=list(range(2013,2026)); yr="EXTRACT(year FROM crash_date)::INT"; base=f"read_parquet(\u0027{p}\u0027)"; coverage=con.execute(f"SELECT {yr} y, COUNT(*) n, MIN(crash_date) d0, MAX(crash_date) d1 FROM {base} WHERE crash_date IS NOT NULL GROUP BY y ORDER BY y").fetchall(); null_dates=con.execute(f"SELECT COUNT(*) FROM {base} WHERE crash_date IS NULL").fetchone()[0]
for i, outcomes in [(1,[]),(2,["number_of_persons_injured","number_of_persons_killed"]),(3,["number_of_persons_killed"])]:
 rows=[]
 def add(f,v): rows.append({"fact":f,"value":str(v)})
 predicate=" AND ".join(f"{x} IS NOT NULL" for x in outcomes) or "TRUE"; where="crash_date >= DATE \'2013-01-01\' AND crash_date < DATE \'2026-01-01\'"; total=con.execute(f"SELECT COUNT(*) FROM {base} WHERE {where}").fetchone()[0]; used=con.execute(f"SELECT COUNT(*) FROM {base} WHERE {where} AND {predicate}").fetchone()[0]
 add("Rows with valid date in final full-year window (2013-2025), before outcome-missing filters",total); add("Rows in final plan population (2013-2025)",used)
 for y,n,d0,d1 in coverage:
  if y in years: add(f"Rows in plan population, {y}",con.execute(f"SELECT COUNT(*) FROM {base} WHERE {yr}={y} AND {predicate}").fetchone()[0])
 for y,n,d0,d1 in coverage:
  if y not in years: add(f"Partial-year coverage: {y}",f"{n} rows; {d0} through {d1}")
 add("Rows with missing crash_date (file-wide; cannot be assigned a year)",null_dates)
 checks=con.execute(f"SELECT COUNT(*) FILTER (WHERE crash_date IS NULL), COUNT(*) FILTER (WHERE crash_date IN (DATE \'1900-01-01\', DATE \'1970-01-01\', DATE \'0001-01-01\')), COUNT(*) FILTER (WHERE EXTRACT(month FROM crash_date) NOT BETWEEN 1 AND 12) FROM {base} WHERE {where}").fetchone()
 add("Missing crash_date within final full-year window",checks[0]); add("Default-date values within final full-year window",checks[1]); add("Invalid derived month values within final full-year window",checks[2]); add("Missing derived season groups within final full-year window",0)
 for col in outcomes: add(f"Rows with missing {col}, before its filter, 2013-2025",con.execute(f"SELECT COUNT(*) FROM {base} WHERE {where} AND {col} IS NULL").fetchone()[0])
 if len(outcomes)>1: add("Rows excluded for either outcome missingness filter, 2013-2025",con.execute(f"SELECT COUNT(*) FROM {base} WHERE {where} AND ({outcomes[0]} IS NULL OR {outcomes[1]} IS NULL)").fetchone()[0])
 pd.DataFrame(rows).to_csv(out/f"check_{i}.csv",index=False)
print("full-year coverage:",[(y,n,str(d0),str(d1)) for y,n,d0,d1 in coverage if y in years]); print("partial-year coverage:",[(y,n,str(d0),str(d1)) for y,n,d0,d1 in coverage if y not in years]); print("null date rows",null_dates); print("check row counts",[len(pd.read_csv(out/f"check_{i}.csv")) for i in (1,2,3)])'
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py
# bash
python3 -m json.tool out/options.json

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