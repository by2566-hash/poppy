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
metric: Annual police-reported crash count by borough; fastest rise is the ordinary-least-squares linear trend slope over complete years 2013-2025, in crashes per year.
denominator: Count of crash rows for each borough and year (one row per crash); no population, traffic, or travel-exposure denominator.
grouping: Five standard NYC borough names plus Unknown/nonstandard for all missing, blank, unknown, or nonstandard borough values.
chart_type: Line chart of annual crash counts with fitted linear trend lines.
probability: 0.4
WRITTEN ANSWER:
No named borough shows a rising fitted trend from 2013-2025; Staten Island declines least steeply, with a fitted slope of about -495 reported crashes per year. At borough scale, the chart measures each year's police-reported crash count and ranks by the ordinary-least-squares slope over complete years 2013-2025; no standard borough's slope is positive, and Staten Island is least negative at about -495 crashes per year. This is defensible for comparing sustained absolute reported-crash volume, but it cannot locate a trend below borough scale or show exposure-adjusted risk or causes. The plan excludes partial 2012 (100,545 rows) and 2026 (36,424 rows); of the remaining 2,132,218 rows, 659,713 (30.94%) lack a standard borough, so they are retained as Unknown/nonstandard rather than dropped. Total rows changed most between neighboring included years from 2019 to 2020, falling by 98,568 (211,486 to 112,918); because the measure counts rows, an area-count fall across those years can reflect the lower source-row volume rather than an area-specific change in underlying risk, so compare with caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,group,crash_count,trend_slope_crashes_per_year,fitted_trend_count
2013,BRONX,19768,-1105.747252747111,23560.945054943208
2014,BRONX,19688,-1105.747252747111,22455.197802196257
2015,BRONX,21258,-1105.747252747111,21349.45054944884
2016,BRONX,21660,-1105.747252747111,20243.70329670189
2017,BRONX,21397,-1105.747252747111,19137.95604395494
2018,BRONX,23060,-1105.747252747111,18032.208791207522
2019,BRONX,22437,-1105.747252747111,16926.46153846057
2020,BRONX,14306,-1105.747252747111,15820.71428571362
2021,BRONX,13389,-1105.747252747111,14714.967032966204
2022,BRONX,12285,-1105.747252747111,13609.219780219253
2023,BRONX,10507,-1105.747252747111,12503.472527472302
2024,BRONX,10033,-1105.747252747111,11397.725274724886
2025,BRONX,10256,-1105.747252747111,10291.978021977935
2013,BROOKLYN,47024,-2783.829670329356,53149.20879120473
2014,BROOKLYN,47761,-2783.829670329356,50365.37912087515
2015,BROOKLYN,50851,-2783.829670329356,47581.54945054557
2016,BROOKLYN,47464,-2783.829670329356,44797.71978021599
2017,BROOKLYN,44915,-2783.829670329356,42013.89010988735
2018,BROOKLYN,47313,-2783.829670329356,39230.06043955777
2019,BROOKLYN,44479,-2783.829670329356,36446.23076922819
2020,BROOKLYN,25473,-2783.829670329356,33662.40109889861
2021,BROOKLYN,25174,-2783.829670329356,30878.571428569965
2022,BROOKLYN,23369,-2783.829670329356,28094.741758240387
2023,BROOKLYN,22890,-2783.829670329356,25310.91208791081
2024,BROOKLYN,22785,-2783.829670329356,22527.08241758123
2025,BROOKLYN,24303,-2783.829670329356,19743.252747252584
2013,MANHATTAN,41582,-3149.8956043953126,43704.450549444184
2014,MANHATTAN,41270,-3149.8956043953126,40554.554945048876
2015,MANHATTAN,42528,-3149.8956043953126,37404.65934065357
2016,MANHATTAN,36077,-3149.8956043953126,34254.76373625826
2017,MANHATTAN,31774,-3149.8956043953126,31104.868131862953
2018,MANHATTAN,31412,-3149.8956043953126,27954.972527467646
2019,MANHATTAN,26593,-3149.8956043953126,24805.076923072338
2020,MANHATTAN,10855,-3149.8956043953126,21655.18131867703
2021,MANHATTAN,11432,-3149.8956043953126,18505.285714281723
2022,MANHATTAN,11988,-3149.8956043953126,15355.390109886415
2023,MANHATTAN,11823,-3149.8956043953126,12205.494505491108
2024,MANHATTAN,11903,-3149.8956043953126,9055.5989010958
2025,MANHATTAN,13229,-3149.8956043953126,5905.7032967004925
2013,QUEENS,39312,-2586.230769230462,45994.384615379386
2014,QUEENS,41023,-2586.230769230462,43408.15384614933
2015,QUEENS,42493,-2586.230769230462,40821.92307691928
2016,QUEENS,41396,-2586.230769230462,38235.692307688296
2017,QUEENS,38627,-2586.230769230462,35649.46153845824
2018,QUEENS,41278,-2586.230769230462,33063.23076922726
2019,QUEENS,39865,-2586.230769230462,30476.999999997206
2020,QUEENS,20667,-2586.230769230462,27890.769230766222
2021,QUEENS,19564,-2586.230769230462,25304.53846153617
2022,QUEENS,18427,-2586.230769230462,22718.307692305185
2023,QUEENS,17786,-2586.230769230462,20132.076923075132
2024,QUEENS,17813,-2586.230769230462,17545.84615384508
2025,QUEENS,17950,-2586.230769230462,14959.615384614095
2013,STATEN ISLAND,8295,-494.95054945051993,7584.5494505485985
2014,STATEN ISLAND,6614,-494.95054945051993,7089.598901098128
2015,STATEN ISLAND,6344,-494.95054945051993,6594.648351647542
2016,STATEN ISLAND,6709,-494.95054945051993,6099.697802197072
2017,STATEN ISLAND,6241,-494.95054945051993,5604.747252746485
2018,STATEN ISLAND,6171,-494.95054945051993,5109.796703296015
2019,STATEN ISLAND,3650,-494.95054945051993,4614.8461538454285
2020,STATEN ISLAND,2388,-494.95054945051993,4119.895604394958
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