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

QUESTION ASKED: Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual share of crash rows with 'Unsafe Speed' in at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5 (trimmed, case-insensitive exact match).
denominator: All police-reported crash rows in the same full calendar year, including rows with no explicit 'Unsafe Speed' factor; numerator is unique crash rows with at least one matching slot.
grouping: Calendar year derived from crash_date.
chart_type: Line chart
probability: 0.5
WRITTEN ANSWER:
The share listing Unsafe Speed increased from 0.11% in 2013 to 3.89% in 2025, peaking at 4.49% in 2023. This share answers whether crashes explicitly listing speeding became more common among NYC reported crashes: the numerator counts each row once when any of the five contributing-factor fields, trimmed and compared case-insensitively, exactly says 'Unsafe Speed', the denominator is all police-reported crash rows in the same year, and values are grouped by calendar year from crash_date for full years 2013-2025. It is defensible because it adjusts for annual crash-row volume; the share increased from 0.11% (2013) to 3.89% (2025), with a 4.49% peak in 2023, but it does not measure speeding exposure or establish causality. The denominator's largest neighboring-year change was a fall of 98,568 rows, from 211,486 in 2019 to 112,918 in 2020; across those years a rising share can result from the shrinking denominator as well as numerator changes, so the comparison needs that caution. The check keeps rows with unavailable factor slots in the denominator (factor 1 had 7,966 missing/unknown and 687,036 'Unspecified'; factor 2-5 missing/unknown counts ranged from 349,166 to 2,122,441, with 'Unspecified' also frequent), which can suppress the numerator; it excludes 36,424 partial-2026 rows (Jan 1-Jun 11), includes all 2,132,218 rows from full years 2013-2025, and found 0 missing crash dates.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,unsafe_speed_share,unsafe_speed_share_percent,unsafe_speed_crashes,total_crashes
2013,0.0010601643254704478,0.10601643254704478,216,203742
2014,0.0014171592751133241,0.1417159275113324,292,206046
2015,0.0015525382622595403,0.15525382622595402,338,217708
2016,0.016546797022185675,1.6546797022185675,3803,229833
2017,0.018631470042033357,1.8631470042033356,4304,231007
2018,0.016846314625762207,1.6846314625762207,3901,231564
2019,0.016511731272992065,1.6511731272992065,3492,211486
2020,0.03266972493313732,3.266972493313732,3689,112918
2021,0.040268456375838924,4.026845637583892,4452,110558
2022,0.039273441335297005,3.9273441335297004,4080,103887
2023,0.04485182233171509,4.48518223317151,4333,96607
2024,0.04296070787156687,4.296070787156687,3923,91316
2025,0.03887966707969981,3.887966707969981,3326,85546


CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 -c 'import duckdb; print(duckdb.sql("DESCRIBE SELECT * FROM read_parquet(\"data/crashes.parquet\")").df().to_string(index=False)); print(duckdb.sql("SELECT year(crash_date) AS year, count(*) AS rows FROM read_parquet(\"data/crashes.parquet\") WHERE crash_date >= DATE \"2013-01-01\" GROUP BY 1 ORDER BY 1").df().to_string(index=False))'
# bash
python3 -c 'import duckdb; d=duckdb.connect(); p="read_parquet(\"data/crashes.parquet\")"; print(d.sql(f"SELECT year(crash_date) AS year, count(*) AS rows, min(crash_date) AS first_date, max(crash_date) AS last_date FROM {p} WHERE crash_date >= DATE '\''2013-01-01'\'' GROUP BY 1 ORDER BY 1").df().to_string(index=False)); print(d.sql(f"SELECT contributing_factor_vehicle_1, count(*) AS n FROM {p} WHERE crash_date >= DATE '\''2013-01-01'\'' GROUP BY 1 ORDER BY n DESC LIMIT 25").df().to_string(index=False))'
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py
# bash
python3 -c 'import json; from pathlib import Path; p=Path("out/options.json"); data=json.loads(p.read_text()); print(len(data["options"]), [x["id"] for x in data["options"]]); print("options sum", sum(x["probability"] for x in data["options"])); print("files", all(Path(f"out/{name}").is_file() for name in ["plan_1.json","plan_2.json","check_1.csv","check_2.csv","values_1.csv","values_2.csv","option_1.png","option_2.png"]))'
# bash
python3 -c 'import json, csv; from pathlib import Path; out=Path("out"); plans=[json.loads((out/f"plan_{i}.json").read_text()) for i in (1,2)]; opts=json.loads((out/"options.json").read_text()); assert len(opts["options"])==2 and abs(sum(o["probability"] for o in opts["options"])-1)<1e-9; assert all("final_plan" in p and "limitations" in p["final_plan"] for p in plans); assert all(len(list(csv.DictReader((out/f"values_{i}.csv").open())))==13 for i in (1,2)); assert all((out/f"option_{i}.png").stat().st_size>0 for i in (1,2)); print("Validated plan/options JSON, 13 annual value rows per chart, and both chart files.")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Unsafe Speed' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers speed.
- tr_TR06: If speed-related counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.