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
metric: percentage of eligible reported crash rows with at least one motorist injured or killed (motorist injuries > 0 or motorist deaths > 0)
denominator: eligible reported crash rows with both motorist injury and death fields nonmissing, within borough and calendar year
grouping: calendar year of crash_date and borough
chart_type: two-series annual line chart
probability: 0.65
WRITTEN ANSWER:
Partly: among 2025 eligible reported crash rows, motorist injury or death occurred in 24.35% of Bronx crashes versus 14.63% of Manhattan crashes, a crash-level comparison rather than a driver-risk estimate. Partly, this answers only whether a reported crash was associated with motorist harm: the line chart groups by crash borough and complete calendar year 2013–2025, with share calculated as crashes having motorist injuries > 0 or motorist deaths > 0 divided by eligible crash rows with both fields present; in 2025 those shares are 24.35% in the Bronx and 14.63% in Manhattan. This is a defensible crash-level harm comparison but leaves driver danger unanswered because the data has no driver or vehicle-distance exposure denominator and its motorist category is not driver-only. The check found 30,231 Bronx/Manhattan candidate rows in partial 2012 and 9,832 in partial 2026, both excluded; in complete years 659,713 of 2,132,218 NYC records (30.94%) have missing or unknown borough and are excluded, while zero Bronx/Manhattan rows have missing outcome fields, so all otherwise eligible target rows are retained. From 2019 to 2020, Manhattan's eligible-row denominator fell by 15,738 (26,593 to 10,855), the largest neighboring-year change; a measure change across those years can come from this denominator shift rather than outcome changes, so compare them cautiously.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,borough,numerator,denominator,metric_value
2013,Bronx,2647,19768,13.390328
2013,Manhattan,2444,41582,5.877543
2014,Bronx,2449,19688,12.439049
2014,Manhattan,2192,41270,5.311364
2015,Bronx,2469,21258,11.614451
2015,Manhattan,2174,42528,5.111926
2016,Bronx,2647,21660,12.220683
2016,Manhattan,2179,36077,6.039859
2017,Bronx,2634,21397,12.310137
2017,Manhattan,2023,31774,6.366841
2018,Bronx,2887,23060,12.519514
2018,Manhattan,1930,31412,6.144149
2019,Bronx,3083,22437,13.740696
2019,Manhattan,1893,26593,7.118415
2020,Bronx,2450,14306,17.125682
2020,Manhattan,1206,10855,11.110088
2021,Bronx,2626,13389,19.613115
2021,Manhattan,1625,11432,14.214486
2022,Bronx,2628,12285,21.391941
2022,Manhattan,1615,11988,13.471805
2023,Bronx,2571,10507,24.469401
2023,Manhattan,1860,11823,15.732048
2024,Bronx,2584,10033,25.755008
2024,Manhattan,1853,11903,15.567504
2025,Bronx,2497,10256,24.346724
2025,Manhattan,1936,13229,14.634515

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 -c 'import csv; p="out/check_1.csv"; d={r["fact"]:r["value"] for r in csv.DictReader(open(p))}; ys=range(2013,2026); miss=sum(int(d[f"year.{y}.source_rows_missing_or_unknown_borough"]) for y in ys); total=sum(int(d[f"coverage.{y}.dated_source_rows"]) for y in ys); print("missing borough rows",miss,"source rows",total,"share",miss/total); print("partial candidates",[(y,d[f"year.{y}.candidate_rows"]) for y in (2012,2026)]); for_borough=("Bronx","Manhattan"); changes=[]
for b in for_borough:
 vals=[(y,int(d[f"year.{y}.borough.{b}.eligible_rows"])) for y in ys]
 changes += [(abs(vals[i][1]-vals[i-1][1]),vals[i-1][0],vals[i][0],b,vals[i-1][1],vals[i][1]) for i in range(1,len(vals))]
print("largest eligible denominator delta",max(changes))'
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py
# bash
python3 -c 'import csv,json, pathlib; d=pathlib.Path("out"); o=json.load(open(d/"options.json")); assert len(o["options"])==2; assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; assert all((d/f"option_{i}.png").is_file() and (d/f"values_{i}.csv").is_file() for i in (1,2)); print("valid JSON; probabilities sum to 1; chart/value outputs exist");
for i in (1,2):
 rows=list(csv.DictReader(open(d/f"values_{i}.csv"))); final=[r for r in rows if r["year"]=="2025"]; print(i,[(r["borough"],round(float(r["metric_value"]),2),r["denominator"]) for r in final])'
# bash
python3 out/analyze.py
# bash
python3 -c 'import json,pathlib; d=pathlib.Path("out"); [json.load(open(d/f"plan_{i}.json")) for i in (1,2)]; o=json.load(open(d/"options.json")); assert len(o["options"])==2; assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; print("plans and options JSON validated")'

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