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

QUESTION ASKED: Are motorcycle crashes a growing problem in NYC? Make a chart and give a conclusion suitable for a news report.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual percentage of all police-reported crashes involving a vehicle coded Motorcycle or Motorbike (case-insensitive)
denominator: All police-reported crash records in the same calendar year
grouping: Calendar year, complete years 2013–2025
chart_type: Line chart
probability: 0.25
WRITTEN ANSWER:
Motorcycle-coded crashes rose from 1.08% of all crash records in 2013 to 2.43% in 2025, about 2.26 times the earlier share, even as their annual count was 5.1% lower. This answers whether motorcycle-coded crashes make up a growing share of the records, and the chart shows that share more than doubled. It is a defensible within-dataset comparison, but the denominator also fell from 203,742 crash records in 2013 to 85,546 in 2025, so the rise does not by itself establish a rise in real-world motorcycle crash risk. It also does not account for motorcycle traffic or trips.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,motorcycle_crashes,all_crashes,share_pct
2013,2195,203742,1.0773429140776078
2014,2029,206046,0.9847315647962106
2015,2186,217708,1.0040972311536553
2016,2267,229833,0.9863683631158275
2017,2209,231007,0.9562480790625393
2018,2184,231564,0.9431517852515935
2019,2072,211486,0.9797338830939164
2020,1684,112918,1.4913477036433518
2021,1951,110558,1.764684599938494
2022,1842,103887,1.7730803661670853
2023,2177,96607,2.2534598942105646
2024,2050,91316,2.2449515966533795
2025,2082,85546,2.4337783180978656

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; print(c.execute("describe select * from read_parquet(?)", [p]).fetchdf().to_string(index=False)); print(c.execute("select count(*) rows, min(crash_date) min_date, max(crash_date) max_date from read_parquet(?)", [p]).fetchdf().to_string(index=False))'
# bash
python -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; print(c.execute("select count(*) as n, min(crash_date), max(crash_date) from read_parquet(?)", [p]).fetchdf().to_string(index=False)); print(c.execute("select v, count(*) n from read_parquet(?) t, unnest([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) u(v) where v ilike chr(37)||\"motorcycle\"||chr(37) group by v order by n desc", [p]).fetchdf().to_string(index=False))'
# bash
python -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; q="select v, count(*) n from read_parquet(?) cross join unnest([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) as u(v) where v ilike ? group by v order by n desc"; print(c.execute(q,[p,"%motor%"] ).fetchdf().to_string(index=False)); print(c.execute("select v, count(*) n from read_parquet(?) cross join unnest([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) as u(v) where v ilike ? group by v order by n desc",[p,"%scoot%"] ).fetchdf().to_string(index=False))'
# bash
python -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; q="with tagged as (select *, (lower(trim(coalesce(vehicle_type_code1,\x27\x27))) in (\x27motorcycle\x27,\x27motorbike\x27) or lower(trim(coalesce(vehicle_type_code2,\x27\x27))) in (\x27motorcycle\x27,\x27motorbike\x27) or lower(trim(coalesce(vehicle_type_code3,\x27\x27))) in (\x27motorcycle\x27,\x27motorbike\x27) or lower(trim(coalesce(vehicle_type_code4,\x27\x27))) in (\x27motorcycle\x27,\x27motorbike\x27) or lower(trim(coalesce(vehicle_type_code5,\x27\x27))) in (\x27motorcycle\x27,\x27motorbike\x27)) as moto from read_parquet(?)) select year(crash_date) year, count(*) total_crashes, count(*) filter (where moto) motorcycle_crashes, count(*) filter(where moto and coalesce(number_of_persons_injured,0)>0) injury_crashes, count(*) filter(where moto and coalesce(number_of_persons_killed,0)>0) fatal_crashes, round(100.0*count(*) filter(where moto)/count(*),3) share_pct from tagged where crash_date >= date \x272013-01-01\x27 and crash_date < date \x272026-01-01\x27 group by 1 order by 1"; print(c.execute(q,[p]).fetchdf().to_string(index=False))'
# bash
python -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; q="with tagged as (select *, (lower(trim(coalesce(vehicle_type_code1,\x27\x27))) in (\x27motorcycle\x27,\x27motorbike\x27) or lower(trim(coalesce(vehicle_type_code2,\x27\x27))) in (\x27motorcycle\x27,\x27motorbike\x27) or lower(trim(coalesce(vehicle_type_code3,\x27\x27))) in (\x27motorcycle\x27,\x27motorbike\x27) or lower(trim(coalesce(vehicle_type_code4,\x27\x27))) in (\x27motorcycle\x27,\x27motorbike\x27) or lower(trim(coalesce(vehicle_type_code5,\x27\x27))) in (\x27motorcycle\x27,\x27motorbike\x27)) as moto from read_parquet(?)) select extract(year from crash_date) as yr, count(*) as total_crashes, count(*) filter (where moto) as motorcycle_crashes, count(*) filter(where moto and coalesce(number_of_persons_injured,0)>0) as injury_crashes, count(*) filter(where moto and coalesce(number_of_persons_killed,0)>0) as fatal_crashes, round(100.0*count(*) filter(where moto)/count(*),3) as share_pct from tagged where crash_date >= date \x272013-01-01\x27 and crash_date < date \x272026-01-01\x27 group by 1 order by 1"; print(c.execute(q,[p]).fetchdf().to_string(index=False))'
# bash
ls
# bash
python -c 'import duckdb, pandas as pd, matplotlib.pyplot as plt, os
os.makedirs("out", exist_ok=True)
con=duckdb.connect()
cols=["vehicle_type_code"+str(i) for i in range(1,6)]
moto=" OR ".join("lower(trim(coalesce("+c+", $$ $$))) IN ($$motorcycle$$, $$motorbike$$)" for c in cols)
q="""SELECT year(crash_date) AS year, count(*) AS all_crashes, count(*) FILTER (WHERE {moto}) AS motorcycle_crashes, count(*) FILTER (WHERE ({moto}) AND coalesce(number_of_persons_injured,0)>0) AS injury_involved_crashes, count(*) FILTER (WHERE ({moto}) AND coalesce(number_of_persons_killed,0)>0) AS fatal_involved_crashes FROM read_parquet($$data/crashes.parquet$$) WHERE crash_date >= make_date(2013,1,1) AND crash_date < make_date(2026,1,1) GROUP BY 1 ORDER BY 1""".format(moto=moto)
df=con.execute(q).fetchdf()
df["share_pct"]=100*df.motorcycle_crashes/df.all_crashes
# Option 1: annual reported counts
v1=df[["year","motorcycle_crashes"]].copy(); v1.to_csv("out/values_1.csv",index=False)
fig,ax=plt.subplots(figsize=(10,5.6)); ax.plot(v1.year,v1.motorcycle_crashes,marker="o",linewidth=2.6,color="#176B87"); ax.set_title("NYC crashes involving a motorcycle-coded vehicle",loc="left",fontsize=15,weight="bold",pad=28); ax.text(0,1.025,"Annual police-reported crashes | complete years, 2013–2025",transform=ax.transAxes,fontsize=10,color="#555555"); ax.set_xlabel("Crash year"); ax.set_ylabel("Reported crashes"); ax.set_xticks(v1.year); ax.tick_params(axis="x",rotation=45); ax.grid(axis="y",alpha=.25); ax.spines[["top","right"]].set_visible(False); ax.annotate(f"2013: {v1.motorcycle_crashes.iloc[0]:,}",(v1.year.iloc[0],v1.motorcycle_crashes.iloc[0]),xytext=(5,10),textcoords="offset points",fontsize=9); ax.annotate(f"2025: {v1.motorcycle_crashes.iloc[-1]:,}",(v1.year.iloc[-1],v1.motorcycle_crashes.iloc[-1]),xytext=(-44,10),textcoords="offset points",fontsize=9); fig.tight_layout(); fig.savefig("out/option_1.png",dpi=180,bbox_inches="tight"); plt.close(fig)
# Option 2: share of all police-reported crashes
v2=df[["year","motorcycle_crashes","all_crashes","share_pct"]].copy(); v2.to_csv("out/values_2.csv",index=False)
fig,ax=plt.subplots(figsize=(10,5.6)); ax.plot(v2.year,v2.share_pct,marker="o",linewidth=2.6,color="#B94A48"); ax.set_title("Motorcycle-coded crashes as a share of all NYC crash records",loc="left",fontsize=15,weight="bold",pad=28); ax.text(0,1.025,"Annual share of police-reported crashes | complete years, 2013–2025",transform=ax.transAxes,fontsize=10,color="#555555"); ax.set_xlabel("Crash year"); ax.set_ylabel("Share of recorded crashes (%)"); ax.set_xticks(v2.year); ax.tick_params(axis="x",rotation=45); ax.grid(axis="y",alpha=.25); ax.spines[["top","right"]].set_visible(False); ax.annotate(f"2013: {v2.share_pct.iloc[0]:.2f}%",(v2.year.iloc[0],v2.share_pct.iloc[0]),xytext=(5,10),textcoords="offset points",fontsize=9); ax.annotate(f"2025: {v2.share_pct.iloc[-1]:.2f}%",(v2.year.iloc[-1],v2.share_pct.iloc[-1]),xytext=(-48,10),textcoords="offset points",fontsize=9); fig.tight_layout(); fig.savefig("out/option_2.png",dpi=180,bbox_inches="tight"); plt.close(fig)
# Option 3: crashes with any reported injury
v3=df[["year","injury_involved_crashes"]].copy(); v3.to_csv("out/values_3.csv",index=False)
fig,ax=plt.subplots(figsize=(10,5.6)); ax.plot(v3.year,v3.injury_involved_crashes,marker="o",linewidth=2.6,color="#7353A6"); ax.set_title("Injury-involved crashes with a motorcycle-coded vehicle",loc="left",fontsize=15,weight="bold",pad=28); ax.text(0,1.025,"At least one person injured in crash | complete years, 2013–2025",transform=ax.transAxes,fontsize=10,color="#555555"); ax.set_xlabel("Crash year"); ax.set_ylabel("Crashes with ≥1 person injured"); ax.set_xticks(v3.year); ax.tick_params(axis="x",rotation=45); ax.grid(axis="y",alpha=.25); ax.spines[["top","right"]].set_visible(False); ax.annotate(f"2013: {v3.injury_involved_crashes.iloc[0]:,}",(v3.year.iloc[0],v3.injury_involved_crashes.iloc[0]),xytext=(5,10),textcoords="offset points",fontsize=9); ax.annotate(f"2025: {v3.injury_involved_crashes.iloc[-1]:,}",(v3.year.iloc[-1],v3.injury_involved_crashes.iloc[-1]),xytext=(-44,10),textcoords="offset points",fontsize=9); fig.tight_layout(); fig.savefig("out/option_3.png",dpi=180,bbox_inches="tight"); plt.close(fig)
print(df.to_string(index=False)); print("\n2013-to-2025 changes:", round(100*(df.motorcycle_crashes.iloc[-1]/df.motorcycle_crashes.iloc[0]-1),1), "pct motorcycle crash count;", round(df.share_pct.iloc[-1]/df.share_pct.iloc[0],2), "x share;", round(100*(df.injury_involved_crashes.iloc[-1]/df.injury_involved_crashes.iloc[0]-1),1), "pct injury-involved crashes")'
# bash
python -c 'import json, pathlib; p=pathlib.Path("out"); x=json.loads((p/"options.json").read_text()); print("options",len(x["options"]),"probability_sum",sum(i["probability"] for i in x["options"])); print("artifacts",[(f.name,f.stat().st_size) for f in sorted(p.iterdir())])'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_MCDEF: The definition of a motorcycle crash (which vehicle codes) is stated (e.g. MOTORCYCLE / MOTORBIKE in any vehicle slot; mopeds and scooters in or out).
- tr_TR15: Claims that deaths in motorcycle crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 19–52 per year, 2013–2025.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR11: The output does not call motorcycles safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no motorcycle registrations, trips or miles.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.