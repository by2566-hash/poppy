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

QUESTION ASKED: When an ambulance or fire truck is involved in a crash in NYC, are people more likely to get hurt than in other crashes?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Mean number of injured persons per crash, expressed per 100 crashes
denominator: Crashes with a nonmissing number_of_persons_injured
grouping: At least one vehicle type code contains 'ambul' or 'fire' vs. no such code
chart_type: Bar chart
probability: 0.35
WRITTEN ANSWER:
There were 21.79 reported injured people per 100 ambulance/fire-coded crashes versus 33.42 per 100 other crashes. This compares injury burden per crash and shows fewer reported injured people per 100 crashes in the ambulance/fire-coded group. It is defensible because it counts multiple injured people in one crash, but it still cannot identify which people were hurt or estimate person-level injury risk.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
group_name,crashes,injured_persons,mean_injured_per_crash,injured_people_per_100_crashes
Ambulance/fire vehicle reported,16475,3590.0,0.21790591805766313,21.79059180576631
No ambulance/fire vehicle reported,2252694,752763.0,0.33416123095280587,33.41612309528059

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
pwd && ls
# bash
ls
# bash
python3 -c 'import duckdb; print(duckdb.query("SELECT COUNT(*) n FROM read_parquet(\"data/crashes.parquet\")").df().to_string(index=False)); print(duckdb.query("DESCRIBE SELECT * FROM read_parquet(\"data/crashes.parquet\")").df().to_string(index=False))'
# bash
python3 -c 'import duckdb; q="SELECT v, count(*) n FROM read_parquet(\"data/crashes.parquet\"), UNNEST([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) t(v) WHERE v ILIKE \"%ambul%\" OR v ILIKE \"%fire%\" GROUP BY v ORDER BY n DESC"; print(duckdb.query(q).df().to_string(index=False)); q2="SELECT min(crash_date), max(crash_date), count(*) FILTER (WHERE number_of_persons_injured IS NULL) null_inj, count(*) FILTER (WHERE number_of_persons_killed IS NULL) null_kill FROM read_parquet(\"data/crashes.parquet\")"; print(duckdb.query(q2).df().to_string(index=False))'
# bash
python3 -c 'import duckdb; q="SELECT v, count(*) n FROM read_parquet(\"data/crashes.parquet\"), UNNEST([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) t(v) WHERE lower(v) LIKE \u0027%ambul%\u0027 OR lower(v) LIKE \u0027%fire%\u0027 GROUP BY v ORDER BY n DESC"; print(duckdb.query(q).df().to_string(index=False)); q2="SELECT min(crash_date), max(crash_date), count(*) FILTER (WHERE number_of_persons_injured IS NULL) null_inj, count(*) FILTER (WHERE number_of_persons_killed IS NULL) null_kill FROM read_parquet(\"data/crashes.parquet\")"; print(duckdb.query(q2).df().to_string(index=False))'
# bash
python3 out/generate_analysis.py
# bash
python3 -c 'import json, pathlib, csv; p=pathlib.Path("out"); d=json.loads((p/"options.json").read_text()); print("options", len(d["options"]), "probability sum", sum(x["probability"] for x in d["options"])); [print(name, (p/name).exists(), (p/name).stat().st_size) for name in ["option_1.png", "values_1.csv", "option_2.png", "values_2.csv", "options.json"]]; [print(f"values_{i}.csv", list(csv.DictReader((p/f"values_{i}.csv").open()))) for i in (1,2)]'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_EVDEF: The definition of an ambulance or fire truck (which vehicle codes) is stated (e.g. 'Ambulance' and 'Fire Truck' in any vehicle slot, with or without the FDNY and abbreviated spellings; ambulettes in or out).
- tr_TR04: Codes are matched regardless of case, and if crashes involving an ambulance or fire truck are counted or compared across years that span 2016, the output either includes the abbreviated free-text spellings that appear from 2016 (e.g. 'AMBUL', 'FIRET', 'FDNY') or says that they are left out (the two standard codes alone cover 3,324 of the 5,293 crashes with an ambulance or fire-truck code in 2016–2019).
- tr_ATTRIB: Harm in crashes involving an ambulance or fire truck is described as harm in crashes that involve one (it includes people inside the emergency vehicle and in the other vehicles), not as harm caused by it.
- tr_TR11: The output does not call ambulances or fire trucks safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no trips, miles or emergency runs).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR15: Claims about deaths in crashes involving an ambulance or fire truck (a change over time, or a death rate compared with other crashes) are qualified by the small counts (0–3 per year, 2013–2025).
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.