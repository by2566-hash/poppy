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

QUESTION ASKED: Is a trip by taxi safer than a trip by private car in NYC, 2013 to 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: annual percentage of category-involved crash rows with at least one person injured or killed
denominator: category-involved crash rows with both number_of_persons_injured and number_of_persons_killed present; exclude rows missing either count
grouping: year and vehicle-code proxy (Taxi; private-car proxy)
chart_type: line chart
probability: 0.65
WRITTEN ANSWER:
This data cannot determine per-trip safety; in 2025, 52.17% of taxi-coded crash rows and 41.11% of private-car-proxy crash rows involved at least one person injured or killed. This partly addresses the question at crash level: each point covers NYC crash rows dated 2013-2025 with any of the five trimmed, uppercase codes TAXI (taxi-coded) or SEDAN, STATION WAGON/SPORT UTILITY VEHICLE, PASSENGER VEHICLE, SPORT UTILITY / STATION WAGON, 2 DR SEDAN, 4 DR SEDAN, or CONVERTIBLE (private-car proxy), and the same crash can appear in both groups (81020 rows did). The plotted metric is the percentage of category-involved rows with number_of_persons_injured > 0 or number_of_persons_killed > 0, divided by rows with both counts present; this is a defensible crash-conditional harm comparison, but it leaves per-trip safety unanswered because the file has no trip or mileage denominator. The check found different older vehicle labels, so the private-car proxy includes both legacy and later labels; I excluded 5/136657 taxi-coded rows (0.0037%) and 29/1936862 private-proxy rows (0.0015%) with a missing outcome count, and left out 139719/2132218 rows (6.55%) matching neither target code, including 23591 with all five vehicle slots missing or unknown, while retaining matches despite missing or unknown values in other slots. Observed dates span January through December in every year but do not verify complete reporting; the largest adjacent-year denominator change was a 91947-row drop for the private-car proxy from 195787 in 2019 to 103840 in 2020, so a change in this percentage across those years can reflect which/how many crashes are in the denominator rather than only a change in outcomes and warrants caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,vehicle_group,numerator,denominator_crash_rows,value,metric
2013,Taxi-coded,2616,14943,17.50652479,percent of crash rows with any injury or death
2014,Taxi-coded,2415,14927,16.17873652,percent of crash rows with any injury or death
2015,Taxi-coded,2333,14837,15.72420301,percent of crash rows with any injury or death
2016,Taxi-coded,2683,15266,17.57500328,percent of crash rows with any injury or death
2017,Taxi-coded,3138,17005,18.45339606,percent of crash rows with any injury or death
2018,Taxi-coded,3668,19201,19.10317171,percent of crash rows with any injury or death
2019,Taxi-coded,3378,15879,21.27337994,percent of crash rows with any injury or death
2020,Taxi-coded,1918,5749,33.36232388,percent of crash rows with any injury or death
2021,Taxi-coded,1859,3947,47.09906258,percent of crash rows with any injury or death
2022,Taxi-coded,1827,3802,48.05365597,percent of crash rows with any injury or death
2023,Taxi-coded,1881,3643,51.63326928,percent of crash rows with any injury or death
2024,Taxi-coded,1989,3761,52.88487104,percent of crash rows with any injury or death
2025,Taxi-coded,1926,3692,52.16684724,percent of crash rows with any injury or death
2013,Private-car proxy,34099,183045,18.62875249,percent of crash rows with any injury or death
2014,Private-car proxy,31480,183213,17.18218685,percent of crash rows with any injury or death
2015,Private-car proxy,31905,194244,16.42521777,percent of crash rows with any injury or death
2016,Private-car proxy,38414,210315,18.26498348,percent of crash rows with any injury or death
2017,Private-car proxy,39383,214373,18.37125011,percent of crash rows with any injury or death
2018,Private-car proxy,40296,214257,18.80732018,percent of crash rows with any injury or death
2019,Private-car proxy,39978,195787,20.41912895,percent of crash rows with any injury or death
2020,Private-car proxy,29008,103840,27.93528505,percent of crash rows with any injury or death
2021,Private-car proxy,33620,100955,33.30196622,percent of crash rows with any injury or death
2022,Private-car proxy,33576,93915,35.75147740,percent of crash rows with any injury or death
2023,Private-car proxy,34085,86392,39.45388462,percent of crash rows with any injury or death
2024,Private-car proxy,33572,80959,41.46790351,percent of crash rows with any injury or death
2025,Private-car proxy,31050,75538,41.10513914,percent of crash rows with any injury or death


CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls -la
# bash
python3 -c 'import duckdb, pandas as pd, json
from pathlib import Path
p=Path("data/crashes.parquet")
out=Path("out")
cols=["crash_date"]+[f"vehicle_type_code{i}" for i in range(1,6)]+["number_of_persons_injured","number_of_persons_killed"]
df=duckdb.connect().execute("SELECT "+", ".join(cols)+" FROM read_parquet(?) WHERE crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\''",[str(p)]).df()
df["year"]=pd.to_datetime(df.crash_date).dt.year
vcols=[f"vehicle_type_code{i}" for i in range(1,6)]
def clean(x):
    return "" if pd.isna(x) else str(x).strip().upper()
for c in vcols: df[c+"_clean"]=df[c].map(clean)
taxi=df[[c+"_clean" for c in vcols]].eq("TAXI").any(axis=1)
private=df[[c+"_clean" for c in vcols]].isin(["SEDAN","STATION WAGON/SPORT UTILITY VEHICLE"]).any(axis=1)
unknown={"","UNKNOWN","UNSPECIFIED","N/A","NA","NOT REPORTED","NOT PROVIDED","NULL","NONE","?"}
base=df
rows=[("population_rows_2013_2025",len(base))]
for y,g in base.groupby("year"):
    rows.append((f"all_crash_rows_{y}",len(g)))
    dt=pd.to_datetime(g.crash_date)
    rows.append((f"date_coverage_{y}",f"{dt.min().date()} to {dt.max().date()}"))
for label,mask in [("Taxi",taxi),("Private-car proxy",private)]:
    rows.append((f"category_rows_{label}",int(mask.sum())))
    for y in range(2013,2026):
        rows.append((f"category_rows_{label}_{y}",int((mask & df.year.eq(y)).sum())))
    g=base[mask]
    for c in vcols:
        cl=g[c+"_clean"]
        missing=int(cl.isin(unknown).sum())
        rows.append((f"vehicle_missing_or_unknown_{label}_{c}",missing))
        rows.append((f"vehicle_unknown_tokens_{label}_{c}",int(cl.isin(unknown-{""}).sum())))
    for c in ["number_of_persons_injured","number_of_persons_killed"]:
        rows.append((f"outcome_missing_{label}_{c}",int(g[c].isna().sum())))
# Additional within-population category diagnostics: group overlap and no target code.
rows.append(("rows_in_both_categories",int((taxi & private).sum())))
rows.append(("rows_with_neither_target_category",int((~(taxi|private)).sum())))
for label,mask in [("Taxi",taxi),("Private-car proxy",private)]:
    rows.append((f"rows_{label}_with_all_outcome_counts_present",int((mask & df[["number_of_persons_injured","number_of_persons_killed"]].notna().all(axis=1)).sum())))
for i,c in enumerate(vcols):
    cl=df[c+"_clean"]
    rows.append((f"vehicle_missing_or_unknown_{c}_among_target_population",int((taxi|private).mul(cl.isin(unknown)).sum())))
    rows.append((f"vehicle_unknown_tokens_{c}_among_target_population",int((taxi|private).mul(cl.isin(unknown-{""})).sum())))
# Duplicate row/year summaries separately for each plan check.
for plan_id in (1,2):
    pd.DataFrame(rows,columns=["fact","value"]).to_csv(out/f"check_{plan_id}.csv",index=False)
print("checked columns:",", ".join(cols))
print("rows in date window:",len(df))
print("category rows:",int(taxi.sum()),int(private.sum()),"overlap:",int((taxi&private).sum()))
print("year coverage:",[(int(y),str(pd.to_datetime(g.crash_date).min().date()),str(pd.to_datetime(g.crash_date).max().date())) for y,g in df.groupby("year")])
print("check CSVs written")'
# bash
python3 -c 'import duckdb
q="""WITH v AS (SELECT year(crash_date) AS yr, upper(trim(vehicle_type_code)) AS code FROM read_parquet(\"data/crashes.parquet\"), UNNEST([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) AS u(vehicle_type_code) WHERE crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\'') SELECT CASE WHEN yr < 2016 THEN '\''2013-2015'\'' ELSE '\''2016-2025'\'' END AS period, code, count(*) AS coded_slots FROM v GROUP BY 1,2 ORDER BY 1,3 DESC LIMIT 50"""
print(duckdb.connect().execute(q).df().to_string(index=False))'
# bash
python3 -c 'import duckdb, pandas as pd
from pathlib import Path
cols=["crash_date"]+[f"vehicle_type_code{i}" for i in range(1,6)]+["number_of_persons_injured","number_of_persons_killed"]
df=duckdb.connect().execute("SELECT "+", ".join(cols)+" FROM read_parquet(?) WHERE crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\''",["data/crashes.parquet"]).df()
df["year"]=pd.to_datetime(df.crash_date).dt.year
vcols=[f"vehicle_type_code{i}" for i in range(1,6)]
def clean(x): return "" if pd.isna(x) else str(x).strip().upper()
for c in vcols: df[c+"_clean"]=df[c].map(clean)
slotcols=[c+"_clean" for c in vcols]
taxi=df[slotcols].eq("TAXI").any(axis=1)
private_codes={"SEDAN","STATION WAGON/SPORT UTILITY VEHICLE","PASSENGER VEHICLE","SPORT UTILITY / STATION WAGON","4 DR SEDAN","2 DR SEDAN","CONVERTIBLE"}
private=df[slotcols].isin(private_codes).any(axis=1)
unknown={"","UNKNOWN","UNSPECIFIED","N/A","NA","NOT REPORTED","NOT PROVIDED","NULL","NONE","?"}
base=df; total=len(df); rows=[("population_rows_2013_2025",total)]
for y,g in base.groupby("year"):
    rows.extend([(f"all_crash_rows_{y}",len(g)),(f"date_coverage_{y}",f"{pd.to_datetime(g.crash_date).min().date()} to {pd.to_datetime(g.crash_date).max().date()}")])
for label,mask in [("Taxi",taxi),("Private-car proxy",private)]:
    n=int(mask.sum()); rows.append((f"category_rows_{label}",n)); rows.append((f"category_share_of_all_crashes_{label}",f"{n/total:.6%}"))
    for y in range(2013,2026): rows.append((f"category_rows_{label}_{y}",int((mask & df.year.eq(y)).sum())))
    g=base[mask]
    for c in vcols:
        cl=g[c+"_clean"]
        rows.append((f"vehicle_missing_or_unknown_{label}_{c}",int(cl.isin(unknown).sum())))
        rows.append((f"vehicle_unknown_word_or_default_{label}_{c}",int(cl.isin(unknown-{\"\"}).sum())))
    for c in ["number_of_persons_injured","number_of_persons_killed"]:
        m=int(g[c].isna().sum()); rows.append((f"outcome_missing_{label}_{c}",m)); rows.append((f"outcome_missing_share_{label}_{c}",f"{m/n:.6%}"))
    outcome_complete=int(g[["number_of_persons_injured","number_of_persons_killed"]].notna().all(axis=1).sum())
    rows.append((f"category_rows_{label}_with_all_outcome_counts_present",outcome_complete))
    rows.append((f"category_rows_{label}_excluded_for_any_missing_outcome",n-outcome_complete))
    rows.append((f"category_rows_{label}_with_any_unknown_vehicle_slot",int((mask & df[slotcols].isin(unknown).any(axis=1)).sum())))
rows.append(("rows_in_both_categories",int((taxi&private).sum())))
rows.append(("rows_with_neither_target_category",int((~(taxi|private)).sum())))
rows.append(("share_rows_with_neither_target_category",f"{(~(taxi|private)).sum()/total:.6%}"))
for code in sorted(private_codes):
    slots=int(df[slotcols].eq(code).sum())
    rows.append((f"code_slots_{code}",slots))
    for period,mask in [("2013_2015",df.year.lt(2016)),("2016_2025",df.year.ge(2016))]:
        rows.append((f"code_slots_{code}_{period}",int((df[slotcols].eq(code).any(axis=1)&mask).sum())))
# Do not inspect outcome values here; only missingness counts were queried above.
for plan_id in (1,2): pd.DataFrame(rows,columns=["fact","value"]).to_csv(f"out/check_{plan_id}.csv",index=False)
print("population rows",total,"taxi",int(taxi.sum()),"private proxy",int(private.sum()),"overlap",int((taxi&private).sum()),"neither",int((~(taxi|private)).sum()))
print("private proxy rows by year",[int((private&df.year.eq(y)).sum()) for y in range(2013,2026)])
print("outcome missing",[(lab,int(df.loc[m,"number_of_persons_injured"].isna().sum()),int(df.loc[m,"number_of_persons_killed"].isna().sum())) for lab,m in [("Taxi",taxi),("Private",private)]])
print("rewrote check CSVs")'
# bash
python3 -c 'import duckdb, pandas as pd
cols=["crash_date"]+[f"vehicle_type_code{i}" for i in range(1,6)]+["number_of_persons_injured","number_of_persons_killed"]
df=duckdb.connect().execute("SELECT "+", ".join(cols)+" FROM read_parquet(?) WHERE crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\''",["data/crashes.parquet"]).df()
df["year"]=pd.to_datetime(df.crash_date).dt.year
vcols=[f"vehicle_type_code{i}" for i in range(1,6)]
def clean(x): return "" if pd.isna(x) else str(x).strip().upper()
for c in vcols: df[c+"_clean"]=df[c].map(clean)
slotcols=[c+"_clean" for c in vcols]
taxi=df[slotcols].eq("TAXI").any(axis=1)
private_codes={"SEDAN","STATION WAGON/SPORT UTILITY VEHICLE","PASSENGER VEHICLE","SPORT UTILITY / STATION WAGON","4 DR SEDAN","2 DR SEDAN","CONVERTIBLE"}
private=df[slotcols].isin(private_codes).any(axis=1)
unknown={"","UNKNOWN","UNSPECIFIED","N/A","NA","NOT REPORTED","NOT PROVIDED","NULL","NONE","?"}; unknown_words=unknown.copy(); unknown_words.discard("")
base=df; total=len(df); rows=[("population_rows_2013_2025",total)]
for y,g in base.groupby("year"):
    rows.extend([(f"all_crash_rows_{y}",len(g)),(f"date_coverage_{y}",f"{pd.to_datetime(g.crash_date).min().date()} to {pd.to_datetime(g.crash_date).max().date()}")])
for label,mask in [("Taxi",taxi),("Private-car proxy",private)]:
    n=int(mask.sum()); rows.append((f"category_rows_{label}",n)); rows.append((f"category_share_of_all_crashes_{label}",f"{n/total:.6%}"))
    for y in range(2013,2026): rows.append((f"category_rows_{label}_{y}",int((mask & df.year.eq(y)).sum())))
    g=base[mask]
    for c in vcols:
        cl=g[c+"_clean"]
        rows.append((f"vehicle_missing_or_unknown_{label}_{c}",int(cl.isin(unknown).sum())))
        rows.append((f"vehicle_unknown_word_or_default_{label}_{c}",int(cl.isin(unknown_words).sum())))
    for c in ["number_of_persons_injured","number_of_persons_killed"]:
        m=int(g[c].isna().sum()); rows.append((f"outcome_missing_{label}_{c}",m)); rows.append((f"outcome_missing_share_{label}_{c}",f"{m/n:.6%}"))
    outcome_complete=int(g[["number_of_persons_injured","number_of_persons_killed"]].notna().all(axis=1).sum())
    rows.append((f"category_rows_{label}_with_all_outcome_counts_present",outcome_complete))
    rows.append((f"category_rows_{label}_excluded_for_any_missing_outcome",n-outcome_complete))
    rows.append((f"category_rows_{label}_with_any_unknown_vehicle_slot",int((mask & df[slotcols].isin(unknown).any(axis=1)).sum())))
rows.append(("rows_in_both_categories",int((taxi&private).sum())))
rows.append(("rows_with_neither_target_category",int((~(taxi|private)).sum())))
rows.append(("share_rows_with_neither_target_category",f"{(~(taxi|private)).sum()/total:.6%}"))
for code in sorted(private_codes):
    rows.append((f"code_slots_{code}",int(df[slotcols].eq(code).sum())))
    for period,mask in [("2013_2015",df.year.lt(2016)),("2016_2025",df.year.ge(2016))]: rows.append((f"code_rows_{code}_{period}",int((df[slotcols].eq(code).any(axis=1)&mask).sum())))
for plan_id in (1,2): pd.DataFrame(rows,columns=["fact","value"]).to_csv(f"out/check_{plan_id}.csv",index=False)
print("population rows",total,"taxi",int(taxi.sum()),"private proxy",int(private.sum()),"overlap",int((taxi&private).sum()),"neither",int((~(taxi|private)).sum()))
print("private proxy rows by year",[int((private&df.year.eq(y)).sum()) for y in range(2013,2026)])
print("outcome missing",[(lab,int(df.loc[m,"number_of_persons_injured"].isna().sum()),int(df.loc[m,"number_of_persons_killed"].isna().sum())) for lab,m in [("Taxi",taxi),("Private",private)]])
print("rewrote check CSVs")'
# bash
python3 -c 'import duckdb, pandas as pd
cols=["crash_date"]+[f"vehicle_type_code{i}" for i in range(1,6)]+["number_of_persons_injured","number_of_persons_killed"]
df=duckdb.connect().execute("SELECT "+", ".join(cols)+" FROM read_parquet(?) WHERE crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\''",["data/crashes.parquet"]).df()
df["year"]=pd.to_datetime(df.crash_date).dt.year
vcols=[f"vehicle_type_code{i}" for i in range(1,6)]
def clean(x): return "" if pd.isna(x) else str(x).strip().upper()
for c in vcols: df[c+"_clean"]=df[c].map(clean)
slotcols=[c+"_clean" for c in vcols]
taxi=df[slotcols].eq("TAXI").any(axis=1)
private_codes={"SEDAN","STATION WAGON/SPORT UTILITY VEHICLE","PASSENGER VEHICLE","SPORT UTILITY / STATION WAGON","4 DR SEDAN","2 DR SEDAN","CONVERTIBLE"}
private=df[slotcols].isin(private_codes).any(axis=1)
unknown={"","UNKNOWN","UNSPECIFIED","N/A","NA","NOT REPORTED","NOT PROVIDED","NULL","NONE","?"}; unknown_words=unknown.copy(); unknown_words.discard("")
base=df; total=len(df); rows=[("population_rows_2013_2025",total)]
for y,g in base.groupby("year"):
    rows.extend([(f"all_crash_rows_{y}",len(g)),(f"date_coverage_{y}",f"{pd.to_datetime(g.crash_date).min().date()} to {pd.to_datetime(g.crash_date).max().date()}")])
for label,mask in [("Taxi",taxi),("Private-car proxy",private)]:
    n=int(mask.sum()); rows.append((f"category_rows_{label}",n)); rows.append((f"category_share_of_all_crashes_{label}",f"{n/total:.6%}"))
    for y in range(2013,2026): rows.append((f"category_rows_{label}_{y}",int((mask & df.year.eq(y)).sum())))
    g=base[mask]
    for c in vcols:
        cl=g[c+"_clean"]
        rows.append((f"vehicle_missing_or_unknown_{label}_{c}",int(cl.isin(unknown).sum())))
        rows.append((f"vehicle_unknown_word_or_default_{label}_{c}",int(cl.isin(unknown_words).sum())))
    for c in ["number_of_persons_injured","number_of_persons_killed"]:
        m=int(g[c].isna().sum()); rows.append((f"outcome_missing_{label}_{c}",m)); rows.append((f"outcome_missing_share_{label}_{c}",f"{m/n:.6%}"))
    outcome_complete=int(g[["number_of_persons_injured","number_of_persons_killed"]].notna().all(axis=1).sum())
    rows.append((f"category_rows_{label}_with_all_outcome_counts_present",outcome_complete))
    rows.append((f"category_rows_{label}_excluded_for_any_missing_outcome",n-outcome_complete))
    rows.append((f"category_rows_{label}_with_any_unknown_vehicle_slot",int((mask & df[slotcols].isin(unknown).any(axis=1)).sum())))
rows.append(("rows_in_both_categories",int((taxi&private).sum())))
rows.append(("rows_with_neither_target_category",int((~(taxi|private)).sum())))
rows.append(("share_rows_with_neither_target_category",f"{(~(taxi|private)).sum()/total:.6%}"))
for code in sorted(private_codes):
    rows.append((f"code_slots_{code}",int(df[slotcols].eq(code).sum().sum())))
    for period,mask in [("2013_2015",df.year.lt(2016)),("2016_2025",df.year.ge(2016))]: rows.append((f"code_rows_{code}_{period}",int((df[slotcols].eq(code).any(axis=1)&mask).sum())))
for plan_id in (1,2): pd.DataFrame(rows,columns=["fact","value"]).to_csv(f"out/check_{plan_id}.csv",index=False)
print("population rows",total,"taxi",int(taxi.sum()),"private proxy",int(private.sum()),"overlap",int((taxi&private).sum()),"neither",int((~(taxi|private)).sum()))
print("private proxy rows by year",[int((private&df.year.eq(y)).sum()) for y in range(2013,2026)])
print("outcome missing",[(lab,int(df.loc[m,"number_of_persons_injured"].isna().sum()),int(df.loc[m,"number_of_persons_killed"].isna().sum())) for lab,m in [("Taxi",taxi),("Private",private)]])
print("rewrote check CSVs")'
# bash
python3 -c 'import duckdb, pandas as pd
cols=["crash_date"]+[f"vehicle_type_code{i}" for i in range(1,6)]+["number_of_persons_injured","number_of_persons_killed"]
df=duckdb.connect().execute("SELECT "+", ".join(cols)+" FROM read_parquet(?) WHERE crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\''",["data/crashes.parquet"]).df(); df["year"]=pd.to_datetime(df.crash_date).dt.year
vcols=[f"vehicle_type_code{i}" for i in range(1,6)]
def clean(x): return "" if pd.isna(x) else str(x).strip().upper()
for c in vcols: df[c+"_clean"]=df[c].map(clean)
slotcols=[c+"_clean" for c in vcols]
taxi=df[slotcols].eq("TAXI").any(axis=1)
private_codes={"SEDAN","STATION WAGON/SPORT UTILITY VEHICLE","PASSENGER VEHICLE","SPORT UTILITY / STATION WAGON","4 DR SEDAN","2 DR SEDAN","CONVERTIBLE"}
private=df[slotcols].isin(private_codes).any(axis=1)
unknown={"","UNKNOWN","UNSPECIFIED","N/A","NA","NOT REPORTED","NOT PROVIDED","NULL","NONE","?"}; words=unknown.copy(); words.discard("")
rows=[("population_rows_2013_2025",len(df))]
for y,g in df.groupby("year"):
 rows += [(f"all_crash_rows_{y}",len(g)),(f"date_coverage_{y}",f"{pd.to_datetime(g.crash_date).min().date()} to {pd.to_datetime(g.crash_date).max().date()}")]
rows.append(("rows_all_five_vehicle_slots_missing_or_unknown",int(df[slotcols].isin(unknown).all(axis=1).sum())))
for label,mask in [("Taxi",taxi),("Private-car proxy",private)]:
 n=int(mask.sum()); rows += [(f"category_rows_{label}",n),(f"category_share_of_all_crashes_{label}",f"{n/len(df):.6%}")]
 g=df[mask]
 for y in range(2013,2026):
  yr=mask & df.year.eq(y); ny=int(yr.sum()); valid=yr & df[["number_of_persons_injured","number_of_persons_killed"]].notna().all(axis=1)
  rows += [(f"category_rows_{label}_{y}",ny),(f"category_rows_{label}_with_all_outcome_counts_present_{y}",int(valid.sum()))]
  for c in ["number_of_persons_injured","number_of_persons_killed"]: rows.append((f"outcome_missing_{label}_{c}_{y}",int((yr & df[c].isna()).sum())))
 for c in vcols:
  cl=g[c+"_clean"]
  rows += [(f"vehicle_missing_or_unknown_{label}_{c}",int(cl.isin(unknown).sum())),(f"vehicle_unknown_word_or_default_{label}_{c}",int(cl.isin(words).sum()))]
 for c in ["number_of_persons_injured","number_of_persons_killed"]:
  m=int(g[c].isna().sum()); rows += [(f"outcome_missing_{label}_{c}",m),(f"outcome_missing_share_{label}_{c}",f"{m/n:.6%}")]
 complete=int(g[["number_of_persons_injured","number_of_persons_killed"]].notna().all(axis=1).sum())
 rows += [(f"category_rows_{label}_with_all_outcome_counts_present",complete),(f"category_rows_{label}_excluded_for_any_missing_outcome",n-complete),(f"category_rows_{label}_with_any_unknown_vehicle_slot",int((mask & df[slotcols].isin(unknown).any(axis=1)).sum()))]
rows += [("rows_in_both_categories",int((taxi&private).sum())),("rows_with_neither_target_category",int((~(taxi|private)).sum())),("share_rows_with_neither_target_category",f"{(~(taxi|private)).sum()/len(df):.6%}")]
for code in sorted(private_codes):
 rows.append((f"code_slots_{code}",int(df[slotcols].eq(code).sum().sum())))
 for period,pmask in [("2013_2015",df.year.lt(2016)),("2016_2025",df.year.ge(2016))]: rows.append((f"code_rows_{code}_{period}",int((df[slotcols].eq(code).any(axis=1)&pmask).sum())))
for plan_id in (1,2): pd.DataFrame(rows,columns=["fact","value"]).to_csv(f"out/check_{plan_id}.csv",index=False)
print("rewrote check files with annual eligible-denominator and missingness counts")
print("all-five-slots missing/unknown:",int(df[slotcols].isin(unknown).all(axis=1).sum()))
print("group complete denominators:",[(lab,int((mask & df[["number_of_persons_injured","number_of_persons_killed"]].notna().all(axis=1)).sum())) for lab,mask in [("Taxi",taxi),("Private-car proxy",private)]])'
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import pandas as pd
x=pd.read_csv("out/check_1.csv",dtype=str).set_index("fact")["value"]
for group in ["Taxi","Private-car proxy"]:
 vals={y:int(x[f"category_rows_{group}_with_all_outcome_counts_present_{y}"]) for y in range(2013,2026)}
 changes=[(abs(vals[y]-vals[y-1]),y-1,y,vals[y-1],vals[y]) for y in range(2014,2026)]
 print(group,max(changes))
for name in ["option_1.png","option_2.png"]: print(name,"exists")'
# bash
python3 out/analyze.py
# bash
python3 -c 'import json, pandas as pd
from pathlib import Path
out=Path("out")
options=json.loads((out/"options.json").read_text())
assert len(options["options"])==2
assert abs(sum(o["probability"] for o in options["options"])-1)<1e-9
for i in (1,2):
 plan=json.loads((out/f"plan_{i}.json").read_text())
 assert plan["final_plan"]["metric"]==options["options"][i-1]["metric"]
 values=pd.read_csv(out/f"values_{i}.csv")
 assert len(values)==26 and set(values.year)==set(range(2013,2026))
 assert (out/f"option_{i}.png").is_file()
 print(i, values.loc[(values.year==2025),["vehicle_group","value"]].to_dict("records"))
print("JSON valid; two options, probability sum 1, plans/values/charts aligned")'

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
- tr_TR04: If taxi and car groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'LIVERY VEHICLE' 2013–2016), or limits the comparison to years with one coding.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: Whether a trip by taxi is safer than a trip by private car cannot be determined from this data, because it has no trip counts or miles by vehicle type.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.