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

QUESTION ASKED: Is distracted driving getting worse in New York City?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual percentage of crashes with at least one usable contributing-factor value that have Driver Inattention/Distraction recorded in any of the five fields, counting each crash once.
denominator: Crash rows in the complete calendar year with at least one factor value other than NULL, blank, unknown/Unspecified, or impossible codes 1 and 80.
grouping: Calendar year of crash_date, complete years 2013-2025.
chart_type: line chart
probability: 0.3
WRITTEN ANSWER:
Among crashes with at least one usable factor, the recorded-distraction share increased from 28.01% in 2013 to 35.52% in 2025, with a 36.50% peak in 2020; the changing reporting completeness limits that comparison. For complete years 2013-2025, this is the share of crashes with at least one usable factor (not NULL, blank, unknown/Unspecified, or impossible codes 1 and 80) that have the exact Driver Inattention/Distraction label in any of five fields after trimming whitespace and ignoring case, counting each crash once; the share was 28.01% in 2013 and 35.52% in 2025, peaking at 36.50% in 2020. This conditional share is defensible for asking how often the factor appears among reports where some contributing factor was usable, but it leaves out crashes with no usable factor and cannot show actual distracted-driving prevalence. It excludes 119,377 of 203,742 rows (58.59%) in 2013 and 64,348 of 229,833 (28.00%) in 2016 for having no usable factor; partial 2012 (100,545 rows) and 2026 (36,424 rows) are also excluded, and the usable-factor denominator fell by 78,751 from 161,641 in 2019 to 82,890 in 2020, so changes across those years can reflect denominator size/composition rather than outcome. The missing/unknown/impossible share in contributing_factor_vehicle_1 fell from 45.04% in 2015 to 28.00% in 2016, while fields 2-5 were 86.50%, 99.50%, 99.90%, and 99.97% missing overall; the resulting changes in which rows qualify mean the apparent trend can partly reflect factor recording rather than a change in distraction.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,distraction_crashes,usable_factor_crash_rows,measure_percent
2013,23634,84365,28.013986842885082
2014,26523,97020,27.337662337662337
2015,34267,119661,28.636732101520128
2016,52178,165485,31.530350182796024
2017,57357,180750,31.732780082987553
2018,60304,180873,33.34052069684254
2019,58241,161641,36.03108122320451
2020,30255,82890,36.50018096272168
2021,27889,82169,33.94102398714844
2022,27184,78428,34.66109042688836
2023,25618,72915,35.13406020709045
2024,23674,67995,34.81726597543937
2025,22353,62927,35.522112924499815

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python -c 'import duckdb; con=duckdb.connect(); p="data/crashes.parquet"; print(con.execute("SELECT MIN(crash_date), MAX(crash_date), COUNT(*) FROM read_parquet(?)", [p]).fetchone()); print(con.execute("SELECT EXTRACT(year FROM crash_date)::INT y, MIN(crash_date), MAX(crash_date), COUNT(*) n FROM read_parquet(?) GROUP BY 1 ORDER BY 1", [p]).fetchall())'
# bash
python -c 'import duckdb; con=duckdb.connect(); cols=", ".join(f"contributing_factor_vehicle_{i}" for i in range(1,6)); q=f"SELECT x, COUNT(*) FROM read_parquet(?) t, UNNEST([{cols}]) AS u(x) WHERE EXTRACT(year FROM crash_date) BETWEEN 2013 AND 2025 GROUP BY 1 ORDER BY 2 DESC"; print(con.execute(q,["data/crashes.parquet"]).fetchall())'
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/analyze.py
# bash
python -c 'import csv,json,pathlib; out=pathlib.Path("out"); opts=json.loads((out/"options.json").read_text()); assert abs(sum(x["probability"] for x in opts["options"])-1)<1e-9; plans=[json.loads((out/f"plan_{i}.json").read_text()) for i in (1,2,3)]; assert all("final_plan" in p and p["final_plan"]["years"]=="2013-2025" for p in plans); [(json.loads((out/f"plan_{i}.json").read_text()), list(csv.DictReader((out/f"values_{i}.csv").open()))) for i in (1,2,3)]; assert sum(int(r["distraction_crashes"]) for r in csv.DictReader((out/"values_1.csv").open()))==469477; print("JSON valid; 3 plans, check files, value files, and charts present; probability sum = 1.0; annual crash counts sum to 469,477")'
# bash
python -c 'import csv,json,pathlib; p=pathlib.Path("out");
for i in (1,2,3):
 facts={r["fact"]:r["value"] for r in csv.DictReader((p/f"check_{i}.csv").open())}; vals=list(csv.DictReader((p/f"values_{i}.csv").open())); assert all(len(r)==2 for r in csv.DictReader((p/f"check_{i}.csv").open()));
 for r in vals:
  y=r["year"]; assert int(r["distraction_crashes"])==int(facts[f"option_{i}_crashes_with_target_factor_{y}"]);
  if i in (1,2): assert int(r["all_crash_rows"])==int(facts[f"crash_rows_{y}"]);
  else: assert int(r["usable_factor_crash_rows"])==int(facts[f"option_3_population_rows_{y}"]);
 assert (p/f"option_{i}.png").stat().st_size>0
print("All annual numerators and denominators match their data-check rows; charts are nonempty")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Driver Inattention/Distraction' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers are distracted.
- tr_TR06: If distraction-related counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.