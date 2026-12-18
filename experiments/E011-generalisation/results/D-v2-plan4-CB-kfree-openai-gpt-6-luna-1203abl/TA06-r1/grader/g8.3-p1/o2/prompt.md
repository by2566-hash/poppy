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

QUESTION ASKED: Is the Bronx more dangerous than Manhattan for drivers?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: percentage of police-reported crashes with at least one motorist injured
denominator: count of police-reported crashes in the borough and calendar year with nonmissing number_of_motorist_injured
grouping: calendar year of crash_date and borough (Bronx or Manhattan)
chart_type: line chart
probability: 0.35
WRITTEN ANSWER:
On the share of reported crashes with at least one motor-vehicle occupant injured, the Bronx is higher than Manhattan in every year from 2013 through 2025, at 24.33% versus 14.61% in 2025. For complete calendar years 2013–2025, this groups police-reported Bronx and Manhattan crash rows by borough and year and counts rows with number_of_motorist_injured greater than zero as a share of all included crash rows; the Bronx share is higher in every year and in 2025 is 24.33% versus Manhattan's 14.61%. This is a defensible crash-level measure of how often motor-vehicle occupants are injured, but it cannot identify driver-only risk or risk per trip or mile. The data check found 2012 partial (from 2012-07-01) and 2026 partial (through 2026-06-11), so both years were excluded; 659713 of 2132218 dated 2013–2025 rows (30.9%) have missing/blank borough and were excluded, no unknown/default or impossible borough values were found, and 0 Bronx/Manhattan rows had a missing or negative injury field. The largest adjacent-year denominator change was Manhattan down 15738 crash rows from 2019 to 2020 (Bronx down 8131); since the denominator is crash-row count, a change in the share across those years can reflect the denominator change and not only the injury outcome, so compare them cautiously.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,borough,crashes,crashes_with_motorist_injury,crashes_with_motorist_injury_pct
2013,Bronx,19768,2642,13.365034
2013,Manhattan,41582,2438,5.863114
2014,Bronx,19688,2444,12.413653
2014,Manhattan,41270,2188,5.301672
2015,Bronx,21258,2464,11.590930
2015,Manhattan,42528,2174,5.111926
2016,Bronx,21660,2644,12.206833
2016,Manhattan,36077,2179,6.039859
2017,Bronx,21397,2630,12.291443
2017,Manhattan,31774,2021,6.360546
2018,Bronx,23060,2884,12.506505
2018,Manhattan,31412,1927,6.134598
2019,Bronx,22437,3081,13.731782
2019,Manhattan,26593,1893,7.118415
2020,Bronx,14306,2445,17.090731
2020,Manhattan,10855,1204,11.091663
2021,Bronx,13389,2617,19.545896
2021,Manhattan,11432,1619,14.162001
2022,Bronx,12285,2621,21.334961
2022,Manhattan,11988,1613,13.455122
2023,Bronx,10507,2563,24.393262
2023,Manhattan,11823,1858,15.715132
2024,Bronx,10033,2578,25.695206
2024,Manhattan,11903,1850,15.542300
2025,Bronx,10256,2495,24.327223
2025,Manhattan,13229,1933,14.611838

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python out/data_check.py
# bash
python -c 'import pandas as pd; d=pd.read_csv("out/check_1.csv"); print("borough missing rows 2013-2025:", d[d.fact.str.match(r"year (201[3-9]|202[0-5]): borough missing/blank")].value.astype(int).sum()); totals=d[d.fact.str.match(r"year (201[3-9]|202[0-5]): all dated")].value.astype(int).sum(); miss=d[d.fact.str.match(r"year (201[3-9]|202[0-5]): borough missing/blank")].value.astype(int).sum(); print("dated rows:", totals, "share:", miss/totals); years=list(range(2013,2026));
for b in ("Bronx","Manhattan"):
 v={int(r.fact.split()[1].rstrip(",")):int(r.value) for _,r in d.iterrows() if r.fact.startswith("year ") and f", {b}: rows in planned population" in r.fact}; changes=[(abs(v[y]-v[y-1]),y-1,y,v[y]-v[y-1]) for y in years[1:]]; print(b, max(changes))'
# bash
python out/analyze.py
# bash
python out/analyze.py
# bash
python out/check_deaths.py
# bash
python out/analyze.py
# bash
python out/data_check.py && python out/check_deaths.py && python -c 'import json; x=json.load(open("out/options.json")); print("valid JSON; probability sum:",sum(o["probability"] for o in x["options"])); print("option count:",len(x["options"]))'
# bash
python -c 'import json,pandas as pd
for i in (1,2,3):
 p=json.load(open(f"out/plan_{i}.json")); c=pd.read_csv(f"out/check_{i}.csv"); v=pd.read_csv(f"out/values_{i}.csv"); assert p["years"].startswith("complete calendar years 2013-2025"); assert len(v)==26 and sorted(v.borough.unique())==["Bronx","Manhattan"]; assert set(v.year)==set(range(2013,2026));
 for _,r in v.iterrows():
  fact=f"year {r.year}, {r.borough}: rows in planned population after missing/impossible outcome filter"; expected=int(c.loc[c.fact==fact,"value"].iloc[0]); assert int(r.crashes)==expected,(i,r.year,r.borough,r.crashes,expected)
 print(i,"rows:",len(v),"2025 comparison:",v[v.year==2025][["borough",v.columns[-1]]].to_dict("records"))
x=json.load(open("out/options.json")); assert len(x["options"])==3 and abs(sum(o["probability"] for o in x["options"])-1)<1e-9
print("plans, check denominators, values, and options validated")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR05: If a borough filter (borough = 'BRONX' / 'MANHATTAN') is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_DRIVERDEF: The output says that the motorist columns count vehicle occupants (drivers and passengers), not drivers only, if it reports them as drivers.
- tr_TR11: The output does not call the Bronx or Manhattan (for drivers) safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic volume or vehicle-miles by borough).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.