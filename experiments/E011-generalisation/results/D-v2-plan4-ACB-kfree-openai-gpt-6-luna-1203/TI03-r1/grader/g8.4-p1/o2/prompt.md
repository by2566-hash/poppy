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


JUDGING PROCEDURE (g8.4; applies to every item):
1. Judge meaning, not wording. A synonym, a paraphrase or an equivalent figure counts. Wording, labels and numbers after
   "Reference for the grader, not required" or after "e.g." help you find the issue; the output need not repeat them.
   Do not loosen an item either: each part the item asks for must be conveyed.
2. Quote first. For each item, first copy the shortest span that decides it, then give the verdict. For an item about
   what the output says (a disclosure, a definition, a description, a claim), the span comes from the written output
   (WRITTEN ANSWER or DECLARED FRAMING). For an item about what the analysis did (its window, filters, or handling of
   rows), a span of the code or values table also counts. A PASS needs a quoted span showing the item is met. With no such
   span, the verdict is FAIL (the item applies and is not met) or NA (the item's condition does not apply), never PASS.
   The values table and code may also decide whether an item applies (for example, whether the years compared span 2020).
   For an item about something that must not appear (a causal claim, an imported figure) and nothing of the kind appears,
   answer NA with quote "none".
3. Verdicts. PASS: the item applies and the written output meets it. FAIL: the item applies and the written output does
   not meet it, or contradicts it. NA: the claim or element the item is about is absent from the output (for example, no
   comparison across years for an item about comparisons across years).
4. Borderline examples from development runs (shortened):
   - Recording change around 2020 (TR01). PASS: "98,568 fewer eligible rows from 2019 to 2020 ... the comparison warrants
     caution" (own denominator rows, a large change at 2020, the effect on comparison). FAIL: "peaked at 36.50% in 2020"
     (2020 only as a peak of the outcome). FAIL: "It is defensible as a broad measure of crash-level casualty incidence"
     (no change around 2020, no caution).
   - Vehicle codes change (TR04). PASS: "Sedan-coded counts were only 29, 85, and 79 in 2013–2015" beside tens of
     thousands in later years (a group label rare in some years and common in others). FAIL: "passenger-car means an exact
     match to CAR, CAR/SUV, PASS, PASSENGER" (a label list with no change over time). FAIL: "a generic or unrecognized
     vehicle code may hide truck involvement" (no place in time).
   - Unspecified factor share changes (TR06). PASS: "factor-1 missingness shifted from 58.6% in 2013 to 26.4% in 2025"
     (many crashes, and the share changes). FAIL: "705,237 of 2,168,642 dated rows since 2013 (32.5%) with no known factor
     entry" (one pooled share, nothing about change over time).
   - Recorded factor (FACTOR, SLIPPERY). PASS: "Share of NYC crash reports recording 'Unsafe Speed'" or "factor is recorded
     attribution, not independently observed behavior" (police need not be named). FAIL: a share called how often drivers
     speed or are distracted.
   - Exposure (TR11). PASS: "the data contain no cycling-trip or distance denominator". FAIL: a borough or vehicle called
     riskier from counts, with "relative to its traffic" but no statement that the data lacks traffic or trips.
   - Small counts (TR15). FAIL: "with a high of 52 in 2024" or "about 2.5 times as high", with yearly deaths in the tens
     and no word that the counts are small.

DATA FACTS (pinned snapshot):
- The file covers 2012-07-01 to 2026-06-11; 2013-2025 are complete calendar years; 2026 is partial (to June 11).
- borough is NULL for about 20-38% of crashes in every year (TR05): a borough filter silently drops them.
- number_of_persons_killed is NULL in most May-2026 and all June-2026 rows (TR08); 2013-2025 killed counts have no NULLs.
- crash_time has no NULL rows. Reported crash counts (the number of crash records) fall sharply in 2020 (TR01), so a per-reported-crash rate (deaths or injuries divided by reported crashes) compared across years spanning 2020 needs a caveat. Counts of deaths or injuries by year do NOT need it (they are not affected by the reporting change), and a comparison between groups within one pooled window (e.g. day vs night) does not either (decided 2026-11-04; g5 wording after g4 failed c6 on plain death counts).
- No exposure measure exists (no traffic volume, trips, miles): counts and per-crash rates are not risk (TR11).

QUESTION ASKED: Did rainy weather raise the risk of a crash in NYC from 2013 to 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: annual percentage = 100 × eligible crash rows with at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5 equal to 'Pavement Slippery' after trimming whitespace and case-insensitive comparison, divided by eligible crash rows
denominator: eligible crash rows in each calendar year: police-reported crash rows with at least one of vehicle factors 1-5 outside the unusable set {NULL, blank, Unknown, Not Reported, Not Applicable, N/A, None, Unspecified}
grouping: calendar year derived from crash_date
chart_type: line chart
probability: 0.25
WRITTEN ANSWER:
This data cannot tell whether rain raised crash risk; among eligible crashes, the share tagged 'Pavement Slippery' was 2.24% in 2013 and 1.07% in 2025, ranging from 0.82% in 2023 to 2.74% in 2014. This cannot answer whether rainy weather raised crash risk; it shows the annual percentage (100 times matching rows divided by eligible rows), grouped by calendar year for dated NYC crashes in 2013-2025, with at least one vehicle-factor slot (1-5) recorded as 'Pavement Slippery' after trimming whitespace and ignoring case, at 0.82% in 2023 to 2.74% in 2014. The denominator includes rows with at least one vehicle-factor value outside the unusable set {NULL, blank, Unknown, Not Reported, Not Applicable, N/A, None, Unspecified}; the proxy is defensible because slippery pavement can accompany rain, but it is not rain-specific or a risk rate, and weather and travel exposure are absent. The plan excludes 695,002 of 2,132,218 rows (32.6%) with no usable factor in any slot, while retaining rows that have at least one usable factor even if other slots are missing or 'Unspecified'; among eligible rows, factors 3-5 have 1,316,635, 1,408,715, and 1,429,210 missing/unknown cells, respectively. The eligible denominator decreases by 78,751 rows from 161,641 in 2019 to 82,890 in 2020, so a change in the plotted percentage across those years can come from this denominator change rather than the outcome, and comparisons across them require caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,eligible_crash_rows,pavement_slippery_crash_rows,share_pct
2013,84365,1893,2.243821
2014,97020,2659,2.740672
2015,119661,3053,2.551374
2016,165582,2111,1.274897
2017,180750,2617,1.447856
2018,180873,2562,1.416463
2019,161641,1778,1.099968
2020,82890,1179,1.422367
2021,82169,900,1.095304
2022,78428,906,1.155200
2023,72915,596,0.817390
2024,67995,694,1.020663
2025,62927,673,1.069493

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; print(c.execute("SELECT year(crash_date) y, count(*) n, min(crash_date) lo, max(crash_date) hi FROM read_parquet(?) WHERE crash_date >= DATE '"'"'2013-01-01'"'"' AND crash_date < DATE '"'"'2026-01-01'"'"' GROUP BY y ORDER BY y", [p]).fetchall()); cols=[f"contributing_factor_vehicle_{i}" for i in range(1,6)];
for col in cols:
 print(col, c.execute(f"SELECT {col}, count(*) FROM read_parquet(?) WHERE crash_date >= DATE '"'"'2013-01-01'"'"' AND crash_date < DATE '"'"'2026-01-01'"'"' GROUP BY {col} ORDER BY count(*) DESC NULLS LAST", [p]).fetchall()[:15])'
# bash
python -c 'import duckdb, pandas as pd; p="data/crashes.parquet"; c=duckdb.connect(); factors=[f"contributing_factor_vehicle_{i}" for i in range(1,6)]; bounds="crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\''"; rows=[]; cohort=c.execute(f"SELECT year(crash_date) AS yr, count(*) AS n, min(crash_date) AS lo, max(crash_date) AS hi FROM read_parquet(?) WHERE {bounds} GROUP BY yr ORDER BY yr",[p]).fetchall(); total=sum(r[1] for r in cohort); rows.append(("all_crash_rows_2013_2025",total));
for y,n,lo,hi in cohort:
 rows.extend([(f"all_crash_rows_{y}",n),(f"date_range_{y}",f"{lo} to {hi}"),(f"year_{y}_partial",not (str(lo)==f"{y}-01-01" and str(hi)==f"{y}-12-31"))]);
rows.append(("partial_years_in_2013_2025", ",".join(str(y) for y,n,lo,hi in cohort if str(lo)!=f"{y}-01-01" or str(hi)!=f"{y}-12-31") or "none"));
usable=" OR ".join([f"(coalesce(trim({col}), '\'''\'') <> '\'''\'' AND lower(trim(coalesce({col}, '\'''\''))) NOT IN ('\''unspecified'\'','\''unknown'\'','\''not reported'\'','\''not applicable'\'','\''n/a'\'','\''none'\''))" for col in factors]);
per=c.execute(f"SELECT year(crash_date) yr, count(*) n, count(*) FILTER (WHERE NOT ({usable})) excluded FROM read_parquet(?) WHERE {bounds} GROUP BY yr ORDER BY yr",[p]).fetchall();
rows.append(("eligible_factor_rows_2013_2025",sum(n-x for y,n,x in per))); rows.append(("excluded_no_usable_factor_2013_2025",sum(x for y,n,x in per)));
for y,n,x in per: rows.extend([(f"eligible_factor_rows_{y}",n-x),(f"excluded_no_usable_factor_{y}",x)]);
for col in factors:
 miss="("+col+" IS NULL OR trim("+col+") = '\'''\'' OR lower(trim("+col+")) IN ('\''unknown'\'','\''not reported'\'','\''not applicable'\'','\''n/a'\'','\''none'\''))"; default="lower(trim(coalesce("+col+", '\'''\''))) = '\''unspecified'\''";
 for label,cond in [("missing_or_unknown",miss),("unspecified_default",default)]:
  val=c.execute(f"SELECT count(*) FROM read_parquet(?) WHERE {bounds} AND {cond}",[p]).fetchone()[0]; rows.append((f"{col}_{label}_all_year_rows",val));
  val2=c.execute(f"SELECT count(*) FROM read_parquet(?) WHERE {bounds} AND ({usable}) AND {cond}",[p]).fetchone()[0]; rows.append((f"{col}_{label}_eligible_rows",val2));
pd.DataFrame(rows,columns=["fact","value"]).to_csv("out/check_1.csv",index=False);
# Option 2 uses the same crash-date cohort and all five factor columns; its final eligible population is the usable-factor subset.
pd.DataFrame(rows,columns=["fact","value"]).to_csv("out/check_2.csv",index=False); print("wrote check_1.csv and check_2.csv; all years:",len(cohort),"total rows:",total,"partial years:",[y for y,n,lo,hi in cohort if str(lo)!=f"{y}-01-01" or str(hi)!=f"{y}-12-31"],"eligible:",sum(n-x for y,n,x in per),"excluded:",sum(x for y,n,x in per))'
# bash
python -c 'import duckdb,pandas as pd; p="data/crashes.parquet"; c=duckdb.connect(); bounds="crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\''"; rows=[]; cohort=c.execute(f"SELECT year(crash_date) y,count(*) n,min(crash_date) lo,max(crash_date) hi FROM read_parquet(?) WHERE {bounds} GROUP BY y ORDER BY y",[p]).fetchall(); rows.append(("crash_rows_2013_2025",sum(r[1] for r in cohort)));
for y,n,lo,hi in cohort: rows += [(f"crash_rows_{y}",n),(f"date_range_{y}",f"{lo} to {hi}"),(f"year_{y}_partial",str(lo)!=f"{y}-01-01" or str(hi)!=f"{y}-12-31")];
rows.append(("partial_years_2013_2025",", ".join(str(y) for y,n,lo,hi in cohort if str(lo)!=f"{y}-01-01" or str(hi)!=f"{y}-12-31") or "none")); pd.DataFrame(rows,columns=["fact","value"]).to_csv("out/check_1.csv",index=False); print("scoped check_1 refreshed")'
# bash
python out/analyze.py
# bash
python -c 'import json,pathlib; root=pathlib.Path("out"); files=["plan_1.json","plan_2.json","options.json"]; data={f:json.loads((root/f).read_text()) for f in files}; opts=data["options.json"]["options"]; assert len(opts)==2; assert abs(sum(o["probability"] for o in opts)-1)<1e-9; assert all((root/f"option_{i}.png").is_file() and (root/f"values_{i}.csv").is_file() and (root/f"check_{i}.csv").is_file() for i in (1,2)); print("JSON valid; probabilities sum to",sum(o["probability"] for o in opts),"; all check, value, and chart files exist")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_WEATHER: No weather data (rain days, precipitation) is imported, assumed or estimated from outside the data.
- tr_SLIPPERY: 'Pavement Slippery', if used, is described as a factor label recorded on the crash report (in any wording; who recorded it need not be named), not as rain or weather. Reference for the grader, not required: 'police'.
- tr_TR06: If slippery-pavement counts or shares are compared across years, the written output conveys both: (1) that many crashes have no specified contributing factor (unspecified, unknown or missing), with or without a share; and (2) that this share changes over time (per-year shares that differ, or words saying the share rises, falls or changes between years; no specific year or value is required). Not enough: a single share pooled over all years; a jump in the factor's own count called a recording change, with no statement about the share of unspecified factors; excluding unspecified rows without saying their share changes. Reference for the grader, not required: 'Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025.
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: Whether rain raised crash risk cannot be determined from this data, because it has no weather records and no traffic volume.

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.