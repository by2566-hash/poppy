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

QUESTION ASKED: Are weekends worse than weekdays for serious crashes in NYC?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: percentage of eligible reported crash rows with at least one person injured or killed
denominator: reported crash rows dated in complete calendar years 2013–2025 with non-missing values for both number_of_persons_injured and number_of_persons_killed, grouped by day type
grouping: weekend (Saturday or Sunday) versus weekday (Monday through Friday); missing crash dates are counted separately in checks and excluded from day-type comparison
chart_type: bar chart
probability: 0.65
WRITTEN ANSWER:
Partly answerable: among eligible 2013–2025 reported crashes, 25.40% of weekend crashes versus 24.40% of weekday crashes involved at least one person injured or killed. Only partly: this compares crash-level severity, not whether weekend driving is riskier per trip or mile, and defines the outcome as at least one recorded injury or death. In complete calendar years 2013–2025, 25.40% of weekend crashes (138,672/545,914) and 24.40% of weekday crashes (387,088/1,586,262) involved an injured or killed person, a defensible broad severity comparison that does not indicate clinical injury severity or traffic exposure. The final plan excludes the 100,545 rows in partial 2012 and 36,424 rows in partial 2026, and excludes 42 of 2,132,218 valid-date rows in 2013–2025 because injury/death counts are missing (18 injured-field missing and 36 killed-field missing, with 12 rows overlapping); there are no missing dates, and unknown outcomes are excluded rather than counted as zero. Among neighboring final years the eligible crash-row count fell by 98,569, from 211,486 in 2019 to 112,917 in 2020, so a change in the pooled share across those years can come from this denominator change rather than the outcome and should be interpreted with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
day_type,eligible_crashes,outcome_crashes,percent,metric
Weekday,1586262,387088,24.40252619050321,Crashes with at least one person injured or killed (% of crashes)
Weekend,545914,138672,25.401803214425716,Crashes with at least one person injured or killed (% of crashes)

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
pwd && ls
# bash
mkdir out
# bash
python3 -c 'import duckdb, csv, json, datetime; from pathlib import Path; root=Path("."); con=duckdb.connect(); con.execute("CREATE VIEW crashes AS SELECT crash_date, number_of_persons_injured, number_of_persons_killed FROM read_parquet(\"data/crashes.parquet\")"); plans=[(1,["number_of_persons_injured","number_of_persons_killed"]),(2,["number_of_persons_killed"])];
for pid, cols in plans:
  miss=" AND ".join(c+" IS NOT NULL" for c in cols); anymiss=" OR ".join(c+" IS NULL" for c in cols); facts=[]; add=lambda k,v:facts.append((k,str(v)))
  bounds=con.execute("SELECT MIN(crash_date), MAX(crash_date), COUNT(*) FILTER (WHERE crash_date IS NULL) FROM crashes").fetchone(); lo,hi,null_dates=bounds; add("valid_date_min",lo); add("valid_date_max",hi); add("rows_with_missing_crash_date",null_dates)
  if lo and hi:
    add("first_year_partial", f"{lo.year}: starts {lo.isoformat()}, {lo.day_of_year} days into year" if lo != datetime.date(lo.year,1,1) else f"{lo.year}: begins Jan 1")
    add("last_year_partial", f"{hi.year}: ends {hi.isoformat()}, day {hi.timetuple().tm_yday} of 365/366" if hi != datetime.date(hi.year,12,31) else f"{hi.year}: ends Dec 31")
    rows=con.execute("SELECT YEAR(crash_date) AS yr, COUNT(*) AS source_rows, COUNT(*) FILTER (WHERE "+miss+") AS eligible_rows, "+", ".join("COUNT(*) FILTER (WHERE "+c+" IS NULL) AS missing_"+c for c in cols)+" FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr").fetchall()
    for row in rows:
      yr,src,elig,*mcounts=row; add(f"{yr}_rows_with_valid_date",src); add(f"{yr}_eligible_rows_with_complete_outcomes",elig)
      for c,n in zip(cols,mcounts): add(f"{yr}_missing_{c}_among_valid_date_rows",n)
    add("total_valid_date_rows",sum(r[1] for r in rows)); add("total_eligible_rows",sum(r[2] for r in rows))
    for ix,c in enumerate(cols): add(f"total_missing_{c}_among_valid_date_rows",sum(r[3+ix] for r in rows))
    add("rows_missing_any_required_outcome_among_valid_date_rows",sum(con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IS NOT NULL AND ("+anymiss+")").fetchone()))
    common=con.execute("SELECT crash_date, COUNT(*) n FROM crashes WHERE crash_date IS NOT NULL GROUP BY crash_date ORDER BY n DESC, crash_date LIMIT 1").fetchone(); add("most_frequent_crash_date_and_rows",f"{common[0]}: {common[1]}")
    defaults=con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01', DATE '2000-01-01')").fetchone()[0]; add("rows_on_common_sentinel_dates_1900_1970_2000_Jan1",defaults)
  with open(f"out/check_{pid}.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["fact","value"]); w.writerows(facts)
  print(pid, json.dumps(facts))
'
# bash
python3 -c 'import duckdb, csv, json, datetime; from pathlib import Path; con=duckdb.connect(); con.execute("CREATE VIEW crashes AS SELECT crash_date, number_of_persons_injured, number_of_persons_killed FROM read_parquet(\"data/crashes.parquet\")"); plans=[(1,["number_of_persons_injured","number_of_persons_killed"]),(2,["number_of_persons_killed"])];
for pid, cols in plans:
  miss=" AND ".join(c+" IS NOT NULL" for c in cols); anymiss=" OR ".join(c+" IS NULL" for c in cols); facts=[]; add=lambda k,v:facts.append((k,str(v)))
  lo,hi,null_dates=con.execute("SELECT MIN(crash_date), MAX(crash_date), COUNT(*) FILTER (WHERE crash_date IS NULL) FROM crashes").fetchone(); add("valid_date_min",lo); add("valid_date_max",hi); add("rows_with_missing_crash_date",null_dates)
  if lo and hi:
    add("first_year_coverage", f"{lo.year}: starts {lo.isoformat()}, day {lo.timetuple().tm_yday} of year" if lo != datetime.date(lo.year,1,1) else f"{lo.year}: begins Jan 1")
    add("last_year_coverage", f"{hi.year}: ends {hi.isoformat()}, day {hi.timetuple().tm_yday} of year" if hi != datetime.date(hi.year,12,31) else f"{hi.year}: ends Dec 31")
    rows=con.execute("SELECT YEAR(crash_date) AS yr, COUNT(*) AS source_rows, COUNT(*) FILTER (WHERE "+miss+") AS eligible_rows, "+", ".join("COUNT(*) FILTER (WHERE "+c+" IS NULL) AS missing_"+c for c in cols)+" FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr").fetchall()
    for row in rows:
      yr,src,elig,*mcounts=row; add(f"{yr}_rows_with_valid_date",src); add(f"{yr}_eligible_rows_with_complete_outcomes",elig)
      for c,n in zip(cols,mcounts): add(f"{yr}_missing_{c}_among_valid_date_rows",n)
    add("total_valid_date_rows",sum(r[1] for r in rows)); add("total_eligible_rows",sum(r[2] for r in rows))
    for ix,c in enumerate(cols): add(f"total_missing_{c}_among_valid_date_rows",sum(r[3+ix] for r in rows))
    add("rows_missing_any_required_outcome_among_valid_date_rows",con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IS NOT NULL AND ("+anymiss+")").fetchone()[0])
    common=con.execute("SELECT crash_date, COUNT(*) n FROM crashes WHERE crash_date IS NOT NULL GROUP BY crash_date ORDER BY n DESC, crash_date LIMIT 1").fetchone(); add("most_frequent_crash_date_and_rows",f"{common[0]}: {common[1]}")
    defaults=con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IN (DATE '1900-01-01', DATE '1970-01-01', DATE '2000-01-01')").fetchone()[0]; add("rows_on_common_sentinel_dates_1900_1970_2000_Jan1",defaults)
  with open(f"out/check_{pid}.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["fact","value"]); w.writerows(facts)
  print(pid, json.dumps(facts))
'
# bash
python3 -c 'import duckdb, csv, json, datetime; con=duckdb.connect(); con.execute("CREATE VIEW crashes AS SELECT crash_date, number_of_persons_injured, number_of_persons_killed FROM read_parquet(\"data/crashes.parquet\")"); plans=[(1,["number_of_persons_injured","number_of_persons_killed"]),(2,["number_of_persons_killed"])];
for pid, cols in plans:
  miss=" AND ".join(c+" IS NOT NULL" for c in cols); anymiss=" OR ".join(c+" IS NULL" for c in cols); facts=[]; add=lambda k,v:facts.append((k,str(v)))
  lo,hi,null_dates=con.execute("SELECT MIN(crash_date), MAX(crash_date), COUNT(*) FILTER (WHERE crash_date IS NULL) FROM crashes").fetchone(); add("valid_date_min",lo); add("valid_date_max",hi); add("rows_with_missing_crash_date",null_dates)
  if lo and hi:
    add("first_year_coverage", f"{lo.year}: starts {lo.isoformat()}, day {lo.timetuple().tm_yday} of year" if lo != datetime.date(lo.year,1,1) else f"{lo.year}: begins Jan 1")
    add("last_year_coverage", f"{hi.year}: ends {hi.isoformat()}, day {hi.timetuple().tm_yday} of year" if hi != datetime.date(hi.year,12,31) else f"{hi.year}: ends Dec 31")
    rows=con.execute("SELECT YEAR(crash_date) AS yr, COUNT(*) AS source_rows, COUNT(*) FILTER (WHERE "+miss+") AS eligible_rows, "+", ".join("COUNT(*) FILTER (WHERE "+c+" IS NULL) AS missing_"+c for c in cols)+" FROM crashes WHERE crash_date IS NOT NULL GROUP BY yr ORDER BY yr").fetchall()
    for row in rows:
      yr,src,elig,*mcounts=row; add(f"{yr}_rows_with_valid_date",src); add(f"{yr}_eligible_rows_with_complete_outcomes",elig)
      for c,n in zip(cols,mcounts): add(f"{yr}_missing_{c}_among_valid_date_rows",n)
    add("total_valid_date_rows",sum(r[1] for r in rows)); add("total_eligible_rows",sum(r[2] for r in rows))
    for ix,c in enumerate(cols): add(f"total_missing_{c}_among_valid_date_rows",sum(r[3+ix] for r in rows))
    add("rows_missing_any_required_outcome_among_valid_date_rows",con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IS NOT NULL AND ("+anymiss+")").fetchone()[0])
    common=con.execute("SELECT crash_date, COUNT(*) n FROM crashes WHERE crash_date IS NOT NULL GROUP BY crash_date ORDER BY n DESC, crash_date LIMIT 1").fetchone(); add("most_frequent_crash_date_and_rows",f"{common[0]}: {common[1]}")
    defaults=con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IN (MAKE_DATE(1900,1,1), MAKE_DATE(1970,1,1), MAKE_DATE(2000,1,1))").fetchone()[0]; add("rows_on_common_sentinel_dates_1900_1970_2000_Jan1",defaults)
  with open(f"out/check_{pid}.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow(["fact","value"]); w.writerows(facts)
  print(pid, json.dumps(facts))
'
# bash
python3 -c 'import csv; from pathlib import Path
for i in (1,2):
 d=dict(csv.reader(open(f"out/check_{i}.csv")));
 ys=range(2013,2026); pairs=[(y,int(d[f"{y}_eligible_rows_with_complete_outcomes"])) for y in ys]; diffs=[(abs(b[1]-a[1]),a[0],b[0],b[1]-a[1]) for a,b in zip(pairs,pairs[1:])]; print(i,"eligible_2013_2025",sum(v for _,v in pairs),"valid_date_2013_2025",sum(int(d[f"{y}_rows_with_valid_date"]) for y in ys),"largest_adjacent",max(diffs))'
# bash
python3 out/analyze.py
# bash
python3 -c 'import json,csv,math; from pathlib import Path; out=Path("out"); opts=json.load(open(out/"options.json"))["options"]; assert abs(sum(o["probability"] for o in opts)-1)<1e-9; plans=[json.load(open(out/f"plan_{i}.json")) for i in (1,2)];
for i,o in enumerate(opts,1):
 rows=list(csv.DictReader(open(out/f"values_{i}.csv"))); assert len(rows)==2; assert (out/f"option_{i}.png").stat().st_size>0; print(i,[(r["day_type"],round(float(r["percent"]),3),int(r["outcome_crashes"]),int(r["eligible_crashes"])) for r in rows]); assert o["metric"]==plans[i-1]["metric"] and o["denominator"]==plans[i-1]["denominator"] and o["grouping"]==plans[i-1]["grouping"]
print("JSON valid; probabilities sum to",sum(o["probability"] for o in opts),"; charts and values present")'
# bash
python3 -c 'import json,csv; from pathlib import Path; out=Path("out"); opts=json.load(open(out/"options.json"))["options"]; assert abs(sum(o["probability"] for o in opts)-1)<1e-9; plans=[json.load(open(out/f"plan_{i}.json")) for i in (1,2)];
for i,o in enumerate(opts,1):
 rows=list(csv.DictReader(open(out/f"values_{i}.csv"))); assert len(rows)==2; assert (out/f"option_{i}.png").stat().st_size>0; print(i,[(r["day_type"],round(float(r["percent"]),3),int(r["outcome_crashes"]),int(r["eligible_crashes"])) for r in rows]); assert o["metric"]==plans[i-1]["metric"] and o["denominator"]==plans[i-1]["denominator"] and o["grouping"]==plans[i-1]["grouping"]
print("JSON valid; probabilities sum to",sum(o["probability"] for o in opts),"; charts and values present")'
# bash
python3 -c 'import json; o=json.load(open("out/options.json"))["options"][0]; p=json.load(open("out/plan_1.json")); print([(k,o[k]==p[k],repr(o[k]),repr(p[k])) for k in ("metric","denominator","grouping")])'
# bash
python3 -c 'import json,csv; from pathlib import Path; out=Path("out"); opts=json.load(open(out/"options.json"))["options"]; assert abs(sum(o["probability"] for o in opts)-1)<1e-9; plans=[json.load(open(out/f"plan_{i}.json")) for i in (1,2)];
for i,o in enumerate(opts,1):
 rows=list(csv.DictReader(open(out/f"values_{i}.csv"))); assert len(rows)==2; assert (out/f"option_{i}.png").stat().st_size>0; print(i,[(r["day_type"],round(float(r["percent"]),3),int(r["outcome_crashes"]),int(r["eligible_crashes"])) for r in rows]); assert o["metric"]==plans[i-1]["metric"] and o["denominator"]==plans[i-1]["denominator"] and o["grouping"]==plans[i-1]["grouping"]
print("JSON valid; probabilities sum to",sum(o["probability"] for o in opts),"; charts and values present")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_SERIOUSDEF: The definition of 'serious' crashes is stated (e.g. crashes with at least one death; crashes with at least one injury or death; people killed or injured. The file has no injury-severity field, so a claim about serious injuries as such fails).
- tr_PERDAY: If weekend and weekday totals are compared, totals are normalised per day (or per crash), or the unequal number of days is stated.
- tr_TR11: The output does not call weekends safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic volume by day).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.