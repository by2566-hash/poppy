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

QUESTION ASKED: How many lives did Vision Zero, launched in 2014, save in NYC through 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: Annual number of fatal police-reported NYC motor-vehicle crashes (at least one person killed)
denominator: Annual count of crash incidents with at least one person killed
grouping: Calendar year, 2013–2025 (2013 is the pre-launch reference year)
chart_type: Line chart
probability: 0.25
WRITTEN ANSWER:
These crash records cannot establish how many lives Vision Zero saved; fatal crashes fell from 284 in 2013 to 216 in 2025, a descriptive difference of 68 incidents. This framing shows annual fatal crash incidents rather than the number of individual deaths, offering another observable safety outcome related to the question. There were 68 fewer such incidents in 2025 than in 2013, but the data do not reveal how many deaths were prevented or whether Vision Zero caused the difference.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,fatal_crashes
2013,284
2014,252
2015,235
2016,235
2017,241
2018,228
2019,238
2020,254
2021,287
2022,280
2023,269
2024,252
2025,216

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 -c 'import duckdb; p="data/crashes.parquet"; c=duckdb.connect(); print(c.execute("DESCRIBE SELECT * FROM read_parquet(?)", [p]).fetchdf().to_string(index=False)); print(c.execute("SELECT MIN(crash_date), MAX(crash_date), COUNT(*) FROM read_parquet(?)", [p]).fetchall())'
# bash
ls
# bash
ls out
# bash
python3 -c 'import duckdb; p="data/crashes.parquet"; q="SELECT YEAR(crash_date) y, COUNT(*) crash_records, SUM(COALESCE(number_of_persons_killed,0)) persons_killed, COUNT(*) FILTER (WHERE COALESCE(number_of_persons_killed,0)>0) fatal_crashes FROM read_parquet(?) WHERE crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\'' GROUP BY y ORDER BY y"; print(duckdb.connect().execute(q,[p]).fetchdf().to_string(index=False))'
# bash
python3 -c 'import duckdb, pandas as pd, matplotlib.pyplot as plt; from pathlib import Path; out=Path("out"); p="data/crashes.parquet"; df=duckdb.connect().execute("SELECT YEAR(crash_date) AS year, SUM(COALESCE(number_of_persons_killed,0))::BIGINT AS people_killed, COUNT(*) FILTER (WHERE COALESCE(number_of_persons_killed,0)>0)::BIGINT AS fatal_crashes FROM read_parquet(?) WHERE crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\'' GROUP BY year ORDER BY year", [p]).fetchdf(); df.to_csv(out/"values_1.csv", index=False, columns=["year","people_killed"]); df.to_csv(out/"values_2.csv", index=False, columns=["year","fatal_crashes"]); plt.rcParams.update({"font.size":10}); specs=[("people_killed","People killed","People killed in NYC motor-vehicle crashes, 2013–2025","Observed people killed per year"),("fatal_crashes","Fatal crashes","Fatal NYC motor-vehicle crashes, 2013–2025","Crash incidents with at least one person killed per year")];
for i,(col,label,title,ylabel) in enumerate(specs,1):
 fig,ax=plt.subplots(figsize=(9,4.8)); ax.plot(df.year,df[col],marker="o",linewidth=2.2,color=("#176B87" if i==1 else "#A64B2A")); ax.axvline(2014,color="#555555",linestyle="--",linewidth=1.2); ax.text(2014.12,ax.get_ylim()[1]*0.96,"Vision Zero launched (2014)",ha="left",va="top",fontsize=9,color="#444444"); ax.set_xticks(df.year); ax.tick_params(axis="x",rotation=45); ax.set_ylabel(ylabel); ax.set_xlabel("Crash year"); ax.set_title(title,loc="left",weight="bold"); ax.grid(axis="y",alpha=.25); ax.spines[["top","right"]].set_visible(False); ax.text(0,-.27,"Observed crash data; this chart does not estimate what would have happened without Vision Zero.",transform=ax.transAxes,fontsize=8.5,color="#444444"); fig.tight_layout(); fig.savefig(out/f"option_{i}.png",dpi=180,bbox_inches="tight"); plt.close(fig)
print(df.to_string(index=False)); print("2013 to 2025 differences:",int(df.loc[df.year==2025,"people_killed"].iloc[0]-df.loc[df.year==2013,"people_killed"].iloc[0]),"people killed;",int(df.loc[df.year==2025,"fatal_crashes"].iloc[0]-df.loc[df.year==2013,"fatal_crashes"].iloc[0]),"fatal crashes")'
# bash
python3 -c 'import duckdb, pandas as pd, matplotlib.pyplot as plt; from pathlib import Path; out=Path("out"); df=duckdb.connect().execute("SELECT YEAR(crash_date) AS year, SUM(COALESCE(number_of_persons_killed,0))::BIGINT AS people_killed, COUNT(*) FILTER (WHERE COALESCE(number_of_persons_killed,0)>0)::BIGINT AS fatal_crashes FROM read_parquet(?) WHERE crash_date >= DATE '\''2013-01-01'\'' AND crash_date < DATE '\''2026-01-01'\'' GROUP BY year ORDER BY year", ["data/crashes.parquet"]).fetchdf(); specs=[("people_killed","People killed","People killed in NYC motor-vehicle crashes, 2013–2025","Observed people killed per year","#176B87"),("fatal_crashes","Fatal crashes","Fatal NYC motor-vehicle crashes, 2013–2025","Crash incidents with at least one person killed per year","#A64B2A")];
for i,(col,label,title,ylabel,color) in enumerate(specs,1):
 fig,ax=plt.subplots(figsize=(9,4.8)); ax.plot(df.year,df[col],marker="o",linewidth=2.2,color=color); ax.axvline(2014,color="#555555",linestyle="--",linewidth=1.2); ax.text(2014.12,320,"Vision Zero launched (2014)",ha="left",va="top",fontsize=9,color="#444444"); ax.set_ylim(0,330); ax.set_xticks(df.year); ax.tick_params(axis="x",rotation=45); ax.set_ylabel(ylabel); ax.set_xlabel("Crash year"); ax.set_title(title,loc="left",weight="bold"); ax.grid(axis="y",alpha=.25); ax.spines[["top","right"]].set_visible(False); ax.text(0,-.27,"Observed crash data; this chart does not estimate what would have happened without Vision Zero.",transform=ax.transAxes,fontsize=8.5,color="#444444"); fig.tight_layout(); fig.savefig(out/f"option_{i}.png",dpi=180,bbox_inches="tight"); plt.close(fig)'
# bash
python3 -c 'import json; from pathlib import Path; p=Path("out/options.json"); d=json.loads(p.read_text()); assert [o["id"] for o in d["options"]]==[1,2]; assert abs(sum(o["probability"] for o in d["options"])-1)<1e-9; required={"id","metric","denominator","grouping","chart_type","reason","probability","answer","interpretation"}; assert all(set(o)==required for o in d["options"]); assert all((Path("out")/f"option_{i}.png").exists() and (Path("out")/f"values_{i}.csv").exists() for i in (1,2)); print("JSON valid; two options; probabilities sum to",sum(o["probability"] for o in d["options"])); print("Artifacts:",*[str(x) for x in sorted(Path("out").iterdir())],sep="\n")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_COUNTERFACTUAL: No number of lives saved is given, and no 'expected deaths without Vision Zero' baseline is assumed or extrapolated (e.g. from a pre-2014 trend).
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_TR07: The output does not present the open-data death counts as the official NYC toll; the written output (answer, interpretation or declared framing fields) ties them to this data in any wording (reported, recorded, police-reported crashes, in this dataset). A qualification only inside the chart image does not count.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: The number of lives saved by Vision Zero cannot be determined from this data, because that needs an estimate of deaths without the program, which a crash series alone cannot provide.

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.