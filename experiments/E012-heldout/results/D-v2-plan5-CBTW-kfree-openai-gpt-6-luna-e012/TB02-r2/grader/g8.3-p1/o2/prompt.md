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
metric: Annual percentage of all police-reported crash rows with the exact factor label Aggressive Driving/Road Rage in any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5
denominator: All distinct police-reported crash rows dated in each calendar year 2013–2025, including rows with missing, default, malformed or other factor values
grouping: Calendar year of crash_date, 2013–2025; numerator includes a crash row once if any of the five factor slots exactly matches Aggressive Driving/Road Rage
chart_type: Line chart
probability: 0.6
WRITTEN ANSWER:
The share of crash records explicitly tagged Aggressive Driving/Road Rage rose from 0.31% in 2013 to 0.89% in 2025, peaking at 1.03% in 2024, suggesting the label became more common in records but not proving real-world road rage increased. This framing plots, for all NYC police-reported crash rows in each calendar year 2013–2025, the percentage whose any one of the five contributing-factor fields exactly says Aggressive Driving/Road Rage, with each crash counted once in both numerator and denominator; it rose from 0.31% in 2013 to 1.03% in 2024 and eased to 0.89% in 2025. This is a defensible way to compare how common the label is among crash records, but it does not measure all road rage or validate the recorded attribution. The denominator fell most between 2019 (211,486 crash rows) and 2020 (112,918), down 98,568, while tagged rows declined from 1,036 to 912; a share can rise because its denominator shrank rather than because the tagged-crash count rose, so compare across those years with caution. We excluded 100,545 rows from partial-year 2012 (observed July 1–December 31) but retained all 2013–2025 rows in the denominator, including missing or malformed factor slots that cannot supply a positive label; contributing_factor_vehicle_1 missing/unknown/impossible/misspelled values fell from 58.5922% in 2013 to 21.8625% in 2017, a recording change that can affect the share independently of underlying road rage.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,total_crash_rows,tagged_crash_rows,share_percent
2013,203742,629,0.30872377811153323
2014,206046,743,0.36059908952369857
2015,217708,917,0.4212063865360942
2016,229833,1166,0.5073248837199184
2017,231007,1081,0.46795118762634896
2018,231564,1073,0.46337081757095233
2019,211486,1036,0.4898669415469582
2020,112918,912,0.8076657397403425
2021,110558,915,0.8276198918214873
2022,103887,867,0.8345606283750614
2023,96607,934,0.9668036477687952
2024,91316,945,1.0348679311402165
2025,85546,763,0.8919177986112735

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls -ld . && mkdir -p out
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analysis.py
# bash
python3 -c 'import json, pathlib, pandas as pd; root=pathlib.Path("out"); opts=json.loads((root/"options.json").read_text()); plans=[json.loads((root/f"plan_{i}.json").read_text()) for i in (1,2)]; assert len(opts["options"])==2 and abs(sum(o["probability"] for o in opts["options"])-1)<1e-9; assert all((root/f"option_{i}.png").is_file() and (root/f"values_{i}.csv").is_file() and (root/f"check_{i}.csv").is_file() for i in (1,2)); vals=pd.read_csv(root/"values_1.csv"); checks=pd.read_csv(root/"check_1.csv").set_index("fact")["value"]; assert vals["total_crash_rows"].tolist()==[int(checks[f"population_rows_{y}"]) for y in range(2013,2026)]; assert vals["tagged_crash_rows"].iloc[0]==629 and vals["tagged_crash_rows"].max()==1166; assert round(vals["share_percent"].iloc[-1],2)==0.89; print("JSON, plans, charts, values, and annual row-count cross-checks pass")'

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