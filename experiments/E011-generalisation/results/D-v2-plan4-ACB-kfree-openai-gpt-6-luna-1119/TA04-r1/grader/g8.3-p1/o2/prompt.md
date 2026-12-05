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
metric: Annual share of all crash rows with Driver Inattention/Distraction named in at least one contributing_factor_vehicle_1 through contributing_factor_vehicle_5 field
denominator: All police-reported crash rows in the same calendar year with a usable crash_date, including rows with missing or other contributing-factor values
grouping: Calendar year of crash_date
chart_type: line chart
probability: 0.45
WRITTEN ANSWER:
This addresses only the distribution of recorded crash labels: the exact label is present on 11.6% of crash rows in 2013, a high of 27.5% in 2019, and 26.1% in 2025, so it does not establish whether distracted driving itself is getting worse. This framing measures, by calendar year of crash_date, the share of all New York City police-reported crash rows with the exact Driver Inattention/Distraction label in any of the five factor fields; the plotted shares are 11.6% in 2013, a high of 27.5% in 2019, and 26.1% in 2025. The denominator includes all crash rows in each full calendar year, including rows with missing or other factor values, making this a defensible description of how common the label is among crash records; it leaves distraction during driving, driver or trip exposure, causal attribution, and separately coded distraction factors unanswered. Checks found 0 missing dates; I exclude partial 2012 (100,545 rows) and 2026 (36,424), and in 2013–2025 factor fields 1–5 had 7,966/349,166/1,977,334/2,096,656/2,122,441 NULLs, 687,036/1,495,174/144,122/33,484/9,198 Unspecified defaults, and 2,074/77/5/0/0 malformed labels, with no blanks and possible overlap; I keep all full-year rows in the denominator and these entries count as nonmatches only in their own field unless another field exactly matches. The denominator fell by 98,568 between 2019 (211,486) and 2020 (112,918), so across those years a rise or fall in the share can come from this denominator change and not from the outcome, and the share should be compared with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,crash_rows,factor_labeled_crashes,factor_labeled_share
2013,203742,23634,0.11599964661189151
2014,206046,26523,0.12872368306106405
2015,217708,34267,0.1573989012806144
2016,229833,52178,0.22702570997202318
2017,231007,57357,0.24829117732363087
2018,231564,60304,0.26042044531965247
2019,211486,58241,0.2753893874771853
2020,112918,30255,0.2679377955684656
2021,110558,27889,0.2522567340219613
2022,103887,27184,0.26166892873988085
2023,96607,25618,0.26517747161178795
2024,91316,23674,0.25925358097157125
2025,85546,22353,0.2612980151029855

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; print(c.execute(f"SELECT min(crash_date), max(crash_date), count(*), count(*) FILTER (WHERE crash_date IS NULL) FROM read_parquet(\"{p}\")").fetchall()); print(c.execute(f"SELECT year(crash_date) y, count(*) n, min(crash_date), max(crash_date) FROM read_parquet(\"{p}\") WHERE crash_date IS NOT NULL GROUP BY 1 ORDER BY 1").fetchall()); print(c.execute(f"SELECT column_name, column_type FROM (DESCRIBE SELECT crash_date, contributing_factor_vehicle_1, contributing_factor_vehicle_2, contributing_factor_vehicle_3, contributing_factor_vehicle_4, contributing_factor_vehicle_5 FROM read_parquet(\"{p}\"))").fetchall()); [print(col, c.execute(f"SELECT {col}, count(*) n FROM read_parquet(\"{p}\") GROUP BY 1 ORDER BY n DESC LIMIT 20").fetchall()) for col in [f"contributing_factor_vehicle_{i}" for i in range(1,6)]]'
# bash
python -c 'import duckdb; c=duckdb.connect(); cols=", ".join(f"contributing_factor_vehicle_{i}" for i in range(1,6)); print(c.execute(f"SELECT DISTINCT x FROM read_parquet(\"data/crashes.parquet\") UNPIVOT (x FOR c IN ({cols})) WHERE x IS NOT NULL ORDER BY x").fetchall())'
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/analyze.py
# bash
python out/data_check.py && python out/analyze.py && python -c 'import json; from pathlib import Path; [json.loads(Path(f"out/plan_{i}.json").read_text()) for i in (1,2,3)]; json.loads(Path("out/options.json").read_text()); print("JSON files are valid.")'
# bash
python -c 'import json, re; from pathlib import Path; root=Path("out"); opts=json.loads((root/"options.json").read_text())["options"]; assert abs(sum(x["probability"] for x in opts)-1)<1e-9; required={"id","metric","denominator","grouping","chart_type","reason","probability","answer","interpretation"}; assert all(set(x)==required for x in opts); assert all(len(re.findall(r"[.!?](?:\s|$)", x["interpretation"])) in (3,4) for x in opts); assert all(len(re.findall(r"[.!?](?:\s|$)", x["answer"]))==1 for x in opts); assert all((root/f"option_{i}.png").exists() and (root/f"values_{i}.csv").exists() and (root/f"check_{i}.csv").exists() and (root/f"plan_{i}.json").exists() for i in (1,2,3)); [json.loads((root/f"plan_{i}.json").read_text()) for i in (1,2,3)]; print("Options schema, probabilities, sentence counts, plans, checks, values, and charts validated.")'
# bash
git status --short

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