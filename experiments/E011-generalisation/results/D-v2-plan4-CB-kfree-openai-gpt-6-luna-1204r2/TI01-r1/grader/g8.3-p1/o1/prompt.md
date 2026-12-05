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
- tr_TR04: If taxi and car groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'LIVERY VEHICLE' 2013–2016), or limits the comparison to years with one coding.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: Whether a trip by taxi is safer than a trip by private car cannot be determined from this data, because it has no trip counts or miles by vehicle type.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.