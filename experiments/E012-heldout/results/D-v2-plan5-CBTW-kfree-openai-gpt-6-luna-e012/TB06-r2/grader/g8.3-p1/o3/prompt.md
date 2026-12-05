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

QUESTION ASKED: Where in New York City are crashes rising the fastest?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Largest positive year-over-year percentage change in police-reported motor vehicle crash counts by borough, calculated as (current-year count minus previous-year count) divided by the previous-year count.
denominator: Previous year's count of crash rows assigned to the same recognized borough; no population, traffic, or road-mile exposure denominator.
grouping: Five recognized boroughs: Bronx, Brooklyn, Manhattan, Queens, and Staten Island.
chart_type: Horizontal bar chart
probability: 0.2
WRITTEN ANSWER:
By relative growth, Staten Island had the largest one-year increase: 11.6% from 2020 to 2021 (2,388 to 2,665 crashes). Across complete calendar years 2013–2025, I grouped crash rows into the five recognized boroughs and calculated each neighboring year's percentage change as (current count minus previous count) divided by the previous-year borough count; Staten Island's largest increase was 11.6%, from 2,388 in 2020 to 2,665 in 2021. This answers 'fastest' as relative rather than absolute growth, a useful comparison across boroughs with different starting counts, but leaves finer ZIP-code patterns and population-, traffic-, or road-mile-adjusted risk unanswered. The check found 659,713 of 2,132,218 rows in 2013–2025 (30.94%) had a missing, unknown, default, or unrecognized borough; the share changed from 24.91% (54,234 rows) in 2015 to 33.30% (76,527) in 2016 (+8.39 percentage points), reached 38.12% (88,053) in 2017, and was 19.91% (17,031) in 2025, so I excluded unlocatable rows and partial 2012 and 2026 to use full calendar years. The eligible annual population fell by 63,335 rows from 137,024 in 2019 to 73,689 in 2020, so yearly count comparisons can reflect denominator changes as well as crashes, while percentage changes are divided by prior-year borough counts; the 2015–2016 shift in borough completeness also means apparent changes can reflect recording, and I keep all complete years with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
location,from_year,to_year,count_before,count_after,largest_positive_annual_increase_percent,interval,axis_label
BROOKLYN,2024,2025,22785,24303,6.662277814351547,2024–2025,BROOKLYN  (2024–2025)
QUEENS,2017,2018,38627,41278,6.863075051130038,2017–2018,QUEENS  (2017–2018)
BRONX,2014,2015,19688,21258,7.974400650142218,2014–2015,BRONX  (2014–2015)
MANHATTAN,2024,2025,11903,13229,11.140048727211628,2024–2025,MANHATTAN  (2024–2025)
STATEN ISLAND,2020,2021,2388,2665,11.59966499162479,2020–2021,STATEN ISLAND  (2020–2021)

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
- tr_TR11: The output does not call an area safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no population, traffic volume or road length by area).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_STREETNORM: If street names are compared across years that span 2021, names are normalised (trimmed) first, or the output notes that names are padded with spaces in older records (99.7% of named rows in 2020, 23.4% in 2021, 0.0% in 2022); a comparison that splits one street into padded and unpadded variants fails.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.