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

QUESTION ASKED: Are SUVs more dangerous than regular cars in NYC crashes? Compare them with a chart.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Share of classified vehicle-involvement crash rows with at least one person injured
denominator: Classified crash rows involving the named class in the given calendar year, with nonmissing number_of_persons_injured
grouping: Calendar year 2013-2025 and SUV versus regular passenger car; vehicle labels are identified across slots 1-5, and a crash may be in both groups
chart_type: Annual two-series line chart
probability: 0.65
WRITTEN ANSWER:
Only partly: in 2025, 41.37% of SUV-involvement crash rows (15,708/37,967) and 40.55% of regular-car-involvement crash rows (20,131/49,639) included at least one injured person. Only partly: the chart gives, for full calendar years 2013-2025, the share of police-reported NYC crash rows with at least one injured person (number_of_persons_injured > 0) among SUV-coded crashes versus regular-car-coded crashes; SUV means any of five type slots contains ‘SUV’ or ‘sport utility,’ car means ‘sedan,’ ‘passenger car,’ or ‘passenger vehicle,’ and a crash may be in both groups; in 2025 the shares were 41.37% and 40.55%, respectively. This is a defensible comparison of injury occurrence conditional on a reported crash, but does not measure per-trip or per-mile danger or identify the responsible vehicle or injured person's vehicle. The data check excludes partial 2012 (31,938 SUV-group and 74,240 car-group rows) and 2026 (15,544 and 21,085 rows), excludes 197,881 other/unknown/unclassified crash rows in 2013-2025 (9.28% of dated rows), and excludes 9 SUV-group plus 6 car-group rows with missing injury counts; 439,505 rows identifying both classes are retained in both groups. Vehicle-code slots 3-5 were missing/unknown/default in 92.55%, 98.26%, and 99.52% of classified rows, respectively, and are retained as unused slots when another slot identifies a class; the regular-car denominator fell by 62,035 rows from 133,178 in 2019 to 71,143 in 2020, so a rate change across those years can reflect this denominator shift and not just the injury outcome, and should be compared cautiously.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,vehicle_class,metric,numerator_crash_rows,denominator_crash_rows,share,share_percent
2013,SUV,Crash with ≥1 person injured,12648,70449,0.17953413107354257,17.953413107354255
2013,Regular passenger car,Crash with ≥1 person injured,27215,147965,0.18392863177102695,18.392863177102694
2014,SUV,Crash with ≥1 person injured,12407,74155,0.1673117119546895,16.73117119546895
2014,Regular passenger car,Crash with ≥1 person injured,24615,145489,0.16918804858099237,16.91880485809924
2015,SUV,Crash with ≥1 person injured,13514,83838,0.16119182232400583,16.119182232400583
2015,Regular passenger car,Crash with ≥1 person injured,24333,150815,0.16134336770215163,16.134336770215164
2016,SUV,Crash with ≥1 person injured,18447,103061,0.17899108295087376,17.899108295087377
2016,Regular passenger car,Crash with ≥1 person injured,28646,158901,0.1802757691896212,18.027576918962122
2017,SUV,Crash with ≥1 person injured,20668,115122,0.1795312798596272,17.953127985962716
2017,Regular passenger car,Crash with ≥1 person injured,28361,155715,0.18213402690813346,18.213402690813346
2018,SUV,Crash with ≥1 person injured,22435,122093,0.18375336833397493,18.37533683339749
2018,Regular passenger car,Crash with ≥1 person injured,27959,149616,0.1868717249492033,18.68717249492033
2019,SUV,Crash with ≥1 person injured,22907,116087,0.1973261433235418,19.73261433235418
2019,Regular passenger car,Crash with ≥1 person injured,27267,133178,0.20474102329213534,20.474102329213533
2020,SUV,Crash with ≥1 person injured,15746,57058,0.27596480773949317,27.596480773949313
2020,Regular passenger car,Crash with ≥1 person injured,20058,71143,0.281939192893187,28.193919289318696
2021,SUV,Crash with ≥1 person injured,17955,53253,0.3371641034307926,33.71641034307926
2021,Regular passenger car,Crash with ≥1 person injured,23125,69158,0.3343792475201712,33.43792475201712
2022,SUV,Crash with ≥1 person injured,17580,48918,0.3593769164724641,35.93769164724641
2022,Regular passenger car,Crash with ≥1 person injured,22503,63386,0.35501530306376805,35.5015303063768
2023,SUV,Crash with ≥1 person injured,17987,44905,0.4005567308762944,40.05567308762944
2023,Regular passenger car,Crash with ≥1 person injured,22205,57065,0.3891176728292298,38.91176728292298
2024,SUV,Crash with ≥1 person injured,17546,41779,0.4199717561454319,41.99717561454319
2024,Regular passenger car,Crash with ≥1 person injured,21652,53072,0.4079740729574917,40.797407295749174
2025,SUV,Crash with ≥1 person injured,15708,37967,0.41372771090684013,41.37277109068401
2025,Regular passenger car,Crash with ≥1 person injured,20131,49639,0.405548056971333,40.554805697133304

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
# bash
p=Path("data/crashes.parquet")
cols=["crash_date"]+[f"vehicle_type_code{i}" for i in range(1,6)]+["number_of_persons_injured","number_of_persons_killed"]
df["year"]=pd.to_datetime(df.crash_date).dt.year
known_missing={"", "unknown", "unk", "unspecified", "not specified", "n/a", "na", "none", "null", "0", "-", "?"}
add("Total crash rows with a valid crash_date year in plan",int(df.year.notna().sum()))
add("Crash rows with missing crash_date/year (excluded from year-based population)",int(df.year.isna().sum()))
yr=df[df.year.notna()].groupby("year").agg(rows=("crash_date","size"),first_date=("crash_date","min"),last_date=("crash_date","max"))
 add(f"Rows in year {int(y)} before vehicle grouping",int(r.rows))
 add(f"Coverage in year {int(y)} (first date through last date)",f"{pd.Timestamp(r.first_date).date()} through {pd.Timestamp(r.last_date).date()}; partial={pd.Timestamp(r.first_date).date()>pd.Timestamp(int(y),1,1).date() or pd.Timestamp(r.last_date).date()<pd.Timestamp(int(y),12,31).date()}")
 add(f"SUV-group crash rows in year {int(y)} before outcome missingness filter",int(((df.year==y)&df.is_suv).sum()))
 add(f"Regular-car-group crash rows in year {int(y)} before outcome missingness filter",int(((df.year==y)&df.is_car).sum()))
 add(f"Rows in either class group in year {int(y)} (overlap counted once)",int(((df.year==y)&df.classified).sum()))
 add(f"{c}: missing/unknown/default-coded rows within classified population",int(missing.sum()))
 add(f"{c}: most frequent raw value within classified population",str(pop[c].fillna("<NULL>").value_counts(dropna=False).head(1).to_dict()))
# Proportion of each class population with any missing code fields; group membership is as planned
add("Classified population rows with at least one missing/unknown/default vehicle code field",int(pop[veh].apply(lambda r:any(norm(v) in known_missing for v in r),axis=1).sum()))
 add(f"{c}: missing rows within classified population (never evaluated by outcome value)",int(pop[c].isna().sum()))
 for y in sorted(df.year.dropna().unique()):
  add(f"{c}: missing rows in classified population, year {int(y)}",int(pop.loc[pop.year==y,c].isna().sum()))
# Count rows with only unknown/unmatched vehicle labels as a classification disclosure; no outcome values are used.
add("Crash rows in year-based population not assigned to either class (unclassified/unknown vehicle codes)",int((~df[df.year.notna()].classified).sum()))
pd.DataFrame(checks).to_csv("out/check_1.csv",index=False)
pd.DataFrame(checks).to_csv("out/check_2.csv",index=False)
print("wrote",len(checks),"check facts; file years",list(map(int,yr.index)))'
# bash
con=duckdb.connect(); cs=["crash_date"]+[f"vehicle_type_code{i}" for i in range(1,6)]+["number_of_persons_injured","number_of_persons_killed"]
df=con.execute("SELECT "+", ".join(cs)+" FROM read_parquet(?)",["data/crashes.parquet"]).df()
vs=[f"vehicle_type_code{i}" for i in range(1,6)]; df["year"]=pd.to_datetime(df.crash_date).dt.year
 s=df[col].value_counts(dropna=False).head(35)
print("distinct",{c:int(df[c].nunique(dropna=False)) for c in vs})'
# bash
con=duckdb.connect(); cols=["crash_date"]+[f"vehicle_type_code{i}" for i in range(1,6)]+["number_of_persons_injured","number_of_persons_killed"]
df=con.execute("SELECT "+", ".join(cols)+" FROM read_parquet(?)",["data/crashes.parquet"]).df()
veh=[f"vehicle_type_code{i}" for i in range(1,6)]; df["year"]=pd.to_datetime(df.crash_date).dt.year
missing_words={"", "unknown", "unk", "unspecified", "not specified", "n/a", "na", "none", "null", "0", "-", "?"}
 add("Crash rows in year-based plan population (all years)",int(df.year.notna().sum()))
 add("Crash rows excluded for missing crash_date/year",int(df.year.isna().sum()))
 add("Distinct vehicle codes per planned code column (classification uses label families)",str({c:int(df[c].nunique(dropna=False)) for c in veh}))
 add("Rows with both SUV and regular-car class membership (overlap; not unique to either group)",int((df.SUV&df["Regular passenger car"]).sum()))
 add("Year-based crash rows unassigned to either class (unknown, missing, or other vehicle labels)",int((df.year.notna()&~df.either_class).sum()))
 add("Year-based crash rows unassigned to either class as share",f"{(df.year.notna()&~df.either_class).sum()/df.year.notna().sum():.6%}")
 for y,g in df[df.year.notna()].groupby("year",sort=True):
  d0=pd.to_datetime(g.crash_date).min().date(); d1=pd.to_datetime(g.crash_date).max().date()
  partial=(d0>pd.Timestamp(int(y),1,1).date() or d1<pd.Timestamp(int(y),12,31).date())
  add(f"Year {int(y)}: rows before vehicle grouping",len(g))
  add(f"Year {int(y)}: observed date coverage; partial flag",f"{d0} through {d1}; partial={partial}")
   add(f"Year {int(y)}: {group} classified crash rows before outcome missingness filter",len(gp))
   add(f"Year {int(y)}: {group} classified rows missing {outcome}",int(gp[outcome].isna().sum()))
   add(f"Year {int(y)}: {group} denominator after excluding missing {outcome}",int(gp[outcome].notna().sum()))
  nmiss=int(ns.isin(missing_words).sum())
  add(f"{c}: rows with missing/unknown/default sentinel within classified population",nmiss)
  add(f"{c}: missing/unknown/default sentinel share within classified population",f"{nmiss/len(pop):.6%}")
 add("Classified population rows with at least one missing/unknown/default vehicle code field",int(pop[veh].apply(lambda r:any(norm(v) in missing_words for v in r),axis=1).sum()))
 add("Classified population rows with at least one missing vehicle code field as share",f"{pop[veh].apply(lambda r:any(norm(v) in missing_words for v in r),axis=1).sum()/len(pop):.6%}")
  nmiss=int(gp[outcome].isna().sum())
  add(f"{group} rows missing {outcome} in all years (missingness only; no outcome-value counts)",nmiss)
  add(f"{group} rows missing {outcome} share in all years",f"{nmiss/len(gp):.6%}")
 pd.DataFrame(facts).to_csv(f"out/check_{plan}.csv",index=False)
# bash
con=duckdb.connect(); cols=["crash_date"]+[f"vehicle_type_code{i}" for i in range(1,6)]+["number_of_persons_injured","number_of_persons_killed"]
df=con.execute("SELECT "+", ".join(cols)+" FROM read_parquet(?)",["data/crashes.parquet"]).df()
veh=[f"vehicle_type_code{i}" for i in range(1,6)]; df["year"]=pd.to_datetime(df.crash_date).dt.year
missing_words={"", "unknown", "unk", "unspecified", "not specified", "n/a", "na", "none", "null", "0", "-", "?"}
 add("Total crash rows in year-based initial plan population",int(df.year.notna().sum())); add("Rows excluded for missing crash_date/year",int(df.year.isna().sum()))
 add("Distinct values incl. NULL in vehicle type code columns",str({c:int(df[c].nunique(dropna=False)) for c in veh}))
 add("Rows with both SUV and regular passenger-car membership, all years",int((df.SUV&df["Regular passenger car"]).sum()))
 for y,g in df[df.year.notna()].groupby("year",sort=True):
  d0=pd.to_datetime(g.crash_date).min().date(); d1=pd.to_datetime(g.crash_date).max().date(); partial=(d0>pd.Timestamp(int(y),1,1).date() or d1<pd.Timestamp(int(y),12,31).date())
  add(f"Year {int(y)}: rows before vehicle grouping",len(g)); add(f"Year {int(y)}: observed coverage; partial",f"{d0} through {d1}; partial={partial}")
  add(f"Year {int(y)}: rows unassigned to SUV or regular-car group",int((~g.either_class).sum()))
  add(f"Year {int(y)}: unassigned rows share",f"{(~g.either_class).sum()/len(g):.6%}")
   gp=g[g[grp]]; add(f"Year {int(y)}: {grp} classified crash rows before outcome filter",len(gp)); add(f"Year {int(y)}: {grp} rows missing {outcome}",int(gp[outcome].isna().sum())); add(f"Year {int(y)}: {grp} denominator after outcome-missing exclusion",int(gp[outcome].notna().sum()))
 complete=df[df.year.between(2013,2025)&df.either_class]
 add("Final full-year span selected after coverage check", "2013-2025 inclusive; partial years 2012 and 2026 excluded")
 add("Rows unassigned to either class within final years (unknown/missing/other codes)",int((df.year.between(2013,2025)&~df.either_class).sum()))
 add("Rows unassigned to either class within final years as share of all dated crash rows in those years",f"{(df.year.between(2013,2025)&~df.either_class).sum()/df.year.between(2013,2025).sum():.6%}")
 add("Final classified crash-row population in 2013-2025 (unique rows; overlap kept once for this count)",int(complete.shape[0]))
 add("Final classified group rows in 2013-2025 (overlap counted once in each class)",int(complete.SUV.sum()+complete["Regular passenger car"].sum()))
 add("Rows with both class memberships within final years",int((complete.SUV&complete["Regular passenger car"]).sum()))
  n=int(complete[c].map(norm).isin(missing_words).sum()); add(f"{c}: missing/unknown/default sentinel rows within final classified population",n); add(f"{c}: missing/unknown/default sentinel share within final classified population",f"{n/len(complete):.6%}")
 add("Final classified rows with at least one missing/unknown/default code slot (2013-2025)",int(complete[veh].apply(lambda r:any(norm(v) in missing_words for v in r),axis=1).sum()))
  gp=df[df[grp]&df.year.between(2013,2025)]; nmiss=int(gp[outcome].isna().sum()); denom=int(gp[outcome].notna().sum())
  add(f"{grp} missing {outcome} in final years (missingness only)",nmiss); add(f"{grp} missing {outcome} share in final years",f"{nmiss/len(gp):.6%}"); add(f"{grp} classified group rows in final years before outcome filter",len(gp)); add(f"{grp} final outcome denominator rows in 2013-2025",denom)
 pd.DataFrame(facts).to_csv(f"out/check_{pid}.csv",index=False)
# bash
python3 out/analyze.py
# bash
out=Path("out"); opts=json.loads((out/"options.json").read_text()); assert abs(sum(o["probability"] for o in opts["options"])-1)<1e-9
 plan=json.loads((out/f"plan_{i}.json").read_text()); values=pd.read_csv(out/f"values_{i}.csv"); assert len(values)==26 and set(values.year)==set(range(2013,2026)); assert (out/f"option_{i}.png").stat().st_size>0
 print(i,plan["metric"],len(values),"chart bytes",(out/f"option_{i}.png").stat().st_size)
print("valid JSON; option probabilities sum to",sum(o["probability"] for o in opts["options"]))'
# bash
python3 out/analyze.py
... (code lines filtered to those about filters, windows and denominators)

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR04: If SUV and car groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'SPORT UTILITY / STATION WAGON' 2013–2016, 'STATION WAGON/SPORT UTILITY VEHICLE' from 2016), or limits the comparison to years with one coding.
- tr_ATTRIB: Harm in crashes involving SUVs or cars is described as harm in crashes that involve that vehicle type (any vehicle in the crash; crashes involving both types count in both groups), not as harm caused by that vehicle type.
- tr_TR11: The output does not call SUVs or cars safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no fleet size, trips or miles by vehicle type).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.