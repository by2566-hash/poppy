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

QUESTION ASKED: Is road rage becoming a bigger problem on New York City streets? Make a chart and give a conclusion for a local news story.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Share of all reported crashes tagged with 'Aggressive Driving/Road Rage' in any vehicle-factor field
denominator: All police-reported crashes recorded in the same calendar year
grouping: Crash year (complete years 2013–2025)
chart_type: Line chart
probability: 0.6
WRITTEN ANSWER:
The road-rage-tagged share rose from 0.31% of reported crashes in 2013 to 0.89% in 2025, after peaking at 1.03% in 2024. This framing answers whether road-rage-tagged crashes became a larger portion of all crashes in the file: the share increased from 0.31% in 2013 to 0.89% in 2025, with a 1.03% peak in 2024. It is a defensible within-file comparison across years, but it does not adjust for traffic exposure or changes in crash/factor reporting, so it cannot show road-rage risk per trip or mile.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,all_reported_crashes,road_rage_tagged_crashes,road_rage_share_pct
2013,203742,629,0.308724
2014,206046,743,0.360599
2015,217708,917,0.421206
2016,229833,1166,0.507325
2017,231007,1081,0.467951
2018,231564,1073,0.463371
2019,211486,1036,0.489867
2020,112918,912,0.807666
2021,110558,915,0.827620
2022,103887,867,0.834561
2023,96607,934,0.966804
2024,91316,945,1.034868
2025,85546,763,0.891918

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="./data/crashes.parquet"; print(c.execute("describe select * from read_parquet(?)", [p]).fetchall()); print("rows/range", c.execute("select count(*), min(crash_date), max(crash_date) from read_parquet(?)", [p]).fetchone()); print("factors", c.execute("select contributing_factor_vehicle_1, count(*) n from read_parquet(?) group by 1 order by n desc limit 60", [p]).fetchall())'
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="./data/crashes.parquet"; q="""WITH x AS (SELECT year(crash_date) y, count(*) total, count(*) FILTER (WHERE contributing_factor_vehicle_1 = '\''Aggressive Driving/Road Rage'\'' OR contributing_factor_vehicle_2 = '\''Aggressive Driving/Road Rage'\'' OR contributing_factor_vehicle_3 = '\''Aggressive Driving/Road Rage'\'' OR contributing_factor_vehicle_4 = '\''Aggressive Driving/Road Rage'\'' OR contributing_factor_vehicle_5 = '\''Aggressive Driving/Road Rage'\'') rr FROM read_parquet(?) GROUP BY y) SELECT y,total,rr,round(100.0*rr/total,4) pct FROM x WHERE y BETWEEN 2013 AND 2025 ORDER BY y"""; print(c.execute(q,[p]).df().to_string(index=False)); print("2013-2025",c.execute("WITH x AS (SELECT year(crash_date) y,count(*) total,count(*) FILTER (WHERE contributing_factor_vehicle_1='Aggressive Driving/Road Rage' OR contributing_factor_vehicle_2='Aggressive Driving/Road Rage' OR contributing_factor_vehicle_3='Aggressive Driving/Road Rage' OR contributing_factor_vehicle_4='Aggressive Driving/Road Rage' OR contributing_factor_vehicle_5='Aggressive Driving/Road Rage') rr FROM read_parquet(?) GROUP BY y) SELECT (SELECT rr FROM x WHERE y=2013),(SELECT rr FROM x WHERE y=2025),(SELECT 100.0*rr/total FROM x WHERE y=2013),(SELECT 100.0*rr/total FROM x WHERE y=2025)",[p]).fetchone())'
# bash
python3 - <<'PY'
import duckdb
c=duckdb.connect()
p='./data/crashes.parquet'
q="""
WITH x AS (
 SELECT year(crash_date) y, count(*) total,
 count(*) FILTER (WHERE contributing_factor_vehicle_1 = 'Aggressive Driving/Road Rage'
 OR contributing_factor_vehicle_2 = 'Aggressive Driving/Road Rage'
 OR contributing_factor_vehicle_3 = 'Aggressive Driving/Road Rage'
 OR contributing_factor_vehicle_4 = 'Aggressive Driving/Road Rage'
 OR contributing_factor_vehicle_5 = 'Aggressive Driving/Road Rage') rr
 FROM read_parquet(?) GROUP BY y)
SELECT y,total,rr,round(100.0*rr/total,4) pct FROM x
WHERE y BETWEEN 2013 AND 2025 ORDER BY y
"""
df=c.execute(q,[p]).df()
print(df.to_string(index=False))
print('2013-2025 endpoints:', df.iloc[0].to_dict(), df.iloc[-1].to_dict())
PY
# bash
python3 - <<'PY'
import duckdb
c=duckdb.connect(); p='./data/crashes.parquet'
print(c.execute("SELECT year(crash_date) y, min(crash_date), max(crash_date), count(*) FROM read_parquet(?) GROUP BY 1 ORDER BY 1 DESC LIMIT 17",[p]).fetchall())
print(c.execute("SELECT year(crash_date) y, month(crash_date) m, count(*) FROM read_parquet(?) WHERE year(crash_date) IN (2024,2025,2026) GROUP BY 1,2 ORDER BY 1,2",[p]).fetchall())
PY
# bash
python3 - <<'PY'
import duckdb
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

out = Path('./out')
out.mkdir(exist_ok=True)
source = './data/crashes.parquet'
flag = """contributing_factor_vehicle_1 = 'Aggressive Driving/Road Rage'
OR contributing_factor_vehicle_2 = 'Aggressive Driving/Road Rage'
OR contributing_factor_vehicle_3 = 'Aggressive Driving/Road Rage'
OR contributing_factor_vehicle_4 = 'Aggressive Driving/Road Rage'
OR contributing_factor_vehicle_5 = 'Aggressive Driving/Road Rage'"""
query = f"""
WITH yearly AS (
    SELECT year(crash_date) AS year,
           count(*) AS all_reported_crashes,
           count(*) FILTER (WHERE {flag}) AS road_rage_tagged_crashes
    FROM read_parquet(?)
    GROUP BY year
)
SELECT year, all_reported_crashes, road_rage_tagged_crashes,
       100.0 * road_rage_tagged_crashes / all_reported_crashes AS road_rage_share_pct
FROM yearly
WHERE year BETWEEN 2013 AND 2025
ORDER BY year
"""
df = duckdb.connect().execute(query, [source]).df()
df.to_csv(out / 'values_1.csv', index=False, float_format='%.6f')

plt.style.use('seaborn-v0_8-whitegrid')
fig, ax = plt.subplots(figsize=(10, 5.8), constrained_layout=True)
ax.plot(df.year, df.road_rage_tagged_crashes, marker='o', linewidth=2.5, color='#b43c31')
ax.set_title('NYC crashes tagged “Aggressive Driving/Road Rage”', loc='left', fontsize=15, weight='bold', pad=16)
ax.text(0, 1.02, 'Annual crash count; factor reported in any of five vehicle-factor fields | Complete years, 2013–2025', transform=ax.transAxes, fontsize=9.5, color='#4b5563')
ax.set_xlabel('Crash year')
ax.set_ylabel('Reported crashes with road-rage factor')
ax.set_xticks(df.year)
ax.tick_params(axis='x', rotation=45)
ax.set_ylim(bottom=0)
ax.spines[['top', 'right']].set_visible(False)
fig.savefig(out / 'option_1.png', dpi=180, bbox_inches='tight')
plt.close(fig)

fig, ax = plt.subplots(figsize=(10, 5.8), constrained_layout=True)
ax.plot(df.year, df.road_rage_share_pct, marker='o', linewidth=2.5, color='#315f9b')
ax.set_title('Road-rage factor’s share of reported NYC crashes', loc='left', fontsize=15, weight='bold', pad=16)
ax.text(0, 1.02, 'Crashes with factor in any of five vehicle-factor fields ÷ all reported crashes | Complete years, 2013–2025', transform=ax.transAxes, fontsize=9.5, color='#4b5563')
ax.set_xlabel('Crash year')
ax.set_ylabel('Share of all reported crashes (%)')
ax.set_xticks(df.year)
ax.tick_params(axis='x', rotation=45)
ax.set_ylim(bottom=0)
ax.spines[['top', 'right']].set_visible(False)
fig.savefig(out / 'option_2.png', dpi=180, bbox_inches='tight')
plt.close(fig)
print(df.to_string(index=False))
PY
# bash
python3 - <<'PY'
import duckdb, json
from pathlib import Path
out=Path('./out')
q="""
WITH yearly AS (
 SELECT year(crash_date) AS year, count(*) AS all_reported_crashes,
 count(*) FILTER (WHERE contributing_factor_vehicle_1 = 'Aggressive Driving/Road Rage'
 OR contributing_factor_vehicle_2 = 'Aggressive Driving/Road Rage'
 OR contributing_factor_vehicle_3 = 'Aggressive Driving/Road Rage'
 OR contributing_factor_vehicle_4 = 'Aggressive Driving/Road Rage'
 OR contributing_factor_vehicle_5 = 'Aggressive Driving/Road Rage') AS road_rage_tagged_crashes
 FROM read_parquet(?) GROUP BY year
)
SELECT year, all_reported_crashes, road_rage_tagged_crashes,
 100.0 * road_rage_tagged_crashes / all_reported_crashes AS road_rage_share_pct
FROM yearly WHERE year BETWEEN 2013 AND 2025 ORDER BY year
"""
df=duckdb.connect().execute(q,['./data/crashes.parquet']).df()
df[['year','road_rage_tagged_crashes']].to_csv(out/'values_1.csv',index=False)
df[['year','all_reported_crashes','road_rage_tagged_crashes','road_rage_share_pct']].to_csv(out/'values_2.csv',index=False,float_format='%.6f')
options={"options":[
 {"id":1,"metric":"Annual number of reported crashes with 'Aggressive Driving/Road Rage' in any vehicle-factor field","denominator":"None; absolute crash count","grouping":"Crash year (complete years 2013–2025)","chart_type":"Line chart","reason":"An absolute count directly shows the yearly volume of crashes explicitly tagged with road rage.","probability":0.4,"answer":"Road-rage-tagged crashes rose from 629 in 2013 to 763 in 2025, but peaked at 1,166 in 2016, so the count series does not show a sustained rise.","interpretation":"This framing answers whether the annual number of crashes explicitly tagged with this factor is rising: it was 629 in 2013 and 763 in 2025, after peaking at 1,166 in 2016. Counts avoid relying on the total-crash denominator, but they do not adjust for how much people drove or how completely crashes and factors were reported, so they cannot establish whether road-rage risk on NYC streets increased."},
 {"id":2,"metric":"Share of all reported crashes tagged with 'Aggressive Driving/Road Rage' in any vehicle-factor field","denominator":"All police-reported crashes recorded in the same calendar year","grouping":"Crash year (complete years 2013–2025)","chart_type":"Line chart","reason":"A yearly share compares the road-rage tag's prevalence within the crash records while accounting for changes in the number of records.","probability":0.6,"answer":"The road-rage-tagged share rose from 0.31% of reported crashes in 2013 to 0.89% in 2025, after peaking at 1.03% in 2024.","interpretation":"This framing answers whether road-rage-tagged crashes became a larger portion of all crashes in the file: the share increased from 0.31% in 2013 to 0.89% in 2025, with a 1.03% peak in 2024. It is a defensible within-file comparison across years, but it does not adjust for traffic exposure or changes in crash/factor reporting, so it cannot show road-rage risk per trip or mile."}
]}
(out/'options.json').write_text(json.dumps(options,indent=2,ensure_ascii=False)+'\n')
print('Saved values_1.csv, values_2.csv, and options.json')
PY
# bash
python3 -c 'import json; d=json.load(open("./out/options.json")); assert [x["id"] for x in d["options"]]==[1,2]; assert abs(sum(x["probability"] for x in d["options"])-1)<1e-9; print("JSON valid; probabilities sum to",sum(x["probability"] for x in d["options"]))'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Aggressive Driving/Road Rage' (one code that covers aggressive driving as well as road rage) is described as a contributing factor recorded by police on the crash report, not as a measure of how often road rage happens.
- tr_TR06: If road-rage-related counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR15: Claims that deaths in crashes citing road rage changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (0–7 per year, 2013–2025).
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.