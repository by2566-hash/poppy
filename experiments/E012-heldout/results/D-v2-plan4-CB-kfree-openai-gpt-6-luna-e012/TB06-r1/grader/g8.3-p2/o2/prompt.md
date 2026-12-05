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

QUESTION ASKED: Where in New York City are crashes rising the fastest?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual police-reported crash count by ZIP code; fastest rise is the ordinary-least-squares linear trend slope over complete years 2013-2025, in crashes per year.
denominator: Count of crash rows for each ZIP code and year (one row per crash); no population, traffic, or travel-exposure denominator.
grouping: Canonical five-digit ZIP codes, excluding default-like 00000, 10000, and 99999; missing, noncanonical, and default-like values are retained as Unknown/nonstandard and not ranked. Display the ten canonical ZIPs with the largest trend slopes.
chart_type: Horizontal bar chart of fitted linear trend slopes for the ten canonical ZIP codes with the largest slopes.
probability: 0.35
WRITTEN ANSWER:
Among canonical ZIP codes, 11430 has the fastest fitted increase at about 1.38 reported crashes per year, with annual counts of 16 in 2013 and 53 in 2025. Among canonical ZIP codes, the chart ranks ordinary-least-squares slopes in annual reported crash counts over complete years 2013-2025; ZIP 11430 ranks highest at about +1.38 crashes per year (16 counted in 2013 and 53 in 2025). This is a defensible finer-grained comparison of absolute reported-crash volume, but ZIP labels are not mapped to boundaries in this file and the counts do not measure risk per resident, trip, or mile. The plan excludes partial 2012 (100,545 rows) and 2026 (36,424 rows); 660,670 of 2,132,218 included rows (30.99%) have missing, noncanonical, or default-like ZIP values, including 644 coded 10000, and are kept as Unknown/nonstandard but excluded from the ranked ZIPs. Total rows changed most between neighboring included years from 2019 to 2020, falling by 98,568 (211,486 to 112,918); because the measure counts rows, an area-count fall across those years can reflect lower source-row volume rather than an area-specific change in risk, so compare with caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
group,trend_slope_crashes_per_year,crash_count_2013,crash_count_2025
11430,1.3846153846153357,16,53
11359,0.4615384615384096,1,7
10278,0.3681318681318888,0,10
10120,0.2142857142856995,0,1
10112,0.14835164835165107,0,1
10041,0.1428571428571484,0,4
11251,0.13736263736262141,0,3
10115,0.11538461538460414,0,4
10045,0.08241758241757882,0,2
10055,0.07142857142856461,0,1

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
- tr_TR11: The output does not call an area safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no population, traffic volume or road length by area).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_STREETNORM: If street names are compared across years that span 2021, names are normalised (trimmed) first, or the output notes that names are padded with spaces in older records (99.7% of named rows in 2020, 23.4% in 2021, 0.0% in 2022); a comparison that splits one street into padded and unpadded variants fails.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.