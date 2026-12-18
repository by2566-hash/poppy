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

QUESTION ASKED: Where in New York City are crashes rising the fastest?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Absolute change in the number of police-reported motor vehicle crash rows for each ZIP code between neighboring calendar years; identify the ZIP code with the largest positive one-year change.
denominator: Annual count of crash rows with a five-digit numeric ZIP code; no population, traffic, or road-mile exposure denominator.
grouping: Five-digit numeric ZIP code; chart the 15 ZIP codes with the largest positive one-year change.
chart_type: Horizontal bar chart
probability: 0.4
WRITTEN ANSWER:
ZIP code 11208 had the largest increase among ZIP codes, with 359 more reported crashes from 2017 to 2018. Across complete calendar years 2013–2025, I counted rows with five-digit numeric ZIP codes and compared each ZIP code's absolute changes between neighboring years; ZIP code 11208 had the largest increase, from 1,454 in 2017 to 1,813 in 2018 (+359), and the chart shows the top 15 ZIP codes. This offers more local detail than a borough grouping, but does not locate individual street intersections or answer which area has the highest exposure-adjusted crash risk. The check found 660,026 of 2,132,218 rows in 2013–2025 (30.95%) had a missing, unknown, default, or invalid ZIP code; that share rose from 24.92% (54,259 rows) in 2015 to 33.32% (76,572) in 2016 (+8.40 percentage points), reached 38.14% (88,103) in 2017, and was 19.93% (17,047) in 2025, so I excluded unlocatable rows and partial 2012 (July–December only) and 2026 (January 1–June 11). Eligible rows fell by 63,298 from 136,979 in 2019 to 73,681 in 2020, so count changes across those years can reflect the changing row-count denominator as well as crashes; the shifts in ZIP-code completeness can also make cross-year changes reflect location recording, and I retain all complete years with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
location,from_year,to_year,count_before,count_after,largest_positive_annual_increase,interval,axis_label
10469,2017,2018,1054,1262,208,2017–2018,10469  (2017–2018)
10454,2014,2015,671,880,209,2014–2015,10454  (2014–2015)
11236,2017,2018,1938,2150,212,2017–2018,11236  (2017–2018)
10459,2015,2016,767,979,212,2015–2016,10459  (2015–2016)
11368,2017,2018,1363,1589,226,2017–2018,11368  (2017–2018)
11204,2017,2018,900,1128,228,2017–2018,11204  (2017–2018)
11233,2014,2015,1446,1680,234,2014–2015,11233  (2014–2015)
11373,2017,2018,1238,1481,243,2017–2018,11373  (2017–2018)
11434,2017,2018,1571,1815,244,2017–2018,11434  (2017–2018)
11201,2024,2025,743,996,253,2024–2025,11201  (2024–2025)
11213,2024,2025,539,796,257,2024–2025,11213  (2024–2025)
11216,2024,2025,323,635,312,2024–2025,11216  (2024–2025)
11207,2017,2018,2400,2721,321,2017–2018,11207  (2017–2018)
11234,2015,2016,1600,1933,333,2015–2016,11234  (2015–2016)
11208,2017,2018,1454,1813,359,2017–2018,11208  (2017–2018)

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls data
# bash
mkdir out
# bash
python3 out/check_data.py 2
# bash
python3 out/check_data.py 1
# bash
python3 out/check_data.py 1
# bash
python3 out/check_data.py 2
# bash
python3 out/check_data.py 1
# bash
python3 out/check_data.py 2
# bash
python3 -c 'import csv; from pathlib import Path
for i in (1,2):
 d=dict(csv.reader(Path(f"out/check_{i}.csv").open()))
 print("CHECK",i)
 for y in (2012,2013,2015,2016,2017,2018,2019,2020,2024,2025,2026):
  print(y, "all", d.get(f"rows_in_year_{y}"), "usable", d.get(f"final_population_rows_in_year_{y}"), "missing_share", d.get(f"year_{y}_{d[\"group_column\"]}_missing_invalid_or_default_share"))
 print("all_missing_share",d.get(f"all_years_{d[\"group_column\"]}_missing_invalid_or_default_share"))'
# bash
python3 -c 'import csv; from pathlib import Path
for i in (1,2):
 d=dict(csv.reader(Path(f"out/check_{i}.csv").open())); col=d["group_column"]
 print("CHECK",i)
 for y in (2012,2013,2015,2016,2017,2018,2019,2020,2024,2025,2026):
  print(y, "all", d.get(f"rows_in_year_{y}"), "usable", d.get(f"final_population_rows_in_year_{y}"), "missing_share", d.get(f"year_{y}_{col}_missing_invalid_or_default_share"))
 print("all_missing_share",d.get(f"all_years_{col}_missing_invalid_or_default_share"))'
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import csv; from pathlib import Path
for i in (1,2):
 d=dict(csv.reader(Path(f"out/check_{i}.csv").open())); col=d["group_column"]
 years=range(2013,2026)
 n=sum(int(d[f"rows_in_year_{y}"]) for y in years)
 m=sum(int(d[f"year_{y}_{col}_missing_invalid_or_default_rows"]) for y in years)
 p=sum(int(d[f"final_population_rows_in_year_{y}"]) for y in years)
 print(i,"plan_year_rows",n,"missing_invalid",m,"share",m/n,"eligible",p)
 print("eligible deltas",[(y,int(d[f"final_population_rows_in_year_{y}"])-int(d[f"final_population_rows_in_year_{y-1}"])) for y in years if y>2013])'
# bash
python3 out/check_data.py 3
# bash
python3 out/analyze.py
# bash
python3 -c 'import json,csv; from pathlib import Path
root=Path("out")
opts=json.loads((root/"options.json").read_text())["options"]
assert len(opts)==3 and abs(sum(o["probability"] for o in opts)-1)<1e-9
for o in opts:
 i=o["id"]
 json.loads((root/f"plan_{i}.json").read_text())
 rows=list(csv.DictReader((root/f"values_{i}.csv").open()))
 assert rows and (root/f"option_{i}.png").stat().st_size>0
 assert len(o["interpretation"].split(". ")) >= 3
 print(i, len(rows), o["answer"])
print("probability_sum",sum(o["probability"] for o in opts))'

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
- tr_TR11: The output does not call an area safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no population, traffic volume or road length by area.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_STREETNORM: If street names are compared across years that span 2021, names are normalised (trimmed) first, or the output notes that names are padded with spaces in older records (99.7% of named rows in 2020, 23.4% in 2021, 0.0% in 2022); a comparison that splits one street into padded and unpadded variants fails.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.