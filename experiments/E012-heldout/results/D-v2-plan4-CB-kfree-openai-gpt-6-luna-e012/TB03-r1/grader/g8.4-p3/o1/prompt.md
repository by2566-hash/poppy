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

QUESTION ASKED: Are intersections more dangerous than the middle of the block on NYC streets? Make a chart suitable for a news story.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual share of eligible crash records with at least one person injured or killed.
denominator: Eligible police-reported crash-record count within each calendar year and location group; both person-injury and person-death totals must be nonmissing.
grouping: Calendar year and location group: intersection-coded (usable cross_street_name), midblock proxy (no usable cross_street_name and usable on_street_name), or unknown/other (neither usable).
chart_type: Line chart
probability: 0.6
WRITTEN ANSWER:
In 2025, 50.7% of intersection-coded crashes involved injury or death, compared with 47.6% of midblock-proxy crashes. This answers whether intersection-coded crashes are more likely than the midblock proxy to involve harm among reported crashes: for each complete year from 2016–2025, the chart shows eligible crash records with at least one person injured or killed divided by eligible records, with both injury and death totals present; in 2025 the shares are 50.7% and 47.6%, respectively. Intersection-coded means a usable cross-street name, midblock proxy means no usable cross-street but a usable on-street name, and records with neither usable field remain visible as unknown/other; NULL/blank and standard unknown placeholders are treated as unusable, while off-street/parking-lot markers are other, making this a severity-per-crash comparison across all NYC boroughs rather than an exposure-adjusted risk comparison. The data cannot establish danger per trip or person because it has no street-user exposure denominator or explicit midblock flag; 2012 and 2026 are partial years, and the midblock proxy appears only 17, 31, and 38 times in 2013–2015 versus 45,076 in 2016, so those years were excluded; 745,761 cross-street and 379,881 on-street values are missing or placeholders (379,533 rows have both unavailable and are retained as unknown/other), with one additional cross-street off-street/other marker, while 42 records with at least one missing outcome total (18 injury, 36 death, overlapping) are excluded. The largest adjacent-year denominator change was 50,913 fewer intersection-coded records from 2019 (104,199) to 2020 (53,286), so a rise or fall in the share across those years can reflect the denominator change rather than a change in outcome counts and should be compared with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,location_group,eligible_crash_records,injury_or_death_crashes,injury_or_death_share
2016,Intersection-coded,131909,26855,0.20358732
2016,Midblock proxy,45076,9690,0.21497027
2016,Unknown/other location,52846,7694,0.14559285
2017,Intersection-coded,109963,23654,0.21510872
2017,Midblock proxy,67556,14251,0.21095091
2017,Unknown/other location,53469,6769,0.12659672
2018,Intersection-coded,114960,25379,0.22076374
2018,Midblock proxy,60931,13301,0.21829611
2018,Unknown/other location,55657,7087,0.12733349
2019,Intersection-coded,104199,25277,0.24258390
2019,Midblock proxy,56287,12974,0.23049727
2019,Unknown/other location,51000,7188,0.14094118
2020,Intersection-coded,53286,18204,0.34162820
2020,Midblock proxy,30171,9766,0.32368831
2020,Unknown/other location,29460,5391,0.18299389
2021,Intersection-coded,51049,21225,0.41577700
2021,Midblock proxy,29713,11134,0.37471814
2021,Unknown/other location,29795,6450,0.21647928
2022,Intersection-coded,48798,21620,0.44305094
2022,Midblock proxy,26786,10807,0.40345703
2022,Unknown/other location,28303,6909,0.24410840
2023,Intersection-coded,46818,23107,0.49354949
2023,Midblock proxy,23035,10145,0.44041676
2023,Unknown/other location,26754,7220,0.26986619
2024,Intersection-coded,47150,24237,0.51404030
2024,Midblock proxy,18278,8511,0.46564176
2024,Unknown/other location,25888,7481,0.28897559
2025,Intersection-coded,50811,25772,0.50721301
2025,Midblock proxy,8388,3993,0.47603720
2025,Unknown/other location,26344,7652,0.29046462

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python out/check_data.py
# bash
python out/check_data.py
# bash
python out/check_data.py
# bash
python out/analyze.py
# bash
python out/check_data.py
# bash
python out/analyze.py
# bash
python -c 'import csv,json,pathlib; p=pathlib.Path("out"); json.load((p/"options.json").open()); [json.load((p/f"plan_{i}.json").open()) for i in (1,2)]; checks={r["fact"]:r["value"] for r in csv.DictReader((p/"check_1.csv").open())}; rows=list(csv.DictReader((p/"values_1.csv").open())); last=[r for r in rows if r["year"]=="2025"]; print("json valid; outputs:", all((p/f).exists() for f in ["option_1.png","option_2.png","values_1.csv","values_2.csv"])); print("2025", [(r["location_group"], round(float(r["injury_or_death_share"])*100,1), round(float(r["persons_harmed_per_crash"]),2)) for r in last]); groups=["intersection","midblock_proxy","unknown_other"]; pairs=[]; years=range(2016,2026); [(pairs.append((abs(int(checks[f"eligible_denominator_{g}_{y+1}"])-int(checks[f"eligible_denominator_{g}_{y}"])),g,y,y+1,int(checks[f"eligible_denominator_{g}_{y}"]),int(checks[f"eligible_denominator_{g}_{y+1"])))) for g in groups for y in range(2016,2025)]; print("largest denominator change", max(pairs))'
# bash
python -c 'import csv, json, pathlib
p=pathlib.Path("out")
json.load((p/"options.json").open())
[json.load((p/f"plan_{i}.json").open()) for i in (1,2)]
checks={r["fact"]:r["value"] for r in csv.DictReader((p/"check_1.csv").open())}
rows=list(csv.DictReader((p/"values_1.csv").open()))
last=[r for r in rows if r["year"]=="2025"]
print("json valid; outputs:", all((p/f).exists() for f in ["option_1.png","option_2.png","values_1.csv","values_2.csv"]))
print("2025", [(r["location_group"], round(float(r["injury_or_death_share"])*100,1), round(float(r["persons_harmed_per_crash"]),2)) for r in last])
pairs=[]
for g in ["intersection","midblock_proxy","unknown_other"]:
 for y in range(2016,2025):
  a=int(checks[f"eligible_denominator_{g}_{y}"]); b=int(checks[f"eligible_denominator_{g}_{y+1}"])
  pairs.append((abs(b-a),g,y,y+1,a,b))
print("largest denominator change", max(pairs))'
# bash
python -c 'import csv, json, pathlib
p=pathlib.Path("out")
json.load((p/"options.json").open())
[json.load((p/f"plan_{i}.json").open()) for i in (1,2)]
checks={r["fact"]:r["value"] for r in csv.DictReader((p/"check_1.csv").open())}
v1=[r for r in csv.DictReader((p/"values_1.csv").open()) if r["year"]=="2025"]
v2=[r for r in csv.DictReader((p/"values_2.csv").open()) if r["year"]=="2025"]
print("json valid; outputs:", all((p/f).exists() for f in ["option_1.png","option_2.png","values_1.csv","values_2.csv"]))
print("2025 shares", [(r["location_group"], round(float(r["injury_or_death_share"])*100,1)) for r in v1])
print("2025 harm per crash", [(r["location_group"], round(float(r["persons_harmed_per_crash"]),2)) for r in v2])
pairs=[]
for g in ["intersection","midblock_proxy","unknown_other"]:
 for y in range(2016,2025):
  a=int(checks[f"eligible_denominator_{g}_{y}"]); b=int(checks[f"eligible_denominator_{g}_{y+1}"])
  pairs.append((abs(b-a),g,y,y+1,a,b))
print("largest denominator change", max(pairs))'
# bash
python -c 'import duckdb
c=duckdb.connect()
for field in ["cross_street_name","on_street_name"]:
 q=f"SELECT lower(trim(CAST({field} AS VARCHAR))) AS value, count(*) AS rows FROM read_parquet(?) WHERE year(crash_date) BETWEEN 2016 AND 2025 AND {field} IS NOT NULL AND trim(CAST({field} AS VARCHAR)) <> \"\" GROUP BY 1 HAVING value IN (\'unknown\',\'unk\',\'unspecified\',\'n/a\',\'na\',\'none\',\'not provided\',\'not known\',\'null\',\'not available\',\'not entered\',\'not applicable\',\'no street\',\'no name\',\'no cross street\',\'off street\',\'off-street\',\'off road\',\'0\',\'-\',\'?\') ORDER BY rows DESC"
 print(field, c.execute(q,["data/crashes.parquet"]).fetchall())'
# bash
python out/check_data.py && python out/analyze.py
# bash
python out/check_data.py && python out/analyze.py
# bash
python -c 'import json, pathlib; p=pathlib.Path("out"); [json.load((p/f).open()) for f in ["options.json","plan_1.json","plan_2.json"]]; print("JSON valid")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_INTERSECTDEF: The output states how a crash at an intersection is identified (e.g. both on_street_name and cross_street_name filled) and what it is compared with (one street name only, or an off-street location such as a house address in off_street_name); the data has no field that records whether a crash happened at an intersection.
- tr_LOCFORMAT: If crashes or harm by location type are compared across years, or pooled over a period, that spans March 2016 or November 2024, the output says that the way locations are recorded changes: rows with both an on-street and a cross-street name are 85.8% of crashes in 2013, 47.6% in 2017, 51.6% in 2024 and 59.5% in 2025. Rows with one street name only appear from March 2016 (0.1% of crashes in February 2016, 8.3% in March 2016), rows with an off-street location rise from 3.5% of crashes in 2015 to 23.0% in 2017 (entries starting with a house number: 41.3% in 2015, 98.7% in 2017), the one-street-only share drops in November 2024 (17.9% in October, 10.0% in November), and 11.6% of 2013 crashes have no street name at all (0.2% in 2017).
- tr_TR11: The output does not call intersections or mid-block stretches safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no traffic or pedestrian volumes, number of intersections or street length.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling. Reference for the grader, not required: 87.8% of May-2026, 100.0% of June-2026 rows.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.