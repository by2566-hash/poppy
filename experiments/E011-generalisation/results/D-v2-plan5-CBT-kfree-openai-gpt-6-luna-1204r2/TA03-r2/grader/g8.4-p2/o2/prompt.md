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

QUESTION ASKED: Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual percentage of eligible crash rows with exact value Unsafe Speed in any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5
denominator: All crash rows in the year with at least one usable factor value among the five fields; usable means not NULL or blank, not case-insensitive Unknown, Unspecified, Not Known, Not Reported, Not Applicable, N/A, NA, Null, or None, and not an all-digit impossible value
grouping: Calendar year of crash_date, 2013-2025
chart_type: Line chart
probability: 0.55
WRITTEN ANSWER:
The share of factor-classifiable crashes tagged Unsafe Speed rose from 0.26% in 2013 to 5.29% in 2025, peaking at 5.94% in 2023, though recording changes limit a conclusion about real speeding prevalence. Among crashes with at least one usable factor entry, the share explicitly tagged Unsafe Speed rises from 0.26% in 2013 to 5.29% in 2025 and peaks at 5.94% in 2023, but it cannot show speeding per trip or the share of all crashes. Each year's percentage is unique crash rows with Unsafe Speed ignoring case and surrounding whitespace in any of the five fields divided by rows with at least one usable factor (not NULL or blank, not case-insensitive Unknown, Unspecified, Not Known, Not Reported, Not Applicable, N/A, NA, Null, or None, and not an all-digit value), grouped by calendar year of crash_date; complete years 2013-2025 are shown and partial 2026 is excluded. This plan excludes crashes with all five factors unusable—119,377 (58.6%) in 2013 and 22,619 (26.4%) in 2025—and the check shows contributing_factor_vehicle_1's unusable share fell from 45.0% in 2015 to 28.0% in 2016 as its Unsafe Speed entries rose from 273 to 3,198, so a change across those years can come from how factors were recorded rather than a real change. The eligible denominator's largest adjacent-year change is 2019-2020, down 78,751 rows (161,641 to 82,890), so the share can rise or fall across these years because the denominator changed and not because the speeding crash count did.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,eligible_crashes,crashes_with_unsafe_speed_factor,unsafe_speed_share_of_eligible_crashes_pct
2013,84365,216,0.25603034433710664
2014,97020,292,0.3009688723974438
2015,119661,338,0.2824646292442818
2016,165485,3803,2.298093482793002
2017,180750,4304,2.38118948824343
2018,180873,3901,2.1567619268768694
2019,161641,3492,2.1603429822879097
2020,82890,3689,4.4504765351670885
2021,82169,4452,5.418101717192616
2022,78428,4080,5.202223695618912
2023,72915,4333,5.942535829390386
2024,67995,3923,5.769541878079271
2025,62927,3326,5.285489535493508

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 -c 'import duckdb; c=duckdb.connect(); print(c.execute("DESCRIBE SELECT * FROM read_parquet(\"data/crashes.parquet\")").fetchall()); print(c.execute("SELECT min(crash_date), max(crash_date), count(*) FROM read_parquet(\"data/crashes.parquet\")").fetchall()); print(c.execute("SELECT date_part(\"year\",crash_date) y,count(*) n FROM read_parquet(\"data/crashes.parquet\") GROUP BY 1 ORDER BY 1").fetchall())'
# bash
ls
# bash
python3 out/check_data.py
# bash
python3 -c 'import csv; rows=list(csv.DictReader(open("out/check_1.csv"))); keys=["year_2013_crash_rows","year_2014_crash_rows","year_2015_crash_rows","year_2016_crash_rows","year_2017_crash_rows","year_2018_crash_rows","year_2019_crash_rows","year_2020_crash_rows","year_2021_crash_rows","year_2022_crash_rows","year_2023_crash_rows","year_2024_crash_rows","year_2025_crash_rows","year_2026_crash_rows"]; d={r["fact"]:r["value"] for r in rows}; print("rows",[(k,d[k]) for k in keys]); print("factor 1 missing",[(r["fact"],r["value"]) for r in rows if r["fact"].startswith("contributing_factor_vehicle_1_year_") and r["fact"].endswith("missing_or_unknown_share")]); print("speed labels",[(r["fact"],r["value"]) for r in rows if "value_" in r["fact"] and "speed" in r["fact"].lower()]); print("key speed and any usable",[(r["fact"],r["value"]) for r in rows if r["fact"].startswith(("year_2013_rows_with","year_2014_rows_with","year_2015_rows_with","year_2016_rows_with","year_2017_rows_with","year_2018_rows_with","year_2019_rows_with","year_2020_rows_with","year_2021_rows_with","year_2022_rows_with","year_2023_rows_with","year_2024_rows_with","year_2025_rows_with","year_2026_rows_with"))])'
# bash
python3 -c 'import csv; d={r["fact"]:r["value"] for r in csv.DictReader(open("out/check_1.csv"))}; years=range(2013,2026); print("year,total,usable,no_usable,speed,shareusable,share speed-usable"); prev=None; best=None; bestu=None; rows=[]; for year in years: pass'
# bash
python3 -c 'import csv; d={r["fact"]:r["value"] for r in csv.DictReader(open("out/check_1.csv"))}; ys=list(range(2013,2026)); vals=[(y,int(d[f"year_{y}_crash_rows"]),int(d[f"year_{y}_rows_with_any_usable_factor"]),int(d[f"year_{y}_rows_with_speed_word_in_any_factor"])) for y in ys]; print("year total usable no_usable speed pct_usable pct_speed_of_usable"); [print(y,n,u,n-u,s,round(100*u/n,2),round(100*s/u,3)) for y,n,u,s in vals]; print("largest all-row change",max(((abs(vals[i][1]-vals[i-1][1]),vals[i-1][0],vals[i][0],vals[i][1]-vals[i-1][1]) for i in range(1,len(vals))))); print("largest usable change",max(((abs(vals[i][2]-vals[i-1][2]),vals[i-1][0],vals[i][0],vals[i][2]-vals[i-1][2]) for i in range(1,len(vals)))))'
# bash
python3 out/check_data.py
# bash
python3 -c 'import csv,json,re; rows=list(csv.DictReader(open("out/check_1.csv"))); vals={};
for r in rows:
 m=re.match(r"(contributing_factor_vehicle_\d+)_year_(\d+)_value_(.*)_rows",r["fact"])
 if m: vals.setdefault(json.loads(m.group(3)),0); vals[json.loads(m.group(3))]+=int(r["value"])
print(sorted(vals.items(),key=lambda x:-x[1]))'
# bash
python3 out/check_data.py
# bash
python3 -c 'import csv; d={r["fact"]:r["value"] for r in csv.DictReader(open("out/check_1.csv"))};
for y in [2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025,2026]: print(y,d[f"year_{y}_crash_rows"],d[f"year_{y}_rows_with_any_usable_factor"],d[f"year_{y}_rows_with_no_usable_factor"],d[f"year_{y}_share_with_no_usable_factor"])
print("factor1",[(y,d[f"contributing_factor_vehicle_1_year_{y}_missing_or_unknown_share"],d[f"contributing_factor_vehicle_1_year_{y}_value_\"Unsafe Speed\"_rows"]) for y in [2013,2014,2015,2016,2017,2018,2019,2020,2021,2022,2023,2024,2025]])
print("impossible",[(k,v) for k,v in d.items() if k.endswith("impossible_numeric_rows_2013_onward")])'
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import json,csv; from pathlib import Path; p=Path("out"); [json.load(open(p/f"plan_{i}.json")) for i in (1,2)]; o=json.load(open(p/"options.json")); assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; checks=[{r["fact"]:r["value"] for r in csv.DictReader(open(p/f"check_{i}.csv"))} for i in (1,2)]; a=list(csv.DictReader(open(p/"values_1.csv"))); b=list(csv.DictReader(open(p/"values_2.csv"))); assert len(a)==len(b)==13; assert a[0]["crashes_with_unsafe_speed_factor"]=="216" and a[-1]["crashes_with_unsafe_speed_factor"]=="3326"; assert b[0]["eligible_crashes"]==checks[1]["year_2013_rows_with_any_usable_factor"]; assert b[-1]["eligible_crashes"]==checks[1]["year_2025_rows_with_any_usable_factor"]; assert all((p/f"option_{i}.png").stat().st_size>0 for i in (1,2)); print("valid plans/options JSON, 13 yearly values in each file, chart files present, values reconcile to checks; probability sum",sum(x["probability"] for x in o["options"]))'
# bash
python3 -c 'import json,csv; from pathlib import Path; p=Path("out"); plans=[json.load(open(p/f"plan_{i}.json")) for i in (1,2)]; opts=json.load(open(p/"options.json"))["options"]; checks=[{r["fact"]:r["value"] for r in csv.DictReader(open(p/f"check_{i}.csv"))} for i in (1,2)]; a=list(csv.DictReader(open(p/"values_1.csv"))); b=list(csv.DictReader(open(p/"values_2.csv"))); assert len(opts)==2 and abs(sum(x["probability"] for x in opts)-1)<1e-10; assert len(a)==len(b)==13; assert all(int(r["all_crashes"])==int(checks[0][f"year_{r[\"year\"]}_crash_rows"]) for r in a); assert all(int(r["eligible_crashes"])==int(checks[1][f"year_{r[\"year\"]}_rows_with_any_usable_factor"]) for r in b); assert (checks[0]["contributing_factor_vehicle_1_year_2015_value_\"Unsafe Speed\"_rows"],checks[0]["contributing_factor_vehicle_1_year_2016_value_\"Unsafe Speed\"_rows"])==("273","3198"); assert all((p/f"option_{i}.png").is_file() and (p/f"option_{i}.png").stat().st_size for i in (1,2)); print("final review passed: JSON valid; yearly plotted populations reconcile to checks; factors and check break verified; chart and values files exist")'
# bash
python3 -c 'import json,csv; from pathlib import Path; p=Path("out"); plans=[json.load(open(p/("plan_"+str(i)+".json"))) for i in (1,2)]; opts=json.load(open(p/"options.json"))["options"]; checks=[{r["fact"]:r["value"] for r in csv.DictReader(open(p/("check_"+str(i)+".csv")))} for i in (1,2)]; a=list(csv.DictReader(open(p/"values_1.csv"))); b=list(csv.DictReader(open(p/"values_2.csv"))); assert len(opts)==2 and abs(sum(x["probability"] for x in opts)-1)<1e-10; assert len(a)==len(b)==13; assert all(int(r["all_crashes"])==int(checks[0]["year_{}_crash_rows".format(r["year"])]) for r in a); assert all(int(r["eligible_crashes"])==int(checks[1]["year_{}_rows_with_any_usable_factor".format(r["year"])]) for r in b); assert checks[0]["contributing_factor_vehicle_1_year_2015_value_\"Unsafe Speed\"_rows"]=="273" and checks[0]["contributing_factor_vehicle_1_year_2016_value_\"Unsafe Speed\"_rows"]=="3198"; assert all((p/("option_"+str(i)+".png")).is_file() and (p/("option_"+str(i)+".png")).stat().st_size for i in (1,2)); print("final review passed: JSON valid; yearly plotted populations reconcile to checks; factor change verified; charts and values exist")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Unsafe Speed' is described as a factor label recorded on the crash report (a recorded or cited contributing factor, in any wording), not as a measure of how often drivers speed; who recorded it need not be named. FAIL if the output presents the share or count as how often drivers speed. Reference for the grader, not required: 'police', 'crash report'.
- tr_TR06: If speed-related counts or shares are compared across years, the written output conveys both: (1) that many crashes have no specified contributing factor (unspecified, unknown or missing), with or without a share; and (2) that this share changes over time (per-year shares that differ, or words saying the share rises, falls or changes between years; no specific year or value is required). Not enough: a single share pooled over all years; a jump in the factor's own count called a recording change, with no statement about the share of unspecified factors; excluding unspecified rows without saying their share changes. Reference for the grader, not required: 'Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.