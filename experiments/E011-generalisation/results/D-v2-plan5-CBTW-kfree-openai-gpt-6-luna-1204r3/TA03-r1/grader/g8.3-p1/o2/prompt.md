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
metric: Annual share of distinct crash rows where any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5 equals 'Unsafe Speed'
denominator: All police-reported crash rows in each complete calendar year, including rows whose contributing-factor fields are NULL, blank, or 'Unspecified'
grouping: Calendar year of crash_date, complete years 2013–2025
chart_type: line chart
probability: 0.65
WRITTEN ANSWER:
The share of crash reports tagged with 'Unsafe Speed' increased from 0.11% in 2013 to 3.89% in 2025, peaking at 4.49% in 2023, although the recording shift makes this an inconclusive measure of whether speeding itself became a bigger problem. For each complete calendar year from 2013 through 2025, the chart divides the distinct crash rows with any of the five contributing-factor fields exactly 'Unsafe Speed' by all police-reported crash rows, including rows with unknown factors; this recorded share rose from 0.106% in 2013 to 3.888% in 2025 and peaked at 4.485% in 2023. This is a defensible measure of how much of the reported crash pool was tagged with unsafe speed, but it cannot establish a rate per mile or trip, speeding prevalence on roads, or causation. The contributing_factor_vehicle_1 field shows a major recording/availability shift from 2015 to 2016: its missing-in-any-form share fell from 45.04% to 27.96%, while its 'Unsafe Speed' entries rose from 273 to 3,198; all crashes stay in the denominator, so NULL, blank, and 'Unspecified' factor fields are effectively counted as no documented unsafe-speed factor. The denominator also fell by 98,568 rows between 2019 (211,486) and 2020 (112,918), so a change in share may reflect changes in the pool or composition of reports as well as the numerator; partial 2026 (36,424 rows through June 11) is excluded.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,all_crash_rows,unsafe_speed_crash_rows,share_unsafe_speed_crashes,share_unsafe_speed_crashes_percent
2013,203742,216,0.0010601643254704478,0.10601643254704478
2014,206046,292,0.0014171592751133241,0.1417159275113324
2015,217708,338,0.0015525382622595403,0.15525382622595402
2016,229833,3803,0.016546797022185675,1.6546797022185675
2017,231007,4304,0.018631470042033357,1.8631470042033356
2018,231564,3901,0.016846314625762207,1.6846314625762207
2019,211486,3492,0.016511731272992065,1.6511731272992065
2020,112918,3689,0.03266972493313732,3.266972493313732
2021,110558,4452,0.040268456375838924,4.026845637583892
2022,103887,4080,0.039273441335297005,3.9273441335297004
2023,96607,4333,0.04485182233171509,4.48518223317151
2024,91316,3923,0.04296070787156687,4.296070787156687
2025,85546,3326,0.03887966707969981,3.887966707969981

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 out/data_check.py
# bash
python3 -c 'import pandas as pd; d=pd.read_csv("out/check_1.csv"); print("Rows by year:"); print(d[d.fact.str.match(r"year_\\d+_population_rows")].to_string(index=False)); print("\\nFactor missing shares:"); print(d[d.fact.str.contains("share_missing_any_form")].to_string(index=False)); print("\\nUnsafe Speed slot counts:"); print(d[d.fact.str.contains("unsafe_speed_rows")].to_string(index=False))'
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import pandas as pd; d=pd.read_csv("out/check_1.csv"); m=d.fact.str.contains("_value_", regex=False); print(d.loc[m & d.fact.str.contains("Unknown|unknown|Not|not|N/A|NULL|<NULL>|Unspecified|unspecified|^$", case=False, regex=True), ["fact","value"]].to_string(index=False))'
# bash
python3 -c 'import json, pandas as pd; from pathlib import Path; root=Path("out"); opts=json.loads((root/"options.json").read_text()); assert len(opts["options"])==2; assert abs(sum(x["probability"] for x in opts["options"])-1)<1e-9; vals=[pd.read_csv(root/f"values_{i}.csv") for i in (1,2)]; assert all(list(v.year)==list(range(2013,2026)) for v in vals); assert vals[0].equals(vals[1]); assert int(vals[0].iloc[0].unsafe_speed_crash_rows)==216; assert int(vals[0].iloc[-1].unsafe_speed_crash_rows)==3326; assert int(vals[0].loc[vals[0].year==2021,"unsafe_speed_crash_rows"].iloc[0])==4452; assert round(vals[0].iloc[0].share_unsafe_speed_crashes_percent,3)==0.106; assert round(vals[0].iloc[-1].share_unsafe_speed_crashes_percent,3)==3.880; [json.loads((root/f"plan_{i}.json").read_text()) for i in (1,2)]; print("Validated JSON, year coverage, probabilities, and cited values.")'
# bash
python3 -c 'import json, pandas as pd; from pathlib import Path; r=Path("out"); o=json.loads((r/"options.json").read_text()); v=[pd.read_csv(r/f"values_{i}.csv") for i in (1,2)]; print(len(o["options"]),sum(x["probability"] for x in o["options"])); print(list(v[0].year),v[0].iloc[[0,-1]][["unsafe_speed_crash_rows","share_unsafe_speed_crashes_percent"]]); print(v[0].equals(v[1]))'
# bash
python3 -c 'import json, pandas as pd; from pathlib import Path; root=Path("out"); opts=json.loads((root/"options.json").read_text()); assert len(opts["options"])==2 and abs(sum(x["probability"] for x in opts["options"])-1)<1e-9; vals=[pd.read_csv(root/f"values_{i}.csv") for i in (1,2)]; assert all(list(v.year)==list(range(2013,2026)) for v in vals) and vals[0].equals(vals[1]); assert int(vals[0].iloc[0].unsafe_speed_crash_rows)==216 and int(vals[0].iloc[-1].unsafe_speed_crash_rows)==3326; assert int(vals[0].loc[vals[0].year==2021,"unsafe_speed_crash_rows"].iloc[0])==4452; assert round(vals[0].iloc[0].share_unsafe_speed_crashes_percent,3)==0.106 and round(vals[0].iloc[-1].share_unsafe_speed_crashes_percent,3)==3.888; [json.loads((root/f"plan_{i}.json").read_text()) for i in (1,2)]; print("Validated JSON, year coverage, probabilities, and cited values.")'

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