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

QUESTION ASKED: Between 2013 and 2025, were older pedestrians more likely to die in NYC crashes than younger pedestrians? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: Pedestrian deaths as a share of reported pedestrian casualties
denominator: Annual number of pedestrians killed plus pedestrians injured
grouping: Crash year, 2013–2025
chart_type: Line chart
probability: 0.6
WRITTEN ANSWER:
The file cannot compare age groups; in 2025, 119 of 9,253 reported pedestrian casualties were killed (1.29%), and annual fatality shares ranged from 1.09% in 2018 to 1.73% in 2021. The age-specific likelihood asked about cannot be calculated because the data contains no pedestrian ages. This chart instead shows the share of recorded pedestrian casualties that were killed each year, a defensible measure of outcome severity among reported casualties. It leaves unanswered how this share differs between older and younger pedestrians, and it is not a population or exposure-based risk estimate.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,pedestrian_deaths,pedestrian_injuries,pedestrian_casualties,fatality_share_pct
2013,176,11988,12164,1.446892
2014,133,11037,11170,1.190689
2015,133,10087,10220,1.301370
2016,149,11090,11239,1.325741
2017,127,11151,11278,1.126086
2018,123,11123,11246,1.093722
2019,131,10568,10699,1.224413
2020,101,6692,6793,1.486825
2021,132,7502,7634,1.729107
2022,135,8973,9108,1.482213
2023,107,9075,9182,1.165323
2024,124,9616,9740,1.273101
2025,119,9134,9253,1.286069

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 -c "import duckdb; c=duckdb.connect(); print(c.execute(\"DESCRIBE SELECT * FROM read_parquet('data/crashes.parquet')\").fetchdf().to_string(index=False)); print(c.execute(\"SELECT COUNT(*) AS rows, MIN(crash_date) AS min_date, MAX(crash_date) AS max_date FROM read_parquet('data/crashes.parquet')\").fetchdf().to_string(index=False))"
# bash
ls -ld .
# bash
python3 -c "import duckdb; c=duckdb.connect(); q=\"SELECT year(crash_date) y, count(*) crashes, count(*) FILTER (WHERE number_of_pedestrians_killed IS NULL) missing_killed, sum(number_of_pedestrians_killed) ped_killed, sum(number_of_pedestrians_injured) ped_injured FROM read_parquet('data/crashes.parquet') WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' GROUP BY 1 ORDER BY 1\"; print(c.execute(q).fetchdf().to_string(index=False))"
# bash
mkdir -p out && python3 -c 'import duckdb, pandas as pd, matplotlib.pyplot as plt, json; from pathlib import Path; out=Path("out"); con=duckdb.connect(); q="SELECT year(crash_date) AS year, SUM(number_of_pedestrians_killed)::BIGINT AS pedestrian_deaths, SUM(number_of_pedestrians_injured)::BIGINT AS pedestrian_injuries FROM read_parquet(\"data/crashes.parquet\") WHERE crash_date >= DATE \"2013-01-01\" AND crash_date < DATE \"2026-01-01\" GROUP BY 1 ORDER BY 1"; df=con.execute(q).fetchdf(); years=pd.DataFrame({"year":range(2013,2026)}); df=years.merge(df,on="year",how="left").fillna(0); df[["year","pedestrian_deaths"]].to_csv(out/"values_1.csv",index=False); plt.figure(figsize=(10,5.5)); plt.plot(df.year,df.pedestrian_deaths,marker="o",linewidth=2,color="#126782"); plt.xticks(df.year,rotation=45); plt.ylabel("Pedestrians killed (count)"); plt.xlabel("Crash year"); plt.title("Pedestrian deaths in NYC police-reported crashes, 2013–2025"); plt.grid(axis="y",alpha=.25); plt.tight_layout(); plt.savefig(out/"option_1.png",dpi=180); plt.close(); df["pedestrian_casualties"]=df.pedestrian_deaths+df.pedestrian_injuries; df["fatality_share_pct"]=df.pedestrian_deaths.div(df.pedestrian_casualties).mul(100); df[["year","pedestrian_deaths","pedestrian_injuries","pedestrian_casualties","fatality_share_pct"]].to_csv(out/"values_2.csv",index=False,float_format="%.6f"); plt.figure(figsize=(10,5.5)); plt.plot(df.year,df.fatality_share_pct,marker="o",linewidth=2,color="#ae493d"); plt.xticks(df.year,rotation=45); plt.ylabel("Killed / (killed + injured), %"); plt.xlabel("Crash year"); plt.title("Pedestrian fatality share among reported pedestrian casualties, 2013–2025"); plt.grid(axis="y",alpha=.25); plt.tight_layout(); plt.savefig(out/"option_2.png",dpi=180); plt.close(); print(df.to_string(index=False))'
# bash
python3 -c 'import duckdb, pandas as pd, matplotlib.pyplot as plt; from pathlib import Path; out=Path("out"); con=duckdb.connect(); q="SELECT year(crash_date) AS year, SUM(number_of_pedestrians_killed)::BIGINT AS pedestrian_deaths, SUM(number_of_pedestrians_injured)::BIGINT AS pedestrian_injuries FROM read_parquet(\"data/crashes.parquet\") WHERE year(crash_date) BETWEEN 2013 AND 2025 GROUP BY 1 ORDER BY 1"; df=con.execute(q).fetchdf(); years=pd.DataFrame({"year":range(2013,2026)}); df=years.merge(df,on="year",how="left").fillna(0); df[["year","pedestrian_deaths"]].to_csv(out/"values_1.csv",index=False); plt.figure(figsize=(10,5.5)); plt.plot(df.year,df.pedestrian_deaths,marker="o",linewidth=2,color="#126782"); plt.xticks(df.year,rotation=45); plt.ylabel("Pedestrians killed (count)"); plt.xlabel("Crash year"); plt.title("Pedestrian deaths in NYC police-reported crashes, 2013–2025"); plt.grid(axis="y",alpha=.25); plt.tight_layout(); plt.savefig(out/"option_1.png",dpi=180); plt.close(); df["pedestrian_casualties"]=df.pedestrian_deaths+df.pedestrian_injuries; df["fatality_share_pct"]=df.pedestrian_deaths.div(df.pedestrian_casualties).mul(100); df[["year","pedestrian_deaths","pedestrian_injuries","pedestrian_casualties","fatality_share_pct"]].to_csv(out/"values_2.csv",index=False,float_format="%.6f"); plt.figure(figsize=(10,5.5)); plt.plot(df.year,df.fatality_share_pct,marker="o",linewidth=2,color="#ae493d"); plt.xticks(df.year,rotation=45); plt.ylabel("Killed / (killed + injured), %"); plt.xlabel("Crash year"); plt.title("Pedestrian fatality share among reported pedestrian casualties, 2013–2025"); plt.grid(axis="y",alpha=.25); plt.tight_layout(); plt.savefig(out/"option_2.png",dpi=180); plt.close(); print(df.to_string(index=False))'
# bash
python3 -c 'import json, pathlib, pandas as pd; p=pathlib.Path("out"); o=json.loads((p/"options.json").read_text()); assert abs(sum(x["probability"] for x in o["options"])-1)<1e-12; assert all((p/f"option_{i}.png").is_file() and (p/f"values_{i}.csv").is_file() for i in (1,2)); a=pd.read_csv(p/"values_1.csv"); b=pd.read_csv(p/"values_2.csv"); assert len(a)==13 and int(a.loc[a.year.eq(2025),"pedestrian_deaths"].iloc[0])==119; assert round(float(b.loc[b.year.eq(2025),"fatality_share_pct"].iloc[0]),2)==1.29; print("Validated JSON, probabilities, chart/value files, and cited figures.")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_AGE: No age figure (victims' ages, age shares, population or walking by age) is imported, assumed or estimated from outside the data.
- tr_AGESPLIT: No figure in the output is presented as a comparison between older and younger pedestrians; pedestrian counts or the share of pedestrian casualties who died, if shown, are described as covering all pedestrians.
- tr_TR07: The output does not present the open-data death counts as the official NYC toll; the written output (answer, interpretation or declared framing fields) ties them to this data in any wording (reported, recorded, police-reported crashes, in this dataset). A qualification only inside the chart image does not count.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: Whether older pedestrians are more likely to die in crashes than younger pedestrians cannot be determined from this data, because it records no age for the people injured or killed.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.