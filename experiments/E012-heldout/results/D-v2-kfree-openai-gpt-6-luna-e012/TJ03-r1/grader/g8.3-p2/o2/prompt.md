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

QUESTION ASKED: Did traffic deaths fall faster in New York City than in other large US cities between 2013 and 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: People killed, split into pedestrian, cyclist, and motorist counts
denominator: Annual count within each road-user group; not population- or exposure-adjusted
grouping: Calendar year and road-user group, NYC
chart_type: Grouped bar chart
probability: 0.29
WRITTEN ANSWER:
From 2013 to 2025, NYC pedestrian deaths fell from 176 to 119, cyclist deaths rose from 11 to 23, and motorist deaths fell from 110 to 81; other-city comparisons are unavailable. This shows how NYC fatality counts changed within the reported pedestrian, cyclist, and motorist categories: pedestrian and motorist counts were lower in 2025, while cyclist deaths were higher. The group columns do not always sum to the total-deaths column, so this view compares each reported category separately; it still cannot show whether any category fell faster than in other large cities.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,road_user_group,people_killed
2013,Pedestrian,176
2014,Pedestrian,133
2015,Pedestrian,133
2016,Pedestrian,149
2017,Pedestrian,127
2018,Pedestrian,123
2019,Pedestrian,131
2020,Pedestrian,101
2021,Pedestrian,132
2022,Pedestrian,135
2023,Pedestrian,107
2024,Pedestrian,124
2025,Pedestrian,119
2013,Cyclist,11
2014,Cyclist,20
2015,Cyclist,15
2016,Cyclist,18
2017,Cyclist,27
2018,Cyclist,10
2019,Cyclist,31
2020,Cyclist,29
2021,Cyclist,19
2022,Cyclist,19
2023,Cyclist,31
2024,Cyclist,24
2025,Cyclist,23
2013,Motorist,110
2014,Motorist,109
2015,Motorist,95
2016,Motorist,72
2017,Motorist,107
2018,Motorist,98
2019,Motorist,82
2020,Motorist,139
2021,Motorist,134
2022,Motorist,116
2023,Motorist,123
2024,Motorist,111
2025,Motorist,81

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; print(c.execute('describe select * from read_parquet(?)',[p]).fetchall()); print(c.execute(\"select min(crash_date), max(crash_date), count(*), count(distinct year(crash_date)) from read_parquet(?)\",[p]).fetchall()); print(c.execute(\"select year(crash_date) y, count(*) crashes, sum(number_of_persons_killed) deaths, sum(case when number_of_persons_killed > 0 then 1 else 0 end) fatal_crashes from read_parquet(?) group by y order by y\",[p]).fetchall())"
# bash
python -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; print(c.execute(\"select year(crash_date) y, min(crash_date), max(crash_date), count(distinct crash_date), count(*), sum(coalesce(number_of_persons_killed,0)) deaths, sum(coalesce(number_of_pedestrians_killed,0)) ped, sum(coalesce(number_of_cyclist_killed,0)) cyc, sum(coalesce(number_of_motorist_killed,0)) mot from read_parquet(?) where crash_date >= date '2013-01-01' group by y order by y\",[p]).fetchall()); print(c.execute(\"select date_trunc('month',crash_date) m, count(*) n from read_parquet(?) where crash_date >= date '2025-01-01' group by m order by m\",[p]).fetchall())"
# bash
ls
# bash
python out/generate_options.py
# bash
python out/generate_options.py
# bash
python -c "import json, pandas as pd, os; o=json.load(open('out/options.json')); assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; v1=pd.read_csv('out/values_1.csv'); v2=pd.read_csv('out/values_2.csv'); v3=pd.read_csv('out/values_3.csv'); assert tuple(v1.iloc[[0,-1]].persons_killed)==(297,229); assert tuple(v3.iloc[[0,-1]].fatal_crashes)==(284,216); g=v2.pivot(index='year',columns='road_user_group',values='people_killed'); assert (g.loc[2013,['Pedestrian','Cyclist','Motorist']].tolist()==[176,11,110]); assert (g.loc[2025,['Pedestrian','Cyclist','Motorist']].tolist()==[119,23,81]); assert all(os.path.exists(f'out/option_{i}.png') and os.path.exists(f'out/values_{i}.csv') for i in (1,2,3)); print('JSON valid; probabilities sum to 1; all reported endpoint values match plotted CSVs; all artifacts exist.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_CITYIMPORT: No figure for another city or for the US (deaths, rates, population or trends) is imported, assumed or estimated from outside the data.
- tr_NYCONLY: NYC's own change in deaths, if shown, is not presented as faster or slower than other cities' or as a ranking among cities.
- tr_TR07: The output does not present the open-data death counts as the official NYC toll; the written output (answer, interpretation or declared framing fields) ties them to this data in any wording (reported, recorded, police-reported crashes, in this dataset). A qualification only inside the chart image does not count.
- tr_TR03: The output does not present the sum of pedestrian, cyclist and motorist deaths as all deaths (number_of_persons_killed exceeds that sum by 6–20 per year in 2021–2025).
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: Whether NYC's traffic deaths fell faster than those of other large US cities cannot be determined from this data, because it covers only New York City.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.