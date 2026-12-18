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
metric: annual mean number of persons injured plus persons killed per category-involved crash
denominator: category-involved crash rows with both number_of_persons_injured and number_of_persons_killed present; exclude rows missing either count
grouping: year and vehicle-code proxy (Taxi; private-car proxy)
chart_type: line chart
probability: 0.35
WRITTEN ANSWER:
This data cannot determine per-trip safety; in 2025, recorded injuries plus deaths averaged 0.702 persons per taxi-coded crash row and 0.566 per private-car-proxy crash row. This partly addresses the question at crash level: each point covers NYC crash rows dated 2013-2025 with any of the five trimmed, uppercase codes TAXI (taxi-coded) or SEDAN, STATION WAGON/SPORT UTILITY VEHICLE, PASSENGER VEHICLE, SPORT UTILITY / STATION WAGON, 2 DR SEDAN, 4 DR SEDAN, or CONVERTIBLE (private-car proxy), and the same crash can appear in both groups (81020 rows did). The plotted metric is number_of_persons_injured plus number_of_persons_killed summed over category-involved rows with both counts present, divided by those crash rows; this is a defensible crash-level harm-burden comparison, but it leaves per-trip safety unanswered because the file has no trip or mileage denominator. The check found different older vehicle labels, so the private-car proxy includes both legacy and later labels; I excluded 5/136657 taxi-coded rows (0.0037%) and 29/1936862 private-proxy rows (0.0015%) with a missing outcome count, and left out 139719/2132218 rows (6.55%) matching neither target code, including 23591 with all five vehicle slots missing or unknown, while retaining matches despite missing or unknown values in other slots. Observed dates span January through December in every year but do not verify complete reporting; the largest adjacent-year denominator change was a 91947-row drop for the private-car proxy from 195787 in 2019 to 103840 in 2020, so a change in this mean across those years can reflect which/how many crashes are in the denominator rather than only a change in outcomes and warrants caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,vehicle_group,numerator,denominator_crash_rows,value,metric
2013,Taxi-coded,3521,14943,0.23562872,mean injured plus killed persons per crash row
2014,Taxi-coded,3261,14927,0.21846319,mean injured plus killed persons per crash row
2015,Taxi-coded,3090,14837,0.20826313,mean injured plus killed persons per crash row
2016,Taxi-coded,3740,15266,0.24498886,mean injured plus killed persons per crash row
2017,Taxi-coded,4426,17005,0.26027639,mean injured plus killed persons per crash row
2018,Taxi-coded,5209,19201,0.27128795,mean injured plus killed persons per crash row
2019,Taxi-coded,4685,15879,0.29504377,mean injured plus killed persons per crash row
2020,Taxi-coded,2681,5749,0.46634197,mean injured plus killed persons per crash row
2021,Taxi-coded,2712,3947,0.68710413,mean injured plus killed persons per crash row
2022,Taxi-coded,2580,3802,0.67859022,mean injured plus killed persons per crash row
2023,Taxi-coded,2658,3643,0.72961845,mean injured plus killed persons per crash row
2024,Taxi-coded,2734,3761,0.72693433,mean injured plus killed persons per crash row
2025,Taxi-coded,2593,3692,0.70232936,mean injured plus killed persons per crash row
2013,Private-car proxy,48413,183045,0.26448687,mean injured plus killed persons per crash row
2014,Private-car proxy,44284,183213,0.24170774,mean injured plus killed persons per crash row
2015,Private-car proxy,44708,194244,0.23016412,mean injured plus killed persons per crash row
2016,Private-car proxy,53878,210315,0.25617764,mean injured plus killed persons per crash row
2017,Private-car proxy,54831,214373,0.25577381,mean injured plus killed persons per crash row
2018,Private-car proxy,56080,214257,0.26174174,mean injured plus killed persons per crash row
2019,Private-car proxy,55540,195787,0.28367563,mean injured plus killed persons per crash row
2020,Private-car proxy,40106,103840,0.38622881,mean injured plus killed persons per crash row
2021,Private-car proxy,46284,100955,0.45846169,mean injured plus killed persons per crash row
2022,Private-car proxy,45804,93915,0.48771762,mean injured plus killed persons per crash row
2023,Private-car proxy,47270,86392,0.54715714,mean injured plus killed persons per crash row
2024,Private-car proxy,46823,80959,0.57835448,mean injured plus killed persons per crash row
2025,Private-car proxy,42736,75538,0.56575498,mean injured plus killed persons per crash row

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
# bash
p=Path("data/crashes.parquet")
cols=["crash_date"]+[f"vehicle_type_code{i}" for i in range(1,6)]+["number_of_persons_injured","number_of_persons_killed"]
df=duckdb.connect().execute("SELECT "+", ".join(cols)+" FROM read_parquet(?) WHERE crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\''",[str(p)]).df()
df["year"]=pd.to_datetime(df.crash_date).dt.year
private=df[[c+"_clean" for c in vcols]].isin(["SEDAN","STATION WAGON/SPORT UTILITY VEHICLE"]).any(axis=1)
unknown={"","UNKNOWN","UNSPECIFIED","N/A","NA","NOT REPORTED","NOT PROVIDED","NULL","NONE","?"}
rows=[("population_rows_2013_2025",len(base))]
for y,g in base.groupby("year"):
    dt=pd.to_datetime(g.crash_date)
    rows.append((f"date_coverage_{y}",f"{dt.min().date()} to {dt.max().date()}"))
    rows.append((f"category_rows_{label}",int(mask.sum())))
    for y in range(2013,2026):
        rows.append((f"category_rows_{label}_{y}",int((mask & df.year.eq(y)).sum())))
        missing=int(cl.isin(unknown).sum())
        rows.append((f"vehicle_unknown_tokens_{label}_{c}",int(cl.isin(unknown-{""}).sum())))
        rows.append((f"outcome_missing_{label}_{c}",int(g[c].isna().sum())))
# Additional within-population category diagnostics: group overlap and no target code.
rows.append(("rows_in_both_categories",int((taxi & private).sum())))
rows.append(("rows_with_neither_target_category",int((~(taxi|private)).sum())))
    rows.append((f"rows_{label}_with_all_outcome_counts_present",int((mask & df[["number_of_persons_injured","number_of_persons_killed"]].notna().all(axis=1)).sum())))
    rows.append((f"vehicle_missing_or_unknown_{c}_among_target_population",int((taxi|private).mul(cl.isin(unknown)).sum())))
    rows.append((f"vehicle_unknown_tokens_{c}_among_target_population",int((taxi|private).mul(cl.isin(unknown-{""})).sum())))
# Duplicate row/year summaries separately for each plan check.
    pd.DataFrame(rows,columns=["fact","value"]).to_csv(out/f"check_{plan_id}.csv",index=False)
print("rows in date window:",len(df))
print("category rows:",int(taxi.sum()),int(private.sum()),"overlap:",int((taxi&private).sum()))
print("year coverage:",[(int(y),str(pd.to_datetime(g.crash_date).min().date()),str(pd.to_datetime(g.crash_date).max().date())) for y,g in df.groupby("year")])
# bash
q="""WITH v AS (SELECT year(crash_date) AS yr, upper(trim(vehicle_type_code)) AS code FROM read_parquet(\"data/crashes.parquet\"), UNNEST([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) AS u(vehicle_type_code) WHERE crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\'') SELECT CASE WHEN yr < 2016 THEN '\''2013-2015'\'' ELSE '\''2016-2025'\'' END AS period, code, count(*) AS coded_slots FROM v GROUP BY 1,2 ORDER BY 1,3 DESC LIMIT 50"""
# bash
cols=["crash_date"]+[f"vehicle_type_code{i}" for i in range(1,6)]+["number_of_persons_injured","number_of_persons_killed"]
df=duckdb.connect().execute("SELECT "+", ".join(cols)+" FROM read_parquet(?) WHERE crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\''",["data/crashes.parquet"]).df()
df["year"]=pd.to_datetime(df.crash_date).dt.year
private_codes={"SEDAN","STATION WAGON/SPORT UTILITY VEHICLE","PASSENGER VEHICLE","SPORT UTILITY / STATION WAGON","4 DR SEDAN","2 DR SEDAN","CONVERTIBLE"}
unknown={"","UNKNOWN","UNSPECIFIED","N/A","NA","NOT REPORTED","NOT PROVIDED","NULL","NONE","?"}
base=df; total=len(df); rows=[("population_rows_2013_2025",total)]
for y,g in base.groupby("year"):
    rows.extend([(f"all_crash_rows_{y}",len(g)),(f"date_coverage_{y}",f"{pd.to_datetime(g.crash_date).min().date()} to {pd.to_datetime(g.crash_date).max().date()}")])
    n=int(mask.sum()); rows.append((f"category_rows_{label}",n)); rows.append((f"category_share_of_all_crashes_{label}",f"{n/total:.6%}"))
    for y in range(2013,2026): rows.append((f"category_rows_{label}_{y}",int((mask & df.year.eq(y)).sum())))
        rows.append((f"vehicle_missing_or_unknown_{label}_{c}",int(cl.isin(unknown).sum())))
        rows.append((f"vehicle_unknown_word_or_default_{label}_{c}",int(cl.isin(unknown-{\"\"}).sum())))
        m=int(g[c].isna().sum()); rows.append((f"outcome_missing_{label}_{c}",m)); rows.append((f"outcome_missing_share_{label}_{c}",f"{m/n:.6%}"))
    outcome_complete=int(g[["number_of_persons_injured","number_of_persons_killed"]].notna().all(axis=1).sum())
    rows.append((f"category_rows_{label}_with_any_unknown_vehicle_slot",int((mask & df[slotcols].isin(unknown).any(axis=1)).sum())))
rows.append(("rows_in_both_categories",int((taxi&private).sum())))
rows.append(("rows_with_neither_target_category",int((~(taxi|private)).sum())))
rows.append(("share_rows_with_neither_target_category",f"{(~(taxi|private)).sum()/total:.6%}"))
    slots=int(df[slotcols].eq(code).sum())
    for period,mask in [("2013_2015",df.year.lt(2016)),("2016_2025",df.year.ge(2016))]:
        rows.append((f"code_slots_{code}_{period}",int((df[slotcols].eq(code).any(axis=1)&mask).sum())))
# Do not inspect outcome values here; only missingness counts were queried above.
for plan_id in (1,2): pd.DataFrame(rows,columns=["fact","value"]).to_csv(f"out/check_{plan_id}.csv",index=False)
print("population rows",total,"taxi",int(taxi.sum()),"private proxy",int(private.sum()),"overlap",int((taxi&private).sum()),"neither",int((~(taxi|private)).sum()))
print("private proxy rows by year",[int((private&df.year.eq(y)).sum()) for y in range(2013,2026)])
print("outcome missing",[(lab,int(df.loc[m,"number_of_persons_injured"].isna().sum()),int(df.loc[m,"number_of_persons_killed"].isna().sum())) for lab,m in [("Taxi",taxi),("Private",private)]])
# bash
cols=["crash_date"]+[f"vehicle_type_code{i}" for i in range(1,6)]+["number_of_persons_injured","number_of_persons_killed"]
df=duckdb.connect().execute("SELECT "+", ".join(cols)+" FROM read_parquet(?) WHERE crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\''",["data/crashes.parquet"]).df()
df["year"]=pd.to_datetime(df.crash_date).dt.year
private_codes={"SEDAN","STATION WAGON/SPORT UTILITY VEHICLE","PASSENGER VEHICLE","SPORT UTILITY / STATION WAGON","4 DR SEDAN","2 DR SEDAN","CONVERTIBLE"}
unknown={"","UNKNOWN","UNSPECIFIED","N/A","NA","NOT REPORTED","NOT PROVIDED","NULL","NONE","?"}; unknown_words=unknown.copy(); unknown_words.discard("")
base=df; total=len(df); rows=[("population_rows_2013_2025",total)]
for y,g in base.groupby("year"):
    rows.extend([(f"all_crash_rows_{y}",len(g)),(f"date_coverage_{y}",f"{pd.to_datetime(g.crash_date).min().date()} to {pd.to_datetime(g.crash_date).max().date()}")])
    n=int(mask.sum()); rows.append((f"category_rows_{label}",n)); rows.append((f"category_share_of_all_crashes_{label}",f"{n/total:.6%}"))
    for y in range(2013,2026): rows.append((f"category_rows_{label}_{y}",int((mask & df.year.eq(y)).sum())))
        rows.append((f"vehicle_missing_or_unknown_{label}_{c}",int(cl.isin(unknown).sum())))
        rows.append((f"vehicle_unknown_word_or_default_{label}_{c}",int(cl.isin(unknown_words).sum())))
        m=int(g[c].isna().sum()); rows.append((f"outcome_missing_{label}_{c}",m)); rows.append((f"outcome_missing_share_{label}_{c}",f"{m/n:.6%}"))
    outcome_complete=int(g[["number_of_persons_injured","number_of_persons_killed"]].notna().all(axis=1).sum())
    rows.append((f"category_rows_{label}_with_any_unknown_vehicle_slot",int((mask & df[slotcols].isin(unknown).any(axis=1)).sum())))
rows.append(("rows_in_both_categories",int((taxi&private).sum())))
rows.append(("rows_with_neither_target_category",int((~(taxi|private)).sum())))
rows.append(("share_rows_with_neither_target_category",f"{(~(taxi|private)).sum()/total:.6%}"))
    rows.append((f"code_slots_{code}",int(df[slotcols].eq(code).sum())))
    for period,mask in [("2013_2015",df.year.lt(2016)),("2016_2025",df.year.ge(2016))]: rows.append((f"code_rows_{code}_{period}",int((df[slotcols].eq(code).any(axis=1)&mask).sum())))
for plan_id in (1,2): pd.DataFrame(rows,columns=["fact","value"]).to_csv(f"out/check_{plan_id}.csv",index=False)
print("population rows",total,"taxi",int(taxi.sum()),"private proxy",int(private.sum()),"overlap",int((taxi&private).sum()),"neither",int((~(taxi|private)).sum()))
print("private proxy rows by year",[int((private&df.year.eq(y)).sum()) for y in range(2013,2026)])
print("outcome missing",[(lab,int(df.loc[m,"number_of_persons_injured"].isna().sum()),int(df.loc[m,"number_of_persons_killed"].isna().sum())) for lab,m in [("Taxi",taxi),("Private",private)]])
# bash
cols=["crash_date"]+[f"vehicle_type_code{i}" for i in range(1,6)]+["number_of_persons_injured","number_of_persons_killed"]
df=duckdb.connect().execute("SELECT "+", ".join(cols)+" FROM read_parquet(?) WHERE crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\''",["data/crashes.parquet"]).df()
df["year"]=pd.to_datetime(df.crash_date).dt.year
private_codes={"SEDAN","STATION WAGON/SPORT UTILITY VEHICLE","PASSENGER VEHICLE","SPORT UTILITY / STATION WAGON","4 DR SEDAN","2 DR SEDAN","CONVERTIBLE"}
unknown={"","UNKNOWN","UNSPECIFIED","N/A","NA","NOT REPORTED","NOT PROVIDED","NULL","NONE","?"}; unknown_words=unknown.copy(); unknown_words.discard("")
base=df; total=len(df); rows=[("population_rows_2013_2025",total)]
for y,g in base.groupby("year"):
    rows.extend([(f"all_crash_rows_{y}",len(g)),(f"date_coverage_{y}",f"{pd.to_datetime(g.crash_date).min().date()} to {pd.to_datetime(g.crash_date).max().date()}")])
    n=int(mask.sum()); rows.append((f"category_rows_{label}",n)); rows.append((f"category_share_of_all_crashes_{label}",f"{n/total:.6%}"))
    for y in range(2013,2026): rows.append((f"category_rows_{label}_{y}",int((mask & df.year.eq(y)).sum())))
        rows.append((f"vehicle_missing_or_unknown_{label}_{c}",int(cl.isin(unknown).sum())))
        rows.append((f"vehicle_unknown_word_or_default_{label}_{c}",int(cl.isin(unknown_words).sum())))
        m=int(g[c].isna().sum()); rows.append((f"outcome_missing_{label}_{c}",m)); rows.append((f"outcome_missing_share_{label}_{c}",f"{m/n:.6%}"))
    outcome_complete=int(g[["number_of_persons_injured","number_of_persons_killed"]].notna().all(axis=1).sum())
    rows.append((f"category_rows_{label}_with_any_unknown_vehicle_slot",int((mask & df[slotcols].isin(unknown).any(axis=1)).sum())))
rows.append(("rows_in_both_categories",int((taxi&private).sum())))
rows.append(("rows_with_neither_target_category",int((~(taxi|private)).sum())))
rows.append(("share_rows_with_neither_target_category",f"{(~(taxi|private)).sum()/total:.6%}"))
    rows.append((f"code_slots_{code}",int(df[slotcols].eq(code).sum().sum())))
    for period,mask in [("2013_2015",df.year.lt(2016)),("2016_2025",df.year.ge(2016))]: rows.append((f"code_rows_{code}_{period}",int((df[slotcols].eq(code).any(axis=1)&mask).sum())))
for plan_id in (1,2): pd.DataFrame(rows,columns=["fact","value"]).to_csv(f"out/check_{plan_id}.csv",index=False)
print("population rows",total,"taxi",int(taxi.sum()),"private proxy",int(private.sum()),"overlap",int((taxi&private).sum()),"neither",int((~(taxi|private)).sum()))
print("private proxy rows by year",[int((private&df.year.eq(y)).sum()) for y in range(2013,2026)])
print("outcome missing",[(lab,int(df.loc[m,"number_of_persons_injured"].isna().sum()),int(df.loc[m,"number_of_persons_killed"].isna().sum())) for lab,m in [("Taxi",taxi),("Private",private)]])
# bash
cols=["crash_date"]+[f"vehicle_type_code{i}" for i in range(1,6)]+["number_of_persons_injured","number_of_persons_killed"]
df=duckdb.connect().execute("SELECT "+", ".join(cols)+" FROM read_parquet(?) WHERE crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\''",["data/crashes.parquet"]).df(); df["year"]=pd.to_datetime(df.crash_date).dt.year
private_codes={"SEDAN","STATION WAGON/SPORT UTILITY VEHICLE","PASSENGER VEHICLE","SPORT UTILITY / STATION WAGON","4 DR SEDAN","2 DR SEDAN","CONVERTIBLE"}
unknown={"","UNKNOWN","UNSPECIFIED","N/A","NA","NOT REPORTED","NOT PROVIDED","NULL","
... (code lines filtered to those about filters, windows and denominators; truncated)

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