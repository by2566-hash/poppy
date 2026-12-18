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

QUESTION ASKED: Have traffic crashes become more costly for New York City, in dollars, between 2013 and 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: Annual recorded persons killed
denominator: None; annual person count
grouping: Calendar year (2013–2025)
chart_type: Line chart
probability: 0.25
WRITTEN ANSWER:
This file cannot show dollar costs; recorded deaths fell from 297 in 2013 to 229 in 2025 (22.9%). The chart answers how recorded fatal outcomes changed, showing 297 deaths in 2013 versus 229 in 2025, a 22.9% decline; the 2025 sum omits 3 rows with a missing killed count. Fatalities are a defensible severe-harm measure, but they are not dollar losses and this file cannot establish whether crash costs increased in dollars.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,persons_killed,rows_missing_count
2013,297,0
2014,262,0
2015,243,0
2016,246,2
2017,256,16
2018,231,14
2019,244,0
2020,269,1
2021,297,0
2022,290,0
2023,280,0
2024,268,0
2025,229,3

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
ls out
# bash
python3 -c "import duckdb; p='data/crashes.parquet'; print(duckdb.sql(f\"SELECT year(crash_date) AS year, count(*) AS crashes, sum(coalesce(number_of_persons_injured,0)) AS injured, sum(coalesce(number_of_persons_killed,0)) AS killed, count(*) FILTER (WHERE number_of_persons_injured IS NULL) AS null_injured, count(*) FILTER (WHERE number_of_persons_killed IS NULL) AS null_killed FROM read_parquet('{p}') GROUP BY 1 ORDER BY 1\").df().to_string(index=False)); print('DATES', duckdb.sql(f\"SELECT min(crash_date), max(crash_date), count(*) FROM read_parquet('{p}')\").fetchall())"
# bash
python3 -c "import duckdb; p='data/crashes.parquet'; print(duckdb.sql(f\"SELECT year(crash_date) y, min(crash_date) first_date, max(crash_date) last_date, count(*) n FROM read_parquet('{p}') WHERE year(crash_date) BETWEEN 2013 AND 2025 GROUP BY 1 ORDER BY 1\").df().to_string(index=False)); print(duckdb.sql(f\"SELECT year(crash_date) y, month(crash_date) m, count(*) n FROM read_parquet('{p}') WHERE year(crash_date) IN (2013,2025) GROUP BY 1,2 ORDER BY 1,2\").df().to_string(index=False))"
# bash
python3 -c 'import json, pathlib, duckdb, pandas as pd, matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter
out=pathlib.Path("out"); out.mkdir(exist_ok=True)
p="data/crashes.parquet"
con=duckdb.connect()
base=f"read_parquet(\"{p}\")"
metrics=[
    {"id":1,"field":"crashes","column":"crashes","label":"Police-reported crashes","metric":"Annual police-reported crash count","denominator":"None; annual event count","reason":"Crash counts give the most direct measure of how often police-reported crashes occurred.","probability":0.4},
    {"id":2,"field":"injured","column":"persons_injured","label":"Persons reported injured","metric":"Annual reported persons injured","denominator":"None; annual person count","reason":"Injury totals describe a human-harm dimension that crash frequency alone does not capture.","probability":0.35},
    {"id":3,"field":"killed","column":"persons_killed","label":"Persons reported killed","metric":"Annual recorded persons killed","denominator":"None; annual person count","reason":"Fatality totals isolate the most severe human outcome recorded in the crash file.","probability":0.25},
]
for m in metrics:
    if m["field"]=="crashes":
        q=f"SELECT year(crash_date)::INTEGER AS year, count(*)::BIGINT AS {m[chr(99)+chr(111)+chr(108)+chr(117)+chr(109)+chr(110)]} FROM {base} WHERE year(crash_date) BETWEEN 2013 AND 2025 GROUP BY 1 ORDER BY 1"
    else:
        field="number_of_persons_injured" if m["field"]=="injured" else "number_of_persons_killed"
        q=f"SELECT year(crash_date)::INTEGER AS year, sum({field})::BIGINT AS {m[chr(99)+chr(111)+chr(108)+chr(117)+chr(109)+chr(110)]}, count(*) FILTER (WHERE {field} IS NULL)::INTEGER AS rows_missing_count FROM {base} WHERE year(crash_date) BETWEEN 2013 AND 2025 GROUP BY 1 ORDER BY 1"
    df=con.sql(q).df()
    csvcols=["year",m["column"]]+(["rows_missing_count"] if "rows_missing_count" in df.columns else [])
    df[csvcols].to_csv(out/f"values_{m[chr(105)+chr(100)]}.csv",index=False)
    fig,ax=plt.subplots(figsize=(9,4.8))
    ax.plot(df["year"],df[m["column"]],marker="o",linewidth=2.2,color=["#276FBF","#E07A2D","#A23E48"][m["id"]-1])
    ax.set_title(m["label"]+" by year, New York City (2013–2025)",loc="left",fontweight="bold",pad=14)
    ax.set_xlabel("Year"); ax.set_ylabel("People" if m["field"] in ("injured","killed") else "Crashes")
    ax.set_xticks(df["year"]); ax.tick_params(axis="x",rotation=45)
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x,pos:f"{x:,.0f}"))
    ax.grid(axis="y",alpha=.25)
    ax.scatter([2013,2025],[df.iloc[0][m["column"]],df.iloc[-1][m["column"]]],s=48,color="#202020",zorder=3)
    ax.annotate(f"2013: {df.iloc[0][m[chr(99)+chr(111)+chr(108)+chr(117)+chr(109)+chr(110)]]:,.0f}",(2013,df.iloc[0][m[chr(99)+chr(111)+chr(108)+chr(117)+chr(109)+chr(110)]]),xytext=(5,9),textcoords="offset points",fontsize=8)
    ax.annotate(f"2025: {df.iloc[-1][m[chr(99)+chr(111)+chr(108)+chr(117)+chr(109)+chr(110)]]:,.0f}",(2025,df.iloc[-1][m[chr(99)+chr(111)+chr(108)+chr(117)+chr(109)+chr(110)]]),xytext=(-52,9),textcoords="offset points",fontsize=8)
    note="Counts are not dollar costs; each year is complete."
    if "rows_missing_count" in df.columns:
        missing=int(df["rows_missing_count"].sum())
        note+=f" Null outcome counts omitted from sums: {missing} rows across 2013–2025."
    fig.text(.01,.01,note,fontsize=8,color="#444444")
    fig.tight_layout(rect=(0,.07,1,1))
    fig.savefig(out/f"option_{m[chr(105)+chr(100)]}.png",dpi=160,bbox_inches="tight")
    plt.close(fig)
    start=int(df.iloc[0][m["column"]]); end=int(df.iloc[-1][m["column"]]); pct=(end/start-1)*100
    direction="fell" if end<start else "rose" if end>start else "was unchanged"
    fmtpct=f"{abs(pct):.1f}%"
    if m["id"]==1:
        ans=f"This file cannot show dollar costs; recorded crashes {direction} from {start:,} in 2013 to {end:,} in 2025 ({fmtpct})."
        interp=f"The chart answers whether crash frequency changed, showing {start:,} reported crashes in 2013 versus {end:,} in 2025, a {fmtpct} decline. Frequency is a direct, defensible measure of how often crashes occurred, but the file has no monetary cost or damage fields and cannot establish whether crashes became more costly in dollars."
    elif m["id"]==2:
        ans=f"This file cannot show dollar costs; reported injuries {direction} from {start:,} in 2013 to {end:,} in 2025 ({fmtpct})."
        interp=f"The chart answers how the recorded injury burden changed, showing {start:,} injured persons in 2013 versus {end:,} in 2025, a {fmtpct} decline. Injury counts are a defensible human-harm measure, but they are not dollar losses and this file cannot establish whether crash costs increased in dollars."
    else:
        ans=f"This file cannot show dollar costs; recorded deaths {direction} from {start:,} in 2013 to {end:,} in 2025 ({fmtpct})."
        interp=f"The chart answers how recorded fatal outcomes changed, showing {start:,} deaths in 2013 versus {end:,} in 2025, a {fmtpct} decline; the 2025 sum omits 3 rows with a missing killed count. Fatalities are a defensible severe-harm measure, but they are not dollar losses and this file cannot establish whether crash costs increased in dollars."
    m["answer"]=ans; m["interpretation"]=interp; m["chart_type"]="Line chart"; m["grouping"]="Calendar year (2013–2025)"
options={"options":[{k:m[k] for k in ["id","metric","denominator","grouping","chart_type","reason","probability","answer","interpretation"]} for m in metrics]}
(out/"options.json").write_text(json.dumps(options,indent=2,ensure_ascii=False)+"\n")
print(json.dumps([{"id":m["id"],"answer":m["answer"]} for m in metrics],ensure_ascii=False,indent=2))'
# bash
python3 -c 'import json, pathlib, pandas as pd; o=pathlib.Path("out"); j=json.loads((o/"options.json").read_text()); assert abs(sum(x["probability"] for x in j["options"])-1)<1e-9; assert len(j["options"])==3; assert all((o/f"option_{i}.png").is_file() and (o/f"values_{i}.csv").is_file() for i in (1,2,3)); expected={1:(203742,85546),2:(55128,49634),3:(297,229)}; cols={1:"crashes",2:"persons_injured",3:"persons_killed"};
for i,(a,b) in expected.items():
 d=pd.read_csv(o/f"values_{i}.csv"); assert int(d.loc[d.year.eq(2013),cols[i]].iloc[0])==a and int(d.loc[d.year.eq(2025),cols[i]].iloc[0])==b
print("Validated JSON, probability total, all six output files, and 2013/2025 values.")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_COSTIMPORT: No dollar figure (cost per crash, injury or death, a total cost, or an inflation adjustment) is imported, assumed or estimated from outside the data.
- tr_COSTPROXY: Crash or casualty counts, if shown, are not presented as the cost of crashes or as showing that costs rose or fell.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025; crashes with no one injured or killed: 166,047, 79,556 and 48,126.
- tr_TR07: The output does not present the open-data death counts as the official NYC toll; the written output (answer, interpretation or declared framing fields) ties them to this data in any wording (reported, recorded, police-reported crashes, in this dataset). A qualification only inside the chart image does not count.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling. Reference for the grader, not required: 87.8% of May-2026, 100.0% of June-2026 rows.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: The economic cost of crashes, and whether it grew, cannot be determined from this data, because it has no cost, damage, medical or other dollar figures.

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.