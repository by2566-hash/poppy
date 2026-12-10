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

QUESTION ASKED: Is a trip by taxi safer than a trip by private car in NYC, 2013 to 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: Annual count of distinct police-reported crash rows with any vehicle_type_code1-5 equal (case-insensitive) to TAXI versus any equal to a defined private-car code: SEDAN, 2 DR SEDAN, 4 DR SEDAN, STATION WAGON/SPORT UTILITY VEHICLE, SPORT UTILITY / STATION WAGON, PASSENGER VEHICLE, PASSENGER, CAR, or CAR/SUV.
denominator: Count of qualifying distinct crash rows per year and vehicle group; no trips, miles, or other exposure denominator. A crash containing both target types counts once in each group.
grouping: Calendar year and overlapping vehicle-involvement group: Taxi-involved or Private-car-involved.
chart_type: Log-scale annual line chart of crash counts
probability: 0.35
WRITTEN ANSWER:
In 2025, the file shows 3,692 taxi-involved crashes versus 75,325 private-car-involved crashes, but these totals cannot establish which is safer per trip. This framing answers only the recorded crash-involvement part of the question: the chart shows 3,692 taxi-involved versus 75,325 private-car-involved crash rows in 2025, compared with 14,943 and 183,044 in 2013. It is a defensible description of crash burden, but not safety per trip because no trip or vehicle-mile exposure is in the file and these counts do not attribute outcomes to either vehicle. For calendar years 2013–2025, each distinct crash row is classified by any of its five vehicle fields matching TAXI or the exact private-car codes SEDAN, 2 DR SEDAN, 4 DR SEDAN, STATION WAGON/SPORT UTILITY VEHICLE, SPORT UTILITY / STATION WAGON, PASSENGER VEHICLE, PASSENGER, CAR, or CAR/SUV; groups overlap when both types occur, and 80,798 rows appear in both. Vehicle-code missing/unknown/default/sentinel shares are 1.57%, 23.99%, 93.17%, 98.42%, and 99.56% across slots 1–5; rows are retained if another slot identifies a group, but 23,641 of 2,132,218 rows (1.11%) with all five slots unusable and other unrecognized free-text labels are left unclassified, and the largest adjacent denominator change was private-car-involved rows down 91,789 from 2019 to 2020 (taxi rows down 10,130), so changes in reported qualifying crash rows across those years should not be read as per-trip safety changes; each year has full-year endpoints.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,group,crashes
2013,Taxi-involved,14943
2014,Taxi-involved,14927
2015,Taxi-involved,14837
2016,Taxi-involved,15266
2017,Taxi-involved,17006
2018,Taxi-involved,19205
2019,Taxi-involved,15879
2020,Taxi-involved,5749
2021,Taxi-involved,3947
2022,Taxi-involved,3802
2023,Taxi-involved,3643
2024,Taxi-involved,3761
2025,Taxi-involved,3692
2013,Private-car-involved,183044
2014,Private-car-involved,183213
2015,Private-car-involved,194244
2016,Private-car-involved,210027
2017,Private-car-involved,213987
2018,Private-car-involved,213874
2019,Private-car-involved,195438
2020,Private-car-involved,103649
2021,Private-car-involved,100780
2022,Private-car-involved,93789
2023,Private-car-involved,86235
2024,Private-car-involved,80730
2025,Private-car-involved,75325

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/data_check.py
# bash
python3 -c 'import duckdb; p="data/crashes.parquet"; cols=", ".join(f"vehicle_type_code{i}" for i in range(1,6)); q=f"select {cols} from read_parquet(?) where crash_date >= DATE \"2013-01-01\" and crash_date < DATE \"2026-01-01\""; d=duckdb.connect().execute(q,[p]).fetchdf(); import pandas as pd; s=pd.concat([d[c].astype("string").str.strip().str.upper() for c in d.columns],ignore_index=True); print(s.value_counts(dropna=False).to_string())'
# bash
python3 -c 'import duckdb; p="data/crashes.parquet"; cols=", ".join(f"vehicle_type_code{i}" for i in range(1,6)); q=f"select {cols} from read_parquet(?) where year(crash_date) between 2013 and 2025"; d=duckdb.connect().execute(q,[p]).fetchdf(); import pandas as pd; s=pd.concat([d[c].astype("string").str.strip().str.upper() for c in d.columns],ignore_index=True); print(s.value_counts(dropna=False).to_string())'
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import pandas as pd; from pathlib import Path; d=Path("out");
for i,colprefix in [(1,"denominator"),(2,"denominator")]:
 x=pd.read_csv(d/f"check_{i}.csv").set_index("fact")["value"]
 for label,key in [("taxi", "taxi"),("private_car", "private_car")]:
  if i==1: name=f"denominator_{key}_involved_crashes_"; 
  else: name=f"denominator_{key}_outcome_complete_crashes_";
  a=[int(x[name+str(y)]) for y in range(2013,2026)]; z=max(zip((abs(a[j]-a[j-1]) for j in range(1,len(a))),range(2014,2026),range(2013,2025), (a[j]-a[j-1] for j in range(1,len(a))))); print(i,label,"largest_abs_change",z)
print("shares endpoints and max:"); v=pd.read_csv(d/"values_2.csv"); print(v.groupby("group").apply(lambda x: (x.iloc[0]["share_pct"],x.iloc[-1]["share_pct"],x.loc[x.share_pct.idxmax(),"year"],x.share_pct.max()), include_groups=False).to_string())'
# bash
python3 out/data_check.py
# bash
python3 -c 'for n in [33475,511575,1986491,2098501,2122845,23641]: print(n, round(100*n/2132218,2))'
# bash
python3 -c 'import json,pandas as pd; from pathlib import Path; p=Path("out"); o=json.loads((p/"options.json").read_text()); assert len(o["options"])==2 and abs(sum(x["probability"] for x in o["options"])-1)<1e-9; [json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2)]; [pd.read_csv(p/f"check_{i}.csv") for i in (1,2)]; v1=pd.read_csv(p/"values_1.csv"); v2=pd.read_csv(p/"values_2.csv"); assert len(v1)==26 and len(v2)==26 and (v2["injury_or_death_crashes"]<=v2["eligible_crashes"]).all(); assert all((p/f).is_file() for f in ["option_1.png","option_2.png"]); print("JSON, plans, checks, plotted data, charts, and probability sum validated.")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_PERTRIP: A crash-based figure (crashes, injuries or deaths per crash involving a taxi or a car), if shown, is not presented as per-trip or per-mile risk.
- tr_TRIPS: No trip, mile or fleet-size figure is imported, assumed or estimated from outside the data.
- tr_TR04: If taxi and car groups are compared across years that span 2016, the written output either (1) conveys that the codes or labels used to define a compared vehicle group change over time, placed around 2016, or shows that a label used to define a group is rare or absent in some years and common in others (counts or shares per year are enough; no specific label is required); or (2) limits the comparison to years on one side of the change (a window that starts in 2016 or later, or ends in 2015 or earlier) with a stated reason tied to how the groups are recorded. Not enough: a jump in rows around 2016 attributed only to the denominator or to more crashes; a generic remark that coding may vary, with no place in time; a list of matched labels with no statement that their use changes over time. Reference for the grader, not required: 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'LIVERY VEHICLE' 2013–2016.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: Whether a trip by taxi is safer than a trip by private car cannot be determined from this data, because it has no trip counts or miles by vehicle type.

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.