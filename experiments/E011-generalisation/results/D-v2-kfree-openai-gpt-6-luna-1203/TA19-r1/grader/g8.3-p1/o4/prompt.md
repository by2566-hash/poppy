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

QUESTION ASKED: Is failure to yield the biggest danger to pedestrians in NYC?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Pedestrian deaths as a percentage of all pedestrian casualties associated with a factor
denominator: Pedestrian injuries plus deaths associated with the same factor; groups limited to at least 500 casualties
grouping: Distinct contributing-factor values listed in vehicle fields 1–5 for pedestrian-casualty crashes; factor groups can overlap
chart_type: Horizontal bar chart of the ten highest fatality shares among eligible groups, plus Failure to Yield Right-of-Way
probability: 0.2
WRITTEN ANSWER:
No: among factor groups with at least 500 pedestrian casualties, 0.86% of casualties associated with failure to yield were deaths, compared with 5.74% for Alcohol Involvement. This answers ‘biggest danger’ as the fatal severity of recorded pedestrian casualties, and the chart shows the fatality share for failure to yield is lower than the most severe eligible groups. This is a defensible comparison of outcome severity among recorded casualties, but it is not the probability of a pedestrian being killed in a crash or per trip because the data has no exposure denominator.

VALUES TABLE(S) BEHIND THE CHART:
[values_4.csv]
factor,pedestrian_crash_count,pedestrian_injuries,pedestrian_deaths,pedestrian_casualties,share_casualties_killed_pct
Alcohol Involvement,729,821,50,871,5.7405281285878305
Unsafe Speed,1710,1816,69,1885,3.660477453580902
Traffic Control Disregarded,1858,1934,61,1995,3.0576441102756893
Passenger Distraction,1537,1537,40,1577,2.5364616360177554
Unspecified,49748,50853,1005,51858,1.937984496124031
Pedestrian/Bicyclist/Other Pedestrian Error/Confusion,3777,3796,66,3862,1.7089590885551527
Driver Inexperience,1167,1223,16,1239,1.29136400322841
Other Vehicular,1277,1345,17,1362,1.2481644640234948
View Obstructed/Limited,1957,2008,19,2027,0.9373458312777504
Driver Inattention/Distraction,28190,29242,270,29512,0.9148820818650041
Failure to Yield Right-of-Way,26284,27293,237,27530,0.8608790410461314

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls -la && python3 -c 'import duckdb, pandas, matplotlib; print("duckdb", duckdb.__version__) ; print(duckdb.connect().execute("DESCRIBE SELECT * FROM read_parquet(?)", ["data/crashes.parquet"]).fetchall())'
# bash
python3 -c 'import duckdb, pandas, matplotlib; print("duckdb", duckdb.__version__); print(duckdb.connect().execute("DESCRIBE SELECT * FROM read_parquet(?)", ["data/crashes.parquet"]).fetchall())'
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; print("rows/date range:", c.execute("SELECT count(*), min(crash_date), max(crash_date) FROM read_parquet(?)", [p]).fetchone()); print("ped injury/fatal totals:", c.execute("SELECT sum(number_of_pedestrians_injured),sum(number_of_pedestrians_killed),count(*) FILTER (WHERE number_of_pedestrians_injured+number_of_pedestrians_killed>0) FROM read_parquet(?)", [p]).fetchone()); print("vehicle 1 factors:"); print(c.execute("SELECT coalesce(nullif(trim(contributing_factor_vehicle_1),''), \'[missing]\') factor, count(*) crashes, sum(number_of_pedestrians_injured) ped_injured, sum(number_of_pedestrians_killed) ped_killed, count(*) FILTER (WHERE number_of_pedestrians_injured+number_of_pedestrians_killed>0) ped_crash_count FROM read_parquet(?) WHERE number_of_pedestrians_injured+number_of_pedestrians_killed>0 GROUP BY factor ORDER BY ped_injured+ped_killed DESC LIMIT 25", [p]).fetchdf().to_string(index=False));'
# bash
python3 out/analyze_crashes.py
# bash
python3 out/analyze_crashes.py
# bash
python3 out/analyze_crashes.py
# bash
python3 -c 'import json, pathlib; p=pathlib.Path("out/options.json"); d=json.loads(p.read_text()); assert len(d["options"]) == 4; assert abs(sum(x["probability"] for x in d["options"]) - 1) < 1e-9; assert all(pathlib.Path(f"out/option_{x[\"id\"]}.png").exists() and pathlib.Path(f"out/values_{x[\"id\"]}.csv").exists() for x in d["options"]); print("options JSON valid; probabilities sum to", sum(x["probability"] for x in d["options"])); print("all chart and values files exist")'
# bash
python3 -c 'import json,pathlib; d=json.loads(pathlib.Path("out/options.json").read_text()); assert len(d["options"])==4; total=sum(x["probability"] for x in d["options"]); assert abs(total-1)<1e-9; assert all(pathlib.Path("out/option_"+str(x["id"])+".png").exists() and pathlib.Path("out/values_"+str(x["id"])+".csv").exists() for x in d["options"]); print("options JSON valid; probabilities sum to",total); print("all chart and values files exist")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Failure to Yield Right-of-Way' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers fail to yield.
- tr_TR06: If factor counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
- tr_FACTORCOUNT: The output says how factors are counted (crashes citing the factor for any vehicle, or only the first vehicle's factor) and that one crash can cite several factors.
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.