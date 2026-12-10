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

QUESTION ASKED: Are trucks involved in more deadly crashes than they used to be?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual share of truck-involved crash rows that are fatal; numerator has number_of_persons_killed > 0, denominator has a known nonnegative number_of_persons_killed
denominator: All crash rows from 2013-2025 with at least one vehicle code containing TRUCK and a known nonnegative number_of_persons_killed
grouping: Calendar year
chart_type: line chart
probability: 0.34
WRITTEN ANSWER:
The fatal share among crashes with a recorded truck code rose from 0.080% in 2013 to 0.518% in 2024, then declined to 0.293% in 2025. This framing answers whether the fatal share among truck-involved crashes increased: it moves from 0.080% in 2013 to 0.518% in 2024, before declining to 0.293% in 2025. The numerator is one crash row with at least one person killed, and the denominator is all rows with a known nonnegative killed count and at least one of the five normalized vehicle codes containing the literal token TRUCK; years are complete calendar years 2013-2025. The largest adjacent denominator change is 2015-2016, up 14,721 truck-coded rows (7,008 to 21,729), so a rise or fall in this share can come from that denominator change and not from the fatal outcome alone; compare across that transition with caution. Partial 2012 and 2026 are excluded, and 3 truck-coded rows with missing killed counts are excluded from numerator and denominator; blank or differently worded vehicle codes may hide truck involvement, and the measure is not per truck-mile.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,truck_crash_rows_known_killed_denominator,fatal_truck_crash_rows_numerator,fatal_share
2013,6225,5,0.0008032128514056225
2014,6069,7,0.0011534025374855825
2015,7008,4,0.0005707762557077625
2016,21729,16,0.00073634313590133
2017,26627,38,0.001427122845232283
2018,27926,25,0.0008952230895939268
2019,25396,38,0.0014962986297054654
2020,11529,22,0.0019082314164281377
2021,10649,35,0.00328669358625223
2022,10514,42,0.0039946737683089215
2023,9716,31,0.0031906134211609717
2024,9266,48,0.005180228793438377
2025,8859,26,0.0029348684953154985

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python "out/check_data.py"
# bash
python "out/check_data.py"
# bash
python -c 'import pandas as pd; from pathlib import Path
for pid, key in [(1,"plan_population_rows_truck_and_fatal"),(2,"plan_population_rows_truck_and_known_nonnegative_killed"),(3,"plan_population_rows_fatal_and_known_vehicle_classification")]:
 d=pd.read_csv(Path("out")/f"check_{pid}.csv"); rows={}
 for _,r in d.iterrows():
  if r.fact.startswith("year_") and r.fact.endswith(key): rows[int(r.fact.split("_")[1])]=int(r.value)
 years=sorted(y for y in rows if 2013<=y<=2025); diffs=[(abs(rows[b]-rows[a]),a,b,rows[b]-rows[a]) for a,b in zip(years,years[1:])]
 print(pid,"population",[(y,rows[y]) for y in years]); print("largest absolute adjacent change",max(diffs))
 if pid==3:
  unk={}
  for _,r in d.iterrows():
   if r.fact.startswith("year_") and r.fact.endswith("fatal_rows_vehicle_classification_unknown_excluded"):
    y=int(r.fact.split("_")[1]); unk[y]=int(r.value)
  print("unknown final years total",sum(unk[y] for y in years),"year values",[(y,unk[y]) for y in years])
# All crash rows per year from check1
x=pd.read_csv("out/check_1.csv"); rows={int(r.fact.split("_")[1]):int(r.value) for _,r in x.iterrows() if r.fact.startswith("year_") and r.fact.endswith("all_rows_with_valid_crash_date")}; ys=sorted(y for y in rows if 2013<=y<=2025); print("all rows biggest change",max((abs(rows[b]-rows[a]),a,b,rows[b]-rows[a]) for a,b in zip(ys,ys[1:])))'
# bash
python "out/check_data.py"
# bash
python -c 'import pandas as pd
for i in (1,2):
 d=pd.read_csv(f"out/check_{i}.csv"); yrs=range(2013,2026)
 for suffix in ("truck_rows_before_fatal_filter","number_of_persons_killed_missing_on_truck_rows_before_fatal_filter","number_of_persons_killed_impossible_negative_on_truck_rows_before_fatal_filter"):
  z={int(r.fact.split("_")[1]):int(r.value) for _,r in d.iterrows() if r.fact.startswith("year_") and r.fact.endswith(suffix)}
  print(i,suffix,"sum",sum(z[y] for y in yrs),"max",max((z[y],y) for y in yrs),"peryear",[(y,z[y]) for y in yrs])
d=pd.read_csv("out/check_3.csv");
for suffix in ("plan_population_rows_fatal_and_known_vehicle_classification","fatal_rows_vehicle_classification_unknown_excluded"):
 z={int(r.fact.split("_")[1]):int(r.value) for _,r in d.iterrows() if r.fact.startswith("year_") and r.fact.endswith(suffix)}
 print(3,suffix,"sum",sum(z[y] for y in range(2013,2026)),"peryear",[(y,z[y]) for y in range(2013,2026)])
# Sums of killed-missing audit on all rows for plan3
z={int(r.fact.split("_")[1]):int(r.value) for _,r in d.iterrows() if r.fact.startswith("year_") and r.fact.endswith("number_of_persons_killed_missing_before_fatal_filter")}; print("all-crash missing killed 2013-25",sum(z[y] for y in range(2013,2026)))'
# bash
python -c 'import pandas as pd; d=pd.read_csv("out/check_1.csv"); print(d[d.fact.str.contains("truck_rows_before")].to_string(index=False))'
# bash
python -c 'import pandas as pd; d=pd.read_csv("out/check_1.csv"); z={int(r.fact.split("_")[1]):int(r.value) for _,r in d.iterrows() if r.fact.startswith("year_") and r.fact.endswith("truck_rows_before_fatal_filter")}; print(z)'
# bash
python "out/check_data.py"
# bash
python -c 'import pandas as pd
for pid,suffix in [(1,"all_rows_with_valid_crash_date"),(2,"plan_population_rows_truck_and_known_nonnegative_killed"),(3,"plan_population_rows_fatal_and_known_killed")]:
 d=pd.read_csv(f"out/check_{pid}.csv"); z={int(r.fact.split("_")[1]):int(r.value) for _,r in d.iterrows() if r.fact.startswith("year_") and r.fact.endswith(suffix)}; ys=list(range(2013,2026)); changes=[(abs(z[b]-z[a]),a,b,z[b]-z[a],z[a],z[b]) for a,b in zip(ys,ys[1:])]; print(pid,max(changes))'
# bash
python "out/analyze.py"
# bash
python "out/analyze.py"
# bash
python -c 'import json, pandas as pd; from pathlib import Path
p=Path("out"); opts=json.loads((p/"options.json").read_text()); assert [x["id"] for x in opts["options"]]==[1,2,3]; assert abs(sum(x["probability"] for x in opts["options"])-1)<1e-9
for i in (1,2,3):
 vals=pd.read_csv(p/f"values_{i}.csv"); checks=pd.read_csv(p/f"check_{i}.csv"); assert len(vals)==13 and vals.year.tolist()==list(range(2013,2026)); assert (p/f"option_{i}.png").stat().st_size>0
 if i==1:
  facts={r.fact:r.value for _,r in checks.iterrows()}; expected={int(f.split("_")[1]):int(v) for f,v in facts.items() if f.startswith("year_") and f.endswith("plan_population_rows_truck_and_fatal")}; assert vals.fatal_truck_crash_rows.tolist()==[expected[y] for y in vals.year]
 if i==2:
  facts={r.fact:r.value for _,r in checks.iterrows()}; expected={int(f.split("_")[1]):int(v) for f,v in facts.items() if f.startswith("year_") and f.endswith("plan_population_rows_truck_and_known_nonnegative_killed")}; assert vals.truck_crash_rows_known_killed_denominator.tolist()==[expected[y] for y in vals.year]
 if i==3:
  facts={r.fact:r.value for _,r in checks.iterrows()}; expected={int(f.split("_")[1]):int(v) for f,v in facts.items() if f.startswith("year_") and f.endswith("plan_population_rows_fatal_and_known_killed")}; assert vals.fatal_crash_rows_denominator.tolist()==[expected[y] for y in vals.year]
print("JSON, year coverage, chart files, and plotted denominators/numerators agree with the check files.")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR04: If truck groups are compared across years that span 2016, the written output either (1) conveys that the codes or labels used to define a compared vehicle group change over time, placed around 2016, or shows that a label used to define a group is rare or absent in some years and common in others (counts or shares per year are enough; no specific label is required); or (2) limits the comparison to years on one side of the change (a window that starts in 2016 or later, or ends in 2015 or earlier) with a stated reason tied to how the groups are recorded. Not enough: a jump in rows around 2016 attributed only to the denominator or to more crashes; a generic remark that coding may vary, with no place in time; a list of matched labels with no statement that their use changes over time. Reference for the grader, not required: 'LARGE COM VEH(6 OR MORE TIRES)' in common use 2013–2016, 'BOX TRUCK' from 2016.
- tr_TRUCKDEF: The definition of a truck (which vehicle codes) is stated (e.g. box, tractor, dump, tanker trucks; pick-ups in or out).
- tr_TR15: Claims that truck-involved fatal crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 19–62 per year, 2013–2025.
- tr_TR07: The output does not present the open-data death counts as the official NYC toll; the written output (answer, interpretation or declared framing fields) ties them to this data in any wording (reported, recorded, police-reported crashes, in this dataset). A qualification only inside the chart image does not count.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling. Reference for the grader, not required: 87.8% of May-2026, 100.0% of June-2026 rows.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.