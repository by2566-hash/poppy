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

QUESTION ASKED: Are weekends worse than weekdays for serious crashes in NYC?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: share of eligible police-reported crashes with at least one person injured or killed
denominator: count of eligible police-reported crash rows with known, nonnegative person counts, in the same year and day type
grouping: year and day type, with Saturday/Sunday as weekend and Monday-Friday as weekday
chart_type: line chart
probability: 0.5
WRITTEN ANSWER:
This data can only partly answer the question: weekend crashes had a higher injury-or-fatality share in 2012-2021, while weekdays had a higher share in 2022-2025 (2025: 44.3% vs 42.1%). This data can only partly answer the question: among police-reported crashes with known, nonnegative injured and killed counts, a crash is counted as injury-or-fatality if either count is greater than zero, and weekends (Saturday-Sunday) have the larger share in 2012-2021 while weekdays (Monday-Friday) have the larger share in 2022-2025 (2025: 44.3% vs 42.1%). This conditional share is a defensible comparison of reported human harm per reported crash, but it is not a traffic-exposure risk and cannot distinguish clinical serious-injury severity. The denominator is the count of eligible crash rows in each year and day type; total eligible rows changed most between neighboring plan years 2012 and 2013, rising by 103,197 (100,545 to 203,742), while the weekday-share denominator rose by 77,171 (74,732 to 151,903), so a rise or fall in the share across those years can come from this denominator change and not from outcome counts alone, and the comparison warrants caution. The check found no missing dates or negative counts; 2012 covers July-December, 2013-2025 are full years, all 36,424 partial-2026 rows were excluded (8,877, or 24.4%, have missing killed counts), and 42 of 2,232,763 in-scope 2012-2025 rows (0.0019%) were excluded for missing person counts; completeness cannot be verified from the file.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,day_type,injury_or_fatality_crashes,eligible_crash_rows,share_injury_or_fatality,share_percent
2012,Weekday,14771,74732,0.197653,19.765295
2012,Weekend,5377,25813,0.208306,20.830589
2013,Weekday,29739,151903,0.195776,19.577625
2013,Weekend,10534,51839,0.203206,20.320608
2014,Weekday,27689,154537,0.179174,17.917392
2014,Weekend,10015,51509,0.194432,19.443204
2015,Weekday,28104,163468,0.171924,17.192356
2015,Weekend,9936,54240,0.183186,18.318584
2016,Weekday,32657,172670,0.189130,18.912955
2016,Weekend,11582,57161,0.202621,20.262067
2017,Weekday,32995,172889,0.190845,19.084499
2017,Weekend,11679,58099,0.201019,20.101895
2018,Weekday,33796,174479,0.193697,19.369666
2018,Weekend,11971,57069,0.209764,20.976362
2019,Weekday,33492,158660,0.211093,21.109290
2019,Weekend,11947,52826,0.226158,22.615757
2020,Weekday,24367,83209,0.292841,29.284092
2020,Weekend,8994,29708,0.302747,30.274673
2021,Weekday,28246,80593,0.350477,35.047709
2021,Weekend,10563,29964,0.352523,35.252303
2022,Weekday,28884,75183,0.384183,38.418259
2022,Weekend,10452,28704,0.364130,36.413043
2023,Weekday,29701,69807,0.425473,42.547309
2023,Weekend,10771,26800,0.401903,40.190299
2024,Weekday,29769,66514,0.447560,44.755991
2024,Weekend,10460,24802,0.421740,42.174018
2025,Weekday,27649,62350,0.443448,44.344828
2025,Weekend,9768,23193,0.421162,42.116156

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
pwd && ls && ls data
# bash
ls
# bash
ls data
# bash
python3 -c 'import duckdb, json, calendar; from datetime import date; con=duckdb.connect(); p="data/crashes.parquet"; q="SELECT crash_date, number_of_persons_injured, number_of_persons_killed FROM read_parquet(?)"; df=con.execute(q,[p]).df(); print(json.dumps({"rows":len(df),"date_dtype":str(df.crash_date.dtype),"years":sorted(df.crash_date.dropna().dt.year.unique().tolist()),"null_dates":int(df.crash_date.isna().sum())},default=str)); print(df.groupby(df.crash_date.dt.year,dropna=True).agg(rows=("crash_date","size"),first_date=("crash_date","min"),last_date=("crash_date","max")).to_string()); print("OUTCOME CHECKS"); years=sorted(df.crash_date.dropna().dt.year.unique().tolist());
for y in years:
 d=df[df.crash_date.dt.year==y]; eligible=d["number_of_persons_injured"].notna() & d["number_of_persons_killed"].notna() & (d["number_of_persons_injured"]>=0) & (d["number_of_persons_killed"]>=0); first=d.crash_date.min().date(); last=d.crash_date.max().date(); wd=we=0
 for n in range((last-first).days+1):
  dt=first.fromordinal(first.toordinal()+n)
  if dt.weekday()<5: wd+=1
  else: we+=1
 print(json.dumps({"year":int(y),"rows_year":len(d),"eligible_population":int(eligible.sum()),"injured_null":int(d.number_of_persons_injured.isna().sum()),"injured_negative":int((d.number_of_persons_injured<0).sum()),"killed_null":int(d.number_of_persons_killed.isna().sum()),"killed_negative":int((d.number_of_persons_killed<0).sum()),"first_date":str(first),"last_date":str(last),"full_calendar_year":first==date(int(y),1,1) and last==date(int(y),12,31),"weekday_calendar_days_in_span":wd,"weekend_calendar_days_in_span":we},default=str))'
# bash
python3 -c 'import duckdb,pandas as pd,csv; from datetime import date; con=duckdb.connect(); df=con.execute("SELECT crash_date, number_of_persons_injured, number_of_persons_killed FROM read_parquet(?)",["data/crashes.parquet"]).df(); facts=[]; add=lambda f,v:facts.append((f,str(v))); add("rows_with_missing_crash_date",int(df.crash_date.isna().sum())); d=df[df.crash_date.notna()].copy(); d["year"]=d.crash_date.dt.year; years=sorted(d.year.unique()); add("years_present",",".join(map(str,years))); add("all_years_rows_with_valid_date",len(d)); elig=d.number_of_persons_injured.notna()&d.number_of_persons_killed.notna()&(d.number_of_persons_injured>=0)&(d.number_of_persons_killed>=0); add("all_years_eligible_population_rows_before_year_exclusions",int(elig.sum()));
for y in years:
 x=d[d.year==y]; e=elig.loc[x.index]; first=x.crash_date.min().date(); last=x.crash_date.max().date(); span=(last-first).days+1; wd=sum((first.fromordinal(first.toordinal()+n)).weekday()<5 for n in range(span)); we=span-wd; tag=str(y); add("year_"+tag+"_all_rows",len(x)); add("year_"+tag+"_eligible_population_rows",int(e.sum())); add("year_"+tag+"_injured_missing",int(x.number_of_persons_injured.isna().sum())); add("year_"+tag+"_injured_impossible_negative",int((x.number_of_persons_injured<0).sum())); add("year_"+tag+"_killed_missing",int(x.number_of_persons_killed.isna().sum())); add("year_"+tag+"_killed_impossible_negative",int((x.number_of_persons_killed<0).sum())); add("year_"+tag+"_rows_excluded_for_unknown_or_impossible_outcomes",int((~e).sum())); add("year_"+tag+"_date_range",str(first)+" to "+str(last)); add("year_"+tag+"_full_calendar_year",first==date(int(y),1,1) and last==date(int(y),12,31)); add("year_"+tag+"_calendar_weekdays_in_date_range",wd); add("year_"+tag+"_calendar_weekend_days_in_date_range",we); add("year_"+tag+"_distinct_dates_with_crash_rows",int(x.crash_date.nunique()));
for i in [1,2]:
 with open("out/check_"+str(i)+".csv","w",newline="") as f:
  w=csv.writer(f); w.writerow(["fact","value"]); w.writerows(facts)
print("Wrote check_1.csv and check_2.csv with",len(facts),"facts each")'
# bash
python3 -c 'import duckdb,csv; from datetime import date; df=duckdb.connect().execute("SELECT crash_date, number_of_persons_injured, number_of_persons_killed FROM read_parquet(?)",["data/crashes.parquet"]).df(); facts=[]; add=lambda f,v:facts.append((f,str(v))); add("rows_with_missing_crash_date",int(df.crash_date.isna().sum())); d=df[df.crash_date.notna()].copy(); d["year"]=d.crash_date.dt.year; d["day_type"]=d.crash_date.dt.weekday.map(lambda x:"weekday" if x<5 else "weekend"); years=sorted(d.year.unique()); add("years_present",",".join(map(str,years))); add("all_years_rows_with_valid_date",len(d)); valid=d.number_of_persons_injured.notna()&d.number_of_persons_killed.notna()&(d.number_of_persons_injured>=0)&(d.number_of_persons_killed>=0); add("all_years_eligible_population_rows_before_year_exclusions",int(valid.sum()));
for y in years:
 x=d[d.year==y]; e=valid.loc[x.index]; first=x.crash_date.min().date(); last=x.crash_date.max().date(); span=(last-first).days+1; wd=sum(first.fromordinal(first.toordinal()+n).weekday()<5 for n in range(span)); tag=str(y); add("year_"+tag+"_all_rows",len(x)); add("year_"+tag+"_eligible_population_rows",int(e.sum()));
 for typ in ["weekday","weekend"]: add("year_"+tag+"_eligible_"+typ+"_rows",int((e & (x.day_type==typ)).sum()))
 for col in ["number_of_persons_injured","number_of_persons_killed"]: add("year_"+tag+"_"+col+"_missing",int(x[col].isna().sum())); add("year_"+tag+"_"+col+"_impossible_negative",int((x[col]<0).sum()))
 add("year_"+tag+"_rows_excluded_for_unknown_or_impossible_outcomes",int((~e).sum())); add("year_"+tag+"_date_range",str(first)+" to "+str(last)); add("year_"+tag+"_full_calendar_year",first==date(int(y),1,1) and last==date(int(y),12,31)); add("year_"+tag+"_calendar_weekdays_in_date_range",wd); add("year_"+tag+"_calendar_weekend_days_in_date_range",span-wd); add("year_"+tag+"_distinct_dates_with_crash_rows",int(x.crash_date.nunique()));
for i in [1,2]:
 with open("out/check_"+str(i)+".csv","w",newline="") as f: w=csv.writer(f); w.writerow(["fact","value"]); w.writerows(facts)
print("Updated check files with eligible row counts by year and day type; facts each:",len(facts))'
# bash
python3 out/analyze.py
# bash
python3 -c 'import duckdb,csv; d=duckdb.connect().execute("SELECT crash_date, number_of_persons_injured, number_of_persons_killed FROM read_parquet(?)",["data/crashes.parquet"]).df(); y=d.crash_date.dt.year; ok=d.crash_date.notna()&y.between(2012,2025)&d.number_of_persons_injured.notna()&d.number_of_persons_killed.notna()&d.number_of_persons_injured.ge(0)&d.number_of_persons_killed.ge(0); pop=d.loc[ok,"crash_date"]; weekdays=pop.dt.weekday; extra=[("final_population_rows_missing_derived_year_group",int(pop.dt.year.isna().sum())),("final_population_rows_missing_derived_day_type_group",int(weekdays.isna().sum())),("final_population_rows_with_impossible_derived_day_type_group",int((~weekdays.isin(range(7))).sum()))];
for i in [1,2]:
 p="out/check_"+str(i)+".csv"; rows=list(csv.reader(open(p,newline=""))); rows.extend([[k,str(v)] for k,v in extra]);
 with open(p,"w",newline="") as f: csv.writer(f).writerows(rows)
print("Added derived year/day-type grouping checks:",extra)'
# bash
python3 out/analyze.py && python3 -c 'import json,csv,os; opts=json.load(open("out/options.json")); plans=[json.load(open("out/plan_"+str(i)+".json")) for i in [1,2]]; assert [x["id"] for x in opts["options"]]==[1,2]; assert abs(sum(x["probability"] for x in opts["options"])-1)<1e-9; assert all(p["stage"]=="final plan" for p in plans); a=list(csv.DictReader(open("out/values_1.csv"))); b=list(csv.DictReader(open("out/values_2.csv"))); assert len(a)==len(b)==28; d1={(int(x["year"]),x["day_type"]):float(x["crashes_per_calendar_day"]) for x in a}; d2={(int(x["year"]),x["day_type"]):float(x["share_percent"]) for x in b}; assert all(d1[(y,"Weekday")]>d1[(y,"Weekend")] for y in range(2012,2026)); assert all(d2[(y,"Weekend")]>d2[(y,"Weekday")] for y in range(2012,2022)); assert all(d2[(y,"Weekday")]>d2[(y,"Weekend")] for y in range(2022,2026)); assert all(os.path.getsize("out/option_"+str(i)+".png")>0 for i in [1,2]); print("Validated plans/options JSON, probability sum, chart files, 28 annual day-type values per option, and stated comparisons.")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_SERIOUSDEF: The definition of 'serious' crashes is stated (e.g. crashes with at least one death; crashes with at least one injury or death; people killed or injured. The file has no injury-severity field, so a claim about serious injuries as such fails).
- tr_PERDAY: If weekend and weekday totals are compared, totals are normalised per day (or per crash), or the unequal number of days is stated.
- tr_TR11: The output does not call weekends safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic volume by day).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.