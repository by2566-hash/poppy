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
metric: Annual reported persons injured plus persons killed per crash involving the TAXI code or passenger-car body-type proxy
denominator: Annual count of eligible crash rows involving the corresponding code group, excluding rows missing either persons-injured or persons-killed count
grouping: TAXI code involvement versus involvement with PASSENGER VEHICLE, SEDAN, 2 DR SEDAN, 4 DR SEDAN, CONVERTIBLE, SPORT UTILITY / STATION WAGON, or STATION WAGON/SPORT UTILITY VEHICLE; crash-level groups can overlap
chart_type: line chart (annual time series)
probability: 0.42
WRITTEN ANSWER:
The data cannot establish safety per trip, but in 2025 taxi-code crashes averaged 0.702 reported injured or killed persons per crash versus 0.566 for the passenger-car body-type proxy. For calendar years 2013–2025, this is the annual sum of number_of_persons_injured plus number_of_persons_killed divided by crash rows with both fields present; taxi involvement means exact trimmed, case-insensitive TAXI in any of the five vehicle-type fields, and the passenger-car proxy means any of PASSENGER VEHICLE, SEDAN, 2 DR SEDAN, 4 DR SEDAN, CONVERTIBLE, SPORT UTILITY / STATION WAGON, or STATION WAGON/SPORT UTILITY VEHICLE in any field. In 2025, reported casualties averaged 0.702 per taxi-code crash and 0.566 per passenger-car-proxy crash, making this a defensible measure of crash-wide casualty burden, but not a per-trip safety estimate because trip/distance exposure and private ownership are absent, casualties are not assigned to a vehicle, and the groups can overlap. The largest neighboring-year denominator change was a 91,947-row drop for the car proxy from 195,787 in 2019 to 103,840 in 2020; taxi rows also fell 10,130 from 15,879 to 5,749, so changes across those years may reflect the number and composition of recorded crashes rather than a change in per-trip risk and should be compared cautiously. Checks show 139,719 of 2,132,218 (6.6%) in-period crash rows had no selected vehicle code and were excluded; 33 selected-type rows missing either casualty field were also excluded rather than treated as zero, and 18,281 rows in the selected-type population had a blank/unknown/OTHER placeholder in vehicle_type_code1, retained for classification when another slot matched and the outcome fields were complete. The exact PASSENGER VEHICLE label occurred only through 2016, so the listed body-type aliases were used across years; every year from 2013 through 2025 has full date coverage in the file.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,vehicle_group,crash_rows,persons_injured,persons_killed,casualties_sum,casualties_per_crash
2013,Taxi-code involvement,14943,3511,10,3521,0.235629
2014,Taxi-code involvement,14927,3256,5,3261,0.218463
2015,Taxi-code involvement,14837,3081,9,3090,0.208263
2016,Taxi-code involvement,15266,3734,6,3740,0.244989
2017,Taxi-code involvement,17005,4412,14,4426,0.260276
2018,Taxi-code involvement,19201,5200,9,5209,0.271288
2019,Taxi-code involvement,15879,4676,9,4685,0.295044
2020,Taxi-code involvement,5749,2673,8,2681,0.466342
2021,Taxi-code involvement,3947,2706,6,2712,0.687104
2022,Taxi-code involvement,3802,2574,6,2580,0.678590
2023,Taxi-code involvement,3643,2653,5,2658,0.729618
2024,Taxi-code involvement,3761,2726,8,2734,0.726934
2025,Taxi-code involvement,3692,2584,9,2593,0.702329
2013,Passenger-car body-type proxy,183045,48201,212,48413,0.264487
2014,Passenger-car body-type proxy,183213,44111,173,44284,0.241708
2015,Passenger-car body-type proxy,194244,44537,171,44708,0.230164
2016,Passenger-car body-type proxy,210315,53699,179,53878,0.256178
2017,Passenger-car body-type proxy,214373,54654,177,54831,0.255774
2018,Passenger-car body-type proxy,214257,55895,185,56080,0.261742
2019,Passenger-car body-type proxy,195787,55371,169,55540,0.283676
2020,Passenger-car body-type proxy,103840,39901,205,40106,0.386229
2021,Passenger-car body-type proxy,100955,46073,211,46284,0.458462
2022,Passenger-car body-type proxy,93915,45598,206,45804,0.487718
2023,Passenger-car body-type proxy,86392,47089,181,47270,0.547157
2024,Passenger-car body-type proxy,80959,46649,174,46823,0.578354
2025,Passenger-car body-type proxy,75538,42572,164,42736,0.565755

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 -c 'import duckdb, pandas as pd
from pathlib import Path
p=Path("data/crashes.parquet")
con=duckdb.connect()
con.execute("CREATE VIEW crashes AS SELECT * FROM read_parquet(?)", [str(p)])
slots=[f"vehicle_type_code{i}" for i in range(1,6)]
unknown=["", "unknown", "unspecified", "not specified", "not provided", "n/a", "na", "unk", "null", "none", "other", "-", "not entered"]
slot_expr=" OR ".join([f"upper(trim(coalesce({c}, \'\'))) IN (\'TAXI\', \'PASSENGER VEHICLE\')" for c in slots])
base="crash_date >= DATE \'2013-01-01\' AND crash_date < DATE \'2026-01-01\'"
pop=f"({slot_expr})"
for pid in (1,2):
    rows=[]
    def add(f,v): rows.append({"fact":f,"value":str(v)})
    n=con.execute(f"SELECT count(*) FROM crashes WHERE {base} AND {pop}").fetchone()[0]
    add("population rows, 2013-2025 (union of matching code involvement)",n)
    counts=con.execute(f"SELECT year(crash_date), count(*) FROM crashes WHERE {base} AND {pop} GROUP BY 1 ORDER BY 1").fetchall()
    for y,c in counts: add(f"population rows in {y}",c)
    class_exprs={"TAXI":" OR ".join([f"upper(trim(coalesce({c}, \'\'))) = \'TAXI\'" for c in slots]),"PASSENGER VEHICLE":" OR ".join([f"upper(trim(coalesce({c}, \'\'))) = \'PASSENGER VEHICLE\'" for c in slots])}
    for label,expr in class_exprs.items():
        add(f"rows involving {label} code, 2013-2025",con.execute(f"SELECT count(*) FROM crashes WHERE {base} AND ({expr})").fetchone()[0])
        for y,c in con.execute(f"SELECT year(crash_date), count(*) FROM crashes WHERE {base} AND ({expr}) GROUP BY 1 ORDER BY 1").fetchall(): add(f"rows involving {label} code in {y}",c)
    years=con.execute(f"SELECT year(crash_date), min(crash_date), max(crash_date), count(*) FROM crashes WHERE {base} GROUP BY 1 ORDER BY 1").fetchall()
    for y,mn,mx,c in years: add(f"all crash rows in year {y} date coverage (min to max; row count)",f"{mn} to {mx}; {c}")
    for c in slots:
        miss=" OR ".join([f"{c} IS NULL",f"trim({c}) = \'\'",f"lower(trim(coalesce({c}, \'\'))) IN ("+", ".join("\'"+x+"\'" for x in unknown if x)+")"])
        v=con.execute(f"SELECT count(*) FROM crashes WHERE {base} AND ({miss})").fetchone()[0]
        add(f"{c} missing/unknown/default-placeholder rows on all 2013-2025 rows before vehicle filter",v)
        vpop=con.execute(f"SELECT count(*) FROM crashes WHERE {base} AND {pop} AND ({miss})").fetchone()[0]
        add(f"{c} missing/unknown/default-placeholder rows within selected population",vpop)
        # exact code-group membership requires no inferred free-text aliases; report placeholder counts by literal value
        defaults=con.execute(f"SELECT coalesce(nullif(trim({c}), \'\'), \'<NULL/blank>\'), count(*) FROM crashes WHERE {base} AND lower(trim(coalesce({c}, \'\'))) IN ("+", ".join("\'"+x+"\'" for x in unknown if x)+f") GROUP BY 1 ORDER BY 2 DESC").fetchall()
        add(f"{c} placeholder/default breakdown on 2013-2025 rows", "; ".join(f"{a}={b}" for a,b in defaults) if defaults else "none found")
        add(f"{c} impossible-value check", "not classifiable: source description provides no allowed-value dictionary for free-text vehicle codes")
    for c in ["number_of_persons_injured","number_of_persons_killed"]:
        v=con.execute(f"SELECT count(*) FROM crashes WHERE {base} AND {pop} AND {c} IS NULL").fetchone()[0]
        add(f"{c} missing rows in selected population (missing count only)",v)
    pd.DataFrame(rows).to_csv(f"out/check_{pid}.csv",index=False)
    print(f"check_{pid}: {len(rows)} facts; population={n}")'
# bash
python3 out/data_checks.py
# bash
python3 out/data_checks.py
# bash
python3 out/data_checks.py
# bash
python3 out/data_checks.py
# bash
python3 out/data_checks.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 out/data_checks.py
# bash
python3 out/data_checks.py
# bash
python3 -c 'import json; from pathlib import Path; root=Path("out"); plans=[json.loads((root/f"plan_{i}.json").read_text()) for i in (1,2)]; options=json.loads((root/"options.json").read_text()); assert len(options["options"])==2; assert abs(sum(o["probability"] for o in options["options"])-1)<1e-9; assert all((root/f"option_{i}.png").is_file() and (root/f"values_{i}.csv").is_file() and (root/f"check_{i}.csv").is_file() for i in (1,2)); print("JSON parses; probabilities sum to 1; all requested charts, values, and checks exist.")'
# bash
python3 out/analyze.py
# bash
python3 out/data_checks.py
# bash
python3 -c 'import json, pandas as pd; from pathlib import Path; p=Path("out"); o=json.loads((p/"options.json").read_text()); assert len(o["options"])==2 and abs(sum(x["probability"] for x in o["options"])-1)<1e-9; v1=pd.read_csv(p/"values_1.csv"); v2=pd.read_csv(p/"values_2.csv"); assert len(v1)==len(v2)==26; assert set(v1.year)==set(range(2013,2026)); assert round(v1.query("year==2025 and vehicle_group==\'Taxi-code involvement\'").injury_or_fatal_share_pct.iloc[0],1)==52.2; assert round(v1.query("year==2025 and vehicle_group==\'Passenger-car body-type proxy\'").injury_or_fatal_share_pct.iloc[0],1)==41.1; assert round(v2.query("year==2025 and vehicle_group==\'Taxi-code involvement\'").casualties_per_crash.iloc[0],3)==0.702; assert round(v2.query("year==2025 and vehicle_group==\'Passenger-car body-type proxy\'").casualties_per_crash.iloc[0],3)==0.566; print("Final JSON and plotted data checks passed.")'
# bash
python3 -c 'import json, pandas as pd; from pathlib import Path; p=Path("out"); o=json.loads((p/"options.json").read_text()); assert len(o["options"])==2 and abs(sum(x["probability"] for x in o["options"])-1)<1e-9; v1=pd.read_csv(p/"values_1.csv"); v2=pd.read_csv(p/"values_2.csv"); assert len(v1)==len(v2)==26; assert set(v1.year)==set(range(2013,2026)); taxi1=v1[(v1.year==2025)&(v1.vehicle_group=="Taxi-code involvement")].iloc[0]; car1=v1[(v1.year==2025)&(v1.vehicle_group=="Passenger-car body-type proxy")].iloc[0]; taxi2=v2[(v2.year==2025)&(v2.vehicle_group=="Taxi-code involvement")].iloc[0]; car2=v2[(v2.year==2025)&(v2.vehicle_group=="Passenger-car body-type proxy")].iloc[0]; assert round(taxi1.injury_or_fatal_share_pct,1)==52.2 and round(car1.injury_or_fatal_share_pct,1)==41.1; assert round(taxi2.casualties_per_crash,3)==0.702 and round(car2.casualties_per_crash,3)==0.566; print("Final JSON and plotted data checks passed.")'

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