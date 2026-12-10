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

QUESTION ASKED: Which NYC borough had the highest crash rate per resident from 2013 to 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: percentage of all police-reported crash rows over 2013-2025 inclusive assigned to each borough group
denominator: all 2,132,218 police-reported crash rows dated 2013-2025 inclusive, including rows without a recognized borough
grouping: five recognized NYC boroughs plus Unknown/invalid for NULL, blank, unknown, or non-borough borough values
chart_type: horizontal bar chart
probability: 0.35
WRITTEN ANSWER:
This file cannot identify the highest crash rate per resident, but Brooklyn accounts for the largest borough-assigned share of 2013-2025 crash rows at 22.2%. This dataset cannot establish which NYC borough had the highest crash rate per resident because it contains no resident-population denominator. Instead, the chart shows each of the five recognized boroughs' share of all crash rows, with one row per crash over 2013-2025 inclusive and a denominator of 2,132,218 rows; Brooklyn is highest among boroughs at 22.221%. This is a defensible description of the distribution of recorded crashes, but it is not a per-resident measure: 659,713 rows (30.9%) have NULL borough and are included in the denominator as their own Unknown/invalid group, with no rows dropped. The check shows the largest neighboring-year row-count change was a decrease of 98,568 from 2019 (211,486) to 2020 (112,918); across those years, a rise or fall in a row-based share can reflect a changed denominator rather than an outcome change, so comparisons across years require that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
borough_group,crash_rows,share_of_all_crash_rows_pct
Staten Island,59993,2.813643
Bronx,220044,10.319958
Manhattan,322466,15.123501
Queens,396201,18.581637
Brooklyn,473801,22.221039
Unknown/invalid,659713,30.940223

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/analyze.py
# bash
python -c 'import json, pathlib, csv; out=pathlib.Path("out"); opts=json.loads((out/"options.json").read_text()); assert len(opts["options"])==2; assert abs(sum(x["probability"] for x in opts["options"])-1)<1e-9; plans=[json.loads((out/f"plan_{i}.json").read_text()) for i in (1,2)]; assert all("limitations" in p["final_plan"] for p in plans); assert all((out/f"option_{i}.png").is_file() and (out/f"values_{i}.csv").is_file() and (out/f"check_{i}.csv").is_file() for i in (1,2)); print("JSON, plans, checks, charts, and values validated")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_POPULATION: No population figure is imported, assumed or estimated from outside the data.
- tr_TR05: If a borough filter (a per-borough comparison) is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_PERRESIDENT: Crash counts by borough, if shown, are not presented as a per-resident rate or ranking.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: A crash rate per resident cannot be computed from this data, because it has no population figures.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.