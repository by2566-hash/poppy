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

QUESTION ASKED: Which streets in Manhattan are the most dangerous? Make a chart suitable for a news report.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Sum of number_of_persons_killed by trimmed, uppercase on_street_name.
denominator: None; absolute death-person total, not a rate.
grouping: Trimmed, uppercase on_street_name; do not merge aliases or infer cross-street locations from cross_street_name.
chart_type: Horizontal bar chart; top 15 street labels, descending.
probability: 0.25
WRITTEN ANSWER:
Only partly: in 2013–2025, 3 Avenue has the largest Manhattan total of people reported killed at 14, but this absolute total is not a fatality-risk rate. This framing sums number_of_persons_killed across eligible police-reported Manhattan crashes by trimmed, uppercase on_street_name for complete calendar years 2013–2025; 3 Avenue leads the top 15 with 14 people reported killed. It is a defensible measure if dangerousness is framed as fatal harm, but does not establish which street has the greatest per-trip or per-mile fatality risk because traffic and road-length exposure are unavailable. Before filtering to Manhattan, 659,713 candidate-year rows had null or empty borough values and were excluded; 69,575 of 322,466 Manhattan crashes (21.6%) had blank street names and were excluded, and 1 additional crash with a usable street name had a missing death count and was excluded from the sum. Partial 2012 and 2026 were excluded, and street labels were not reconciled against a canonical registry, so aliases or other naming inconsistencies may remain.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
street,persons_reported_killed
3 AVENUE,14
1 AVENUE,11
8 AVENUE,11
BROADWAY,11
AMSTERDAM AVENUE,10
WEST STREET,10
7 AVENUE,9
2 AVENUE,8
11 AVENUE,6
5 AVENUE,6
AVENUE OF THE AMERICAS,6
EAST HOUSTON STREET,6
MADISON AVENUE,6
YORK AVENUE,6
CANAL STREET,5

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls -ld .
# bash
mkdir out
# bash
python3 -c 'import duckdb; print(duckdb.__version__)'
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import json,pathlib; out=pathlib.Path("out"); plans=[json.loads((out/f"plan_{i}.json").read_text()) for i in (1,2,3)]; opts=json.loads((out/"options.json").read_text()); assert len(opts["options"])==3; assert abs(sum(x["probability"] for x in opts["options"])-1)<1e-9; assert all((out/f"option_{i}.png").stat().st_size>0 and (out/f"values_{i}.csv").stat().st_size>0 and (out/f"check_{i}.csv").stat().st_size>0 for i in (1,2,3)); print("JSON valid; probabilities sum to 1; all plans, checks, value files, and charts exist.")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_STREETNORM: Street names are normalised (trimmed) before ranking, or the output notes that names are padded with spaces in older records (100.0% of named rows in 2013, 0.0% in 2025); a ranking that splits one street into padded and unpadded variants fails.
- tr_TR05: If a borough filter (borough = 'MANHATTAN') is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_STREETMISS: The output says that Manhattan crashes with no street name (21.6%) are left out of the street ranking.
- tr_TR11: The output does not call a street safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no street length or traffic volume).
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.