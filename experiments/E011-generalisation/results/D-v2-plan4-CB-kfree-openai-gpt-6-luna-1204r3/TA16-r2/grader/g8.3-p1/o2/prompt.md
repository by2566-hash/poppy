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

QUESTION ASKED: Has alcohol-related crashing gone down in NYC?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual share of police-reported NYC crashes listing Alcohol Involvement in any of the five contributing-factor fields, 2013–2025
denominator: All police-reported crash rows in the same calendar year; numerator is rows with Alcohol Involvement explicitly listed
grouping: Calendar year of crash_date, 2013–2025 inclusive
chart_type: line chart
probability: 0.6
WRITTEN ANSWER:
The share of reported crashes listing alcohol rose from 0.78% in 2013 to 1.99% in 2025, with a 2.03% peak in 2024. The data cannot establish whether actual alcohol-involved crashes decreased, but the share of all police-reported crash rows listing Alcohol Involvement rose from 0.78% in 2013 to 1.99% in 2025, peaking at 2.03% in 2024. This measure is the annual percentage with one row per crash in the numerator if any of the five factor fields, after trimming and case normalization, exactly matches ‘Alcohol Involvement,’ divided by all police-reported crash rows that year and grouped by crash_date calendar year over full years 2013–2025; it answers whether the reported alcohol share decreased, not all true involvement. The plan excludes 100,545 rows in partial 2012 and 36,424 in partial 2026, with 0 rows lacking crash_date, keeps blank, NULL, and ‘Unspecified’ fields in the denominator without treating them as positive, and the final-year check found factor 1 missing/unknown for 695,002 rows (32.60%; 687,036 ‘Unspecified’) and missing/unknown rates of 86.50%–99.97% in factor fields 2–5. The overall crash-row denominator dropped by 98,568 from 211,486 in 2019 to 112,918 in 2020, so a rise or fall in the share across those years can come from denominator change rather than changes in the count of alcohol reports and should be compared with caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,alcohol_reported_crashes,all_crashes,share_alcohol_reported,share_percent
2013,1593,203742,0.00781871,0.78187119
2014,1931,206046,0.00937169,0.93716937
2015,1928,217708,0.00885590,0.88558987
2016,2769,229833,0.01204788,1.20478782
2017,2675,231007,0.01157974,1.15797357
2018,2419,231564,0.01044636,1.04463561
2019,2247,211486,0.01062482,1.06248168
2020,1627,112918,0.01440869,1.44086859
2021,1787,110558,0.01616346,1.61634617
2022,1857,103887,0.01787519,1.78751913
2023,1846,96607,0.01910835,1.91083462
2024,1854,91316,0.02030312,2.03031232
2025,1705,85546,0.01993080,1.99307975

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
python3 -c 'import json,csv; from pathlib import Path; p=Path("out"); o=json.loads((p/"options.json").read_text()); assert len(o["options"])==2; assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; [(json.loads((p/f"plan_{i}.json").read_text()), list(csv.DictReader((p/f"check_{i}.csv").open())), list(csv.DictReader((p/f"values_{i}.csv").open()))) for i in (1,2)]; assert all((p/f"option_{i}.png").stat().st_size>0 for i in (1,2)); print("JSON valid; two options, probabilities sum to 1; plans, checks, values, and charts are present.")'
# bash
python3 -c 'import csv; from pathlib import Path; p=Path("out"); c={r["fact"]:r["value"] for r in csv.DictReader((p/"check_1.csv").open())}; v=list(csv.DictReader((p/"values_1.csv").open())); assert all(int(r["all_crashes"])==int(c[f"rows_{r[\"year\"]}"]) for r in v); changes=[(abs(int(b["all_crashes"])-int(a["all_crashes"])),a["year"],b["year"]) for a,b in zip(v,v[1:])]; print("Annual denominators match check file; largest adjacent change:", max(changes))'
# bash
python3 -c 'import csv; from pathlib import Path; p=Path("out"); c={r["fact"]:r["value"] for r in csv.DictReader((p/"check_1.csv").open())}; v=list(csv.DictReader((p/"values_1.csv").open())); assert all(int(r["all_crashes"])==int(c["rows_"+r["year"]]) for r in v); changes=[(abs(int(b["all_crashes"])-int(a["all_crashes"])),a["year"],b["year"]) for a,b in zip(v,v[1:])]; print("Annual denominators match check file; largest adjacent change:", max(changes))'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Alcohol Involvement' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers drink and drive.
- tr_TR06: If alcohol-related counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR15: Claims that deaths in alcohol-cited crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (2–15 per year, 2013–2025).
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.