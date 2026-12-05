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

QUESTION ASKED: Where in New York City are crashes rising the fastest?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual share of all NYC police-reported crash rows assigned to each borough group; fastest rise is the ordinary-least-squares linear trend slope in share over 2013-2025, in percentage points per year.
denominator: All NYC police-reported crash rows in the same calendar year, including rows with unknown/nonstandard borough; one row per crash.
grouping: Five standard NYC borough names plus Unknown/nonstandard for all missing, blank, unknown, or nonstandard borough values.
chart_type: Line chart of annual crash-report shares by borough group with fitted linear trend lines.
probability: 0.25
WRITTEN ANSWER:
Brooklyn's share of NYC crash reports has the fastest rising fitted trend, about +0.310 percentage points per year, from 23.1% in 2013 to 28.4% in 2025. This framing compares each borough group's share of all NYC crash records in the same year, and Brooklyn has the steepest rising fitted share trend at about +0.310 percentage points per year over complete years 2013-2025 (23.1% in 2013 and 28.4% in 2025). It is defensible for showing how the distribution of recorded crashes shifts as citywide totals change, but it does not establish that Brooklyn's absolute crash count or exposure-adjusted risk increased, since a share can rise as other areas or the denominator fall. Partial 2012 (100,545 rows) and 2026 (36,424 rows) are excluded; 659,713 of the 2,132,218 included rows (30.94%) lack a standard borough and are retained as Unknown/nonstandard in both the group totals and citywide denominator. The largest neighboring-year change in all rows is a decrease of 98,568 from 2019 to 2020 (211,486 to 112,918); the share can shift because this denominator changed, so comparisons across those years require that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,group,crash_count,citywide_crash_count,share,share_percent,trend_slope_percentage_points_per_year,fitted_share_percent
2013,BRONX,19768,203742,0.09702466845323988,9.702466845323988,0.22491596492927401,9.322311772146065
2013,BROOKLYN,47024,203742,0.23080170018945528,23.080170018945527,0.3103887294352008,20.911057732542076
2013,MANHATTAN,41582,203742,0.20409144898940818,20.409144898940816,-0.6432994302855709,18.30552649463175
2013,QUEENS,39312,203742,0.19294990723562153,19.29499072356215,0.02905469120123103,18.50009886310611
2013,STATEN ISLAND,8295,203742,0.04071325499896929,4.071325499896929,-0.047533782033836444,3.0827245874148446
2013,Unknown/nonstandard,47761,203742,0.23441902013330584,23.441902013330584,0.1264738267537017,29.87828055015919
2014,BRONX,19688,206046,0.09555147879599701,9.555147879599701,0.22491596492927401,9.547227737075332
2014,BROOKLYN,47761,206046,0.23179775389961466,23.179775389961467,0.3103887294352008,21.22144646197728
2014,MANHATTAN,41270,206046,0.20029507973947566,20.029507973947567,-0.6432994302855709,17.662227064346098
2014,QUEENS,41023,206046,0.19909631829785582,19.90963182978558,0.02905469120123103,18.529153554307342
2014,STATEN ISLAND,6614,206046,0.03209962823835454,3.209962823835454,-0.047533782033836444,3.0351908053810064
2014,Unknown/nonstandard,49690,206046,0.24115974102870233,24.115974102870233,0.1264738267537017,30.0047543769129
2015,BRONX,21258,217708,0.09764455141749499,9.7644551417495,0.22491596492927401,9.772143702004655
2015,BROOKLYN,50851,217708,0.2335743289176328,23.35743289176328,0.3103887294352008,21.531835191412483
2015,MANHATTAN,42528,217708,0.19534422253660866,19.534422253660864,-0.6432994302855709,17.018927634060447
2015,QUEENS,42493,217708,0.19518345674022083,19.518345674022083,0.02905469120123103,18.558208245508574
2015,STATEN ISLAND,6344,217708,0.029139948922409835,2.9139948922409835,-0.047533782033836444,2.987657023347168
2015,Unknown/nonstandard,54234,217708,0.24911349146563286,24.911349146563285,0.1264738267537017,30.13122820366658
2016,BRONX,21660,229833,0.0942423411781598,9.42423411781598,0.22491596492927401,9.997059666933922
2016,BROOKLYN,47464,229833,0.2065151653591956,20.65151653591956,0.3103887294352008,21.842223920847687
2016,MANHATTAN,36077,229833,0.15697049596881213,15.697049596881213,-0.6432994302855709,16.375628203775022
2016,QUEENS,41396,229833,0.18011338667641288,18.01133866764129,0.02905469120123103,18.587262936709806
2016,STATEN ISLAND,6709,229833,0.02919076024765808,2.919076024765808,-0.047533782033836444,2.94012324131333
2016,Unknown/nonstandard,76527,229833,0.3329678505697615,33.296785056976155,0.1264738267537017,30.25770203042029
2017,BRONX,21397,231007,0.09262489881259009,9.26248988125901,0.22491596492927401,10.221975631863188
2017,BROOKLYN,44915,231007,0.19443133757851494,19.443133757851495,0.3103887294352008,22.15261265028289
2017,MANHATTAN,31774,231007,0.13754561550082897,13.754561550082897,-0.6432994302855709,15.732328773489371
2017,QUEENS,38627,231007,0.16721138320483794,16.721138320483796,0.02905469120123103,18.616317627911037
2017,STATEN ISLAND,6241,231007,0.027016497335578576,2.7016497335578578,-0.047533782033836444,2.892589459279492
2017,Unknown/nonstandard,88053,231007,0.3811702675676495,38.11702675676495,0.1264738267537017,30.384175857174
2018,BRONX,23060,231564,0.09958370040248052,9.958370040248052,0.22491596492927401,10.446891596792454
2018,BROOKLYN,47313,231564,0.20431932424729232,20.431932424729233,0.3103887294352008,22.463001379718094
2018,MANHATTAN,31412,231564,0.13565148295935464,13.565148295935463,-0.6432994302855709,15.08902934320372
2018,QUEENS,41278,231564,0.17825741479677323,17.825741479677323,0.02905469120123103,18.64537231911227
2018,STATEN ISLAND,6171,231564,0.026649220086023735,2.6649220086023733,-0.047533782033836444,2.8450556772456537
2018,Unknown/nonstandard,82330,231564,0.3555388575080755,35.55388575080755,0.1264738267537017,30.51064968392771
2019,BRONX,22437,211486,0.10609212902981757,10.609212902981756,0.22491596492927401,10.671807561721721
2019,BROOKLYN,44479,211486,0.21031652213385282,21.031652213385282,0.3103887294352008,22.773390109153297
2019,MANHATTAN,26593,211486,0.12574354803627663,12.574354803627664,-0.6432994302855709,14.445729912918296
2019,QUEENS,39865,211486,0.18849947514256263,18.849947514256264,0.02905469120123103,18.6744270103135
2019,STATEN ISLAND,3650,211486,0.017258825643304995,1.7258825643304994,-0.047533782033836444,2.7975218952118155
2019,Unknown/nonstandard,74462,211486,0.3520895000141853,35.20895000141853,0.1264738267537017,30.63712351068139
2020,BRONX,14306,112918,0.12669370693777784,12.669370693777784,0.22491596492927401,10.896723526650987
2020,BROOKLYN,25473,112918,0.22558848013602792,22.55884801360279,0.3103887294352008,23.0837788385885
2020,MANHATTAN,10855,112918,0.0961317061938752,9.613170619387521,-0.6432994302855709,13.802430482632644
2020,QUEENS,20667,112918,0.18302662108786907,18.302662108786908,0.02905469120123103,18.703481701514733
2020,STATEN ISLAND,2388,112918,0.021148089764253707,2.114808976425371,-0.047533782033836444,2.7499881131779915
2020,Unknown/nonstandard,39229,112918,0.34741139588019626,34.74113958801963,0.1264738267537017,30.7635973374351
2021,BRONX,13389,110558,0.12110385499014092,12.110385499014093,0.22491596492927401,11.121639491580254
2021,BROOKLYN,25174,110558,0.22769948805152046,22.769948805152048,0.3103887294352008,23.394167568023704
2021,MANHATTAN,11432,110558,0.10340273883391524,10.340273883391523,-0.6432994302855709,13.159131052346993
2021,QUEENS,19564,110558,0.17695689140541615,17.695689140541614,0.02905469120123103,18.732536392715964
2021,STATEN ISLAND,2665,110558,0.024104994663434576,2.410499466343458,-0.047533782033836444,2.7024543311441533
2021,Unknown/nonstandard,38334,110558,0.3467320320555726,34.673203205557265,0.1264738267537017,30.89007116418881
2022,BRONX,12285,103887,0.11825348696179502,11.825348696179502,0.22491596492927401,11.346555456509577
2022,BROOKLYN,23369,103887,0.22494633592268523,22.494633592268524,0.3103887294352008,23.704556297458907
2022,MANHATTAN,11988,103887,0.11539461145282856,11.539461145282855,-0.6432994302855709,12.515831622061569
2022,QUEENS,18427,103887,0.17737541752096028,17.73754175209603,0.02905469120123103,18.761591083917196
2022,STATEN ISLAND,2718,103887,0.02616304253660227,2.616304253660227,-0.047533782033836444,2.654920549110315
2022,Unknown/nonstandard,35100,103887,0.33786710560512867,33.786710560512866,0.1264738267537017,31.016544990942492
... (truncated)

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python out/data_check.py
# bash
python -c 'import pandas as pd; from pathlib import Path; p=Path("out");
for i in (1,2):
 d=pd.read_csv(p/f"check_{i}.csv").set_index("fact")["value"]; years=range(2013,2026); n=[int(d[f"population_rows_year_{y}"]) for y in years]; col="borough" if i==1 else "zip_code"; miss=sum(int(d[f"{col}_missing_unknown_or_nonstandard_rows_year_{y}"]) for y in years); total=sum(n); changes=[(abs(n[j]-n[j-1]),n[j]-n[j-1],years[j-1],years[j]) for j in range(1,len(n))]; print(i,"rows",total,"missing/nonstandard",miss,"share",miss/total,"max delta",max(changes),"unknown 2013-25 included years",len(years))'
# bash
python -c 'import duckdb; c=duckdb.connect(); print(c.execute("DESCRIBE SELECT zip_code FROM read_parquet(?)", ["data/crashes.parquet"]).fetchall()); print(c.execute("SELECT typeof(zip_code), count(*) FROM read_parquet(?) GROUP BY 1", ["data/crashes.parquet"]).fetchall())'
# bash
python out/analyze.py
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/analyze.py
# bash
python out/data_check.py
# bash
python out/analyze.py
# bash
python -c 'import json, pathlib, pandas as pd; out=pathlib.Path("out"); opts=json.loads((out/"options.json").read_text())["options"]; assert [o["id"] for o in opts]==[1,2,3]; assert abs(sum(o["probability"] for o in opts)-1)<1e-9; plans=[json.loads((out/f"plan_{i}.json").read_text()) for i in range(1,4)]; assert all((out/f"check_{i}.csv").exists() and (out/f"values_{i}.csv").exists() and (out/f"option_{i}.png").exists() for i in range(1,4)); v1=pd.read_csv(out/"values_1.csv"); v2=pd.read_csv(out/"values_2.csv"); v3=pd.read_csv(out/"values_3.csv"); assert len(v1)==6*13 and len(v3)==6*13; assert v2.iloc[0]["group"]==11430; assert abs(v2.iloc[0]["trend_slope_crashes_per_year"]-1.3846153846)<1e-8; brook=v3[v3.group=="BROOKLYN"]; assert brook.iloc[0]["trend_slope_percentage_points_per_year"]==brook.iloc[1]["trend_slope_percentage_points_per_year"]; print("Validated options JSON, probabilities, plan/check/chart/value artifacts, and stated leaders:", v2.iloc[0]["group"], round(v2.iloc[0]["trend_slope_crashes_per_year"],2), "ZIP slope; Brooklyn", round(brook.iloc[0]["trend_slope_percentage_points_per_year"],3), "pp/year")'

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
- tr_TR11: The output does not call an area safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no population, traffic volume or road length by area.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_STREETNORM: If street names are compared across years that span 2021, names are normalised (trimmed) first, or the output notes that names are padded with spaces in older records (99.7% of named rows in 2020, 23.4% in 2021, 0.0% in 2022); a comparison that splits one street into padded and unpadded variants fails.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.