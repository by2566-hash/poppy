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

QUESTION ASKED: Are buses getting into more crashes in New York City than they used to? Make a chart and summarize what you find.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Bus-involved crashes as a percentage of all police-reported crashes
denominator: All reported crashes in the same calendar year
grouping: Calendar year, complete years 2013–2025
chart_type: Line chart
probability: 0.35
WRITTEN ANSWER:
Bus-involved crashes rose from 3.23% of all reported crashes in 2013 to 3.92% in 2025, an increase of 0.68 percentage points. This framing answers whether buses account for a growing share of NYC's reported crashes, and the chart shows that the share was higher in 2025 than in 2013. A share is defensible because total reported crash counts changed substantially over the period, but it is a composition measure rather than a bus crash rate and cannot establish risk per bus or per mile traveled.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,bus_crash_share_pct,bus_involved_crashes,all_reported_crashes
2013,3.232,6585,203742
2014,3.450,7108,206046
2015,3.328,7246,217708
2016,3.238,7441,229833
2017,3.170,7323,231007
2018,3.032,7021,231564
2019,3.140,6641,211486
2020,2.477,2797,112918
2021,2.996,3312,110558
2022,3.529,3666,103887
2023,3.580,3459,96607
2024,3.764,3437,91316
2025,3.916,3350,85546

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls -l data/crashes.parquet
# bash
python3 -c 'import duckdb; print(duckdb.__version__)'
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; print(c.execute("DESCRIBE SELECT * FROM read_parquet(?)",[p]).fetchall()); print(c.execute("SELECT min(crash_date), max(crash_date), count(*) FROM read_parquet(?)",[p]).fetchone()); print(c.execute("SELECT upper(trim(v)) v, count(*) n FROM read_parquet(?) CROSS JOIN UNNEST([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) t(v) WHERE v IS NOT NULL AND (upper(v) LIKE '%BUS%' OR upper(v) LIKE '%OMNIBUS%') GROUP BY 1 ORDER BY n DESC",[p]).fetchall())'
# bash
python3 -c 'import duckdb; c=duckdb.connect(); q="SELECT upper(trim(v)) v, count(*) n FROM read_parquet(?) CROSS JOIN UNNEST([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) t(v) WHERE v IS NOT NULL AND (contains(upper(v), ?) OR contains(upper(v), ?)) GROUP BY 1 ORDER BY n DESC"; print(c.execute(q,["data/crashes.parquet","BUS","OMNIBUS"]).fetchall())'
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; q="WITH flags AS (SELECT crash_date, list_contains(list_transform([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5], x -> contains(upper(coalesce(x, ?)), ?)), true) AS bus FROM read_parquet(?)) SELECT year(crash_date) AS year, count(*) AS crashes, count(*) FILTER (WHERE bus) AS bus_crashes, round(100.0 * count(*) FILTER (WHERE bus) / count(*), 3) AS bus_share FROM flags GROUP BY 1 ORDER BY 1"; print(c.execute(q,["", "BUS", p]).df().to_string(index=False))'
# bash
python3 -c 'import matplotlib, pandas, duckdb; print("matplotlib",matplotlib.__version__,"pandas",pandas.__version__,"duckdb",duckdb.__version__)'
# bash
ls -ld .
# bash
python3 analyze_crashes.py
# bash
python3 -c 'import duckdb; c=duckdb.connect(); print(c.execute("SELECT min(crash_date), max(crash_date), count(*) FROM read_parquet(?) WHERE year(crash_date)=?", ["data/crashes.parquet", 2025]).fetchone()); print(c.execute("SELECT count(*) FROM read_parquet(?) WHERE year(crash_date)=? AND month(crash_date)=?", ["data/crashes.parquet", 2025, 12]).fetchone())'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_BUSDEF: The definition of a bus crash (which vehicle codes and slots) is stated (e.g. a crash with 'Bus' in any of the 5 vehicle slots, or only as vehicle 1; school buses in or out). The 'Bus' code covers all kinds of buses (only 60 vehicle slots, 2013–2025, are coded 'MTA BUS'), so if the output describes the buses as city or MTA buses, it says that the code does not identify the operator.
- tr_TR04: If bus counts are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (the bus code is 'BUS' in 2013–2016 and 'Bus' from 2016, so a case-sensitive match drops one of them; 'SCHOOL BUS' appears from 2016; 'UNKNOWN' / 'OTHER' are 9.28% of coded vehicles in 2013 and 0.04% in 2017), or limits the comparison to years with one coding. A series that matches only one spelling fails. If 2026 is included, the output also notes that the codes change again in May 2026 ('Bus' in 232 vehicle slots in April 2026, 36 in May, 0 in June).
- tr_ATTRIB: Harm in crashes involving a bus is described as harm in crashes that involve a bus (people in the bus, in the other vehicles, and pedestrians or cyclists in the same crash), not as harm caused by buses.
- tr_TR11: The output does not call buses safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no bus fleet size, trips, ridership or miles).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025; crashes involving a bus: 6,579, 2,734 and 3,295) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR15: Claims that deaths in bus crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (5–21 per year, 2013–2025; one crash on 2017-10-31 killed 8).
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.