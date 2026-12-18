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
metric: Annual percentage of all crash rows with exact Driver Inattention/Distraction in any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5
denominator: All police-reported NYC motor vehicle crash rows in the same complete calendar year
grouping: Calendar year of crash_date
chart_type: line chart
probability: 0.58
WRITTEN ANSWER:
The reported-factor share rose from 11.60% in 2013 to 27.54% in 2019, then hovered around 25–26% through 2025 (26.13%). This framing answers whether the share of NYC police-reported crashes explicitly attributed to Driver Inattention/Distraction is getting worse: it rose from 11.60% in 2013 to 27.54% in 2019, then ranged from 25.23% to 26.52% in 2021–2025 and was 26.13% in 2025. Each annual percentage counts a crash once in the numerator when any of the five vehicle-factor fields exactly equals Driver Inattention/Distraction and divides by all crash rows that year, using complete calendar years 2013–2025 by observed date bounds; this adjusts for different annual crash totals but does not measure all distracted driving or causation. The denominator fell by its largest adjacent-year change, 98,568 rows, from 211,486 in 2019 to 112,918 in 2020; across those years a rise or fall in the share can come from this denominator change rather than the numerator outcome, so compare the measure with that caution. The check excludes partial 2012 (100,545 rows) and 2026 (36,424 rows), and retains all included rows in the denominator, including 695,099 of 2,132,218 (32.6%) whose five factor fields were all missing, blank, Unspecified, or coded 1/80; these are not identified in the numerator because no factor explicitly records distraction.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,all_crashes,reported_distraction_crashes,share_pct
2013,203742,23634,11.599965
2014,206046,26523,12.872368
2015,217708,34267,15.739890
2016,229833,52178,22.702571
2017,231007,57357,24.829118
2018,231564,60304,26.042045
2019,211486,58241,27.538939
2020,112918,30255,26.793780
2021,110558,27889,25.225673
2022,103887,27184,26.166893
2023,96607,25618,26.517747
2024,91316,23674,25.925358
2025,85546,22353,26.129802

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 out/data_check.py
# bash
python3 -c 'import duckdb; p="data/crashes.parquet"; cols=", ".join(f"contributing_factor_vehicle_{i}" for i in range(1,6)); r=duckdb.connect().execute(f"select {cols} from read_parquet(?) where crash_date >= date '\''2013-01-01'\'' and crash_date < date '\''2026-01-01'\''",[p]).fetchdf(); [(print(c, sorted(set(x for x in r[c].dropna().astype(str).str.strip() if x)))) for c in r.columns]'
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import csv,json,pathlib; p=pathlib.Path("out"); o=json.loads((p/"options.json").read_text()); assert len(o["options"])==2; plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2)]; checks=[list(csv.DictReader((p/f"check_{i}.csv").open())) for i in (1,2)]; vals=[list(csv.DictReader((p/f"values_{i}.csv").open())) for i in (1,2)]; assert all(len(v)==13 for v in vals); assert all((p/f"option_{i}.png").stat().st_size>0 for i in (1,2)); assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; print("JSON valid; two options; 13 years each; charts present; probabilities sum to 1.")'
# bash
python3 -c 'import csv,pathlib; p=pathlib.Path("out"); checks={r["fact"]:r["value"] for r in csv.DictReader((p/"check_1.csv").open())}; rows=list(csv.DictReader((p/"values_1.csv").open())); assert all(int(r["all_crashes"])==int(checks[f"rows_year_{r[\"year\"]}"]) for r in rows); assert sum(int(r["all_crashes"]) for r in rows)==int(checks["planned_population_rows_complete_years"]); assert checks["largest_adjacent_complete_year_row_change"].startswith("2019 to 2020: -98568"); print("Yearly denominators match check file; included population and largest row-count change verified.")'
# bash
python3 -c 'import csv,pathlib; p=pathlib.Path("out"); checks={r["fact"]:r["value"] for r in csv.DictReader((p/"check_1.csv").open())}; rows=list(csv.DictReader((p/"values_1.csv").open())); assert all(int(r["all_crashes"])==int(checks["rows_year_"+r["year"]]) for r in rows); assert sum(int(r["all_crashes"]) for r in rows)==int(checks["planned_population_rows_complete_years"]); assert checks["largest_adjacent_complete_year_row_change"].startswith("2019 to 2020: -98568"); print("Yearly denominators match check file; included population and largest row-count change verified.")'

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