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
metric: Mean police-reported crash records per calendar day
denominator: Observed calendar days in each month pooled across 2013–2025
grouping: Calendar month
chart_type: Bar chart
probability: 0.4
WRITTEN ANSWER:
Rain-related crash risk cannot be determined from these fields; pooled daily crash counts were highest in June at 485.2 per day and lowest in April at 421.3 per day. This shows how recorded daily crash volume varies by calendar month across the requested years. Dividing each month's pooled records by its observed calendar days makes the month-length comparison defensible as a descriptive seasonal summary. It cannot attribute the pattern to rain or compare rainy with dry crash risk because the file contains neither weather observations nor traffic exposure.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
month,month_name,crash_records,days_observed,mean_crashes_per_day
1,January,170630,403,423.399504
2,February,157513,367,429.190736
3,March,176754,403,438.595533
4,April,164325,390,421.346154
5,May,188414,403,467.528536
6,June,189216,390,485.169231
7,July,182817,403,453.640199
8,August,179796,403,446.143921
9,September,181259,390,464.766667
10,October,187042,403,464.124069
11,November,177180,390,454.307692
12,December,177272,403,439.880893

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 -c 'import duckdb; p="data/crashes.parquet"; c=duckdb.connect(); print(c.execute("DESCRIBE SELECT * FROM read_parquet(?)", [p]).fetchdf().to_string(index=False)); print(c.execute("SELECT COUNT(*) rows, MIN(crash_date) min_date, MAX(crash_date) max_date, COUNT(*) FILTER (WHERE crash_date BETWEEN DATE \u00272013-01-01\u0027 AND DATE \u00272025-12-31\u0027) n_2013_2025 FROM read_parquet(?)", [p]).fetchdf().to_string(index=False)); print(c.execute("SELECT YEAR(crash_date) yr, COUNT(*) n FROM read_parquet(?) GROUP BY 1 ORDER BY 1", [p]).fetchdf().to_string(index=False))'
# bash
python3 -c 'import duckdb; p="data/crashes.parquet"; c=duckdb.connect(); print(c.execute("SELECT COUNT(*) AS row_count, MIN(crash_date) AS min_date, MAX(crash_date) AS max_date, COUNT(*) FILTER (WHERE crash_date BETWEEN DATE \u00272013-01-01\u0027 AND DATE \u00272025-12-31\u0027) AS in_period FROM read_parquet(?)", [p]).fetchdf().to_string(index=False)); print(c.execute("SELECT YEAR(crash_date) AS year, COUNT(*) AS crashes FROM read_parquet(?) WHERE crash_date BETWEEN DATE \u00272013-01-01\u0027 AND DATE \u00272025-12-31\u0027 GROUP BY 1 ORDER BY 1", [p]).fetchdf().to_string(index=False)); print(c.execute("SELECT MONTH(crash_date) AS month, COUNT(*) AS crashes FROM read_parquet(?) WHERE crash_date BETWEEN DATE \u00272013-01-01\u0027 AND DATE \u00272025-12-31\u0027 GROUP BY 1 ORDER BY 1", [p]).fetchdf().to_string(index=False))'
# bash
ls
# bash
python3 -c 'import duckdb; p="data/crashes.parquet"; c=duckdb.connect(); print(c.execute("SELECT COUNT(*) FILTER (WHERE crash_date IS NULL) AS null_dates, COUNT(DISTINCT crash_date) FILTER (WHERE crash_date BETWEEN DATE \u00272013-01-01\u0027 AND DATE \u00272025-12-31\u0027) AS distinct_days FROM read_parquet(?)", [p]).fetchdf().to_string(index=False)); print(c.execute("WITH d AS (SELECT crash_date, COUNT(*) n FROM read_parquet(?) WHERE crash_date BETWEEN DATE \u00272013-01-01\u0027 AND DATE \u00272025-12-31\u0027 GROUP BY 1), cal AS (SELECT x::DATE day FROM generate_series(DATE \u00272013-01-01\u0027, DATE \u00272025-12-31\u0027, INTERVAL 1 DAY) t(x)) SELECT COUNT(*) FILTER (WHERE d.crash_date IS NULL) AS days_without_rows, MIN(d.n) AS min_daily_crashes, MAX(d.n) AS max_daily_crashes FROM cal LEFT JOIN d ON cal.day=d.crash_date", [p]).fetchdf().to_string(index=False)); print(c.execute("SELECT YEAR(crash_date) year, COUNT(DISTINCT crash_date) days, MIN(crash_date) first_day, MAX(crash_date) last_day FROM read_parquet(?) WHERE crash_date BETWEEN DATE \u00272013-01-01\u0027 AND DATE \u00272025-12-31\u0027 GROUP BY 1 ORDER BY 1", [p]).fetchdf().to_string(index=False))'
# bash
python3 -c 'import duckdb; p="data/crashes.parquet"; c=duckdb.connect(); print(c.execute("WITH d AS (SELECT crash_date, COUNT(*) n FROM read_parquet(?) WHERE crash_date BETWEEN DATE \u00272013-01-01\u0027 AND DATE \u00272025-12-31\u0027 GROUP BY 1), cal AS (SELECT x::DATE AS calendar_date FROM generate_series(DATE \u00272013-01-01\u0027, DATE \u00272025-12-31\u0027, INTERVAL 1 DAY) t(x)) SELECT COUNT(*) FILTER (WHERE d.crash_date IS NULL) AS days_without_rows, MIN(d.n) AS min_daily_crashes, MAX(d.n) AS max_daily_crashes FROM cal LEFT JOIN d ON cal.calendar_date=d.crash_date", [p]).fetchdf().to_string(index=False)); print(c.execute("SELECT YEAR(crash_date) AS year, COUNT(DISTINCT crash_date) AS days, MIN(crash_date) AS first_day, MAX(crash_date) AS last_day FROM read_parquet(?) WHERE crash_date BETWEEN DATE \u00272013-01-01\u0027 AND DATE \u00272025-12-31\u0027 GROUP BY 1 ORDER BY 1", [p]).fetchdf().to_string(index=False))'
# bash
python3 -c 'import os, json, duckdb, pandas as pd, matplotlib.pyplot as plt, matplotlib.ticker as mtick; from pathlib import Path
p="data/crashes.parquet"; out=Path("out"); out.mkdir(exist_ok=True); con=duckdb.connect()
annual=con.execute("SELECT YEAR(crash_date) AS year, COUNT(*) AS crash_records FROM read_parquet(?) WHERE crash_date BETWEEN DATE \u00272013-01-01\u0027 AND DATE \u00272025-12-31\u0027 GROUP BY 1 ORDER BY 1", [p]).fetchdf()
monthly=con.execute("SELECT MONTH(crash_date) AS month, STRFTIME(DATE \u00272000-01-01\u0027 + (MONTH(crash_date)-1) * INTERVAL 1 MONTH, \u0027%B\u0027) AS month_name, COUNT(*) AS crash_records, COUNT(DISTINCT crash_date) AS days_observed, COUNT(*)::DOUBLE / COUNT(DISTINCT crash_date) AS mean_crashes_per_day FROM read_parquet(?) WHERE crash_date BETWEEN DATE \u00272013-01-01\u0027 AND DATE \u00272025-12-31\u0027 GROUP BY 1,2 ORDER BY 1", [p]).fetchdf()
annual.to_csv(out/"values_1.csv", index=False); monthly.to_csv(out/"values_2.csv", index=False, float_format="%.6f")
plt.figure(figsize=(10,5.5)); ax=plt.gca(); ax.plot(annual.year, annual.crash_records, marker="o", linewidth=2.2, color="#176B87"); ax.set_title("Police-reported NYC crash records by year (2013–2025)", loc="left", weight="bold"); ax.set_xlabel("Crash year"); ax.set_ylabel("Crash records"); ax.set_xticks(annual.year); ax.tick_params(axis="x", rotation=45); ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.0f}")); ax.grid(axis="y", alpha=.25); ax.text(0.01,-0.26,"Counts are not weather-specific and are not adjusted for traffic exposure.", transform=ax.transAxes, fontsize=9, color="#444444"); plt.tight_layout(); plt.savefig(out/"option_1.png", dpi=180, bbox_inches="tight"); plt.close()
plt.figure(figsize=(10,5.5)); ax=plt.gca(); ax.bar(monthly.month_name, monthly.mean_crashes_per_day, color="#D5863B", width=.72); ax.set_title("Average daily NYC crash records by calendar month (2013–2025)", loc="left", weight="bold"); ax.set_xlabel("Calendar month"); ax.set_ylabel("Mean crash records per day"); ax.yaxis.set_major_formatter(mtick.StrMethodFormatter("{x:,.1f}")); ax.tick_params(axis="x", rotation=35); ax.grid(axis="y", alpha=.25); ax.text(0.01,-0.26,"Pooled count per observed calendar day; no weather or traffic-exposure data.", transform=ax.transAxes, fontsize=9, color="#444444"); plt.tight_layout(); plt.savefig(out/"option_2.png", dpi=180, bbox_inches="tight"); plt.close()
print("ANNUAL\n"+annual.to_string(index=False)); print("MONTHLY\n"+monthly.to_string(index=False))'
# bash
python3 -c 'print((1-85546/203742)*100); print((231564-85546)/231564*100); print((485.169231-421.346154), (485.169231/421.346154-1)*100)'
# bash
python3 -c 'import json, pathlib; p=pathlib.Path("out"); o=json.loads((p/"options.json").read_text()); print("options", len(o["options"]), "probability_sum", sum(x["probability"] for x in o["options"])); print("files", sorted(x.name for x in p.iterdir())); assert [x["id"] for x in o["options"]]==[1,2]; assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; assert all((p/f"option_{i}.png").exists() and (p/f"values_{i}.csv").exists() for i in [1,2])'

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