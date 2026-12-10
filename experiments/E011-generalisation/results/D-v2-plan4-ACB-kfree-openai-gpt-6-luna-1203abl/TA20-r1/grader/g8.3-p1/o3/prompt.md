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
metric: Fatal-crash share: crash rows with at least one recorded person killed divided by crash rows with a known persons-killed value
denominator: Count of crash rows with nonmissing persons-killed, by street; named streets need at least 500 known-outcome crash rows
grouping: Trimmed, case-normalized on_street_name; rank named street groups meeting the 500-row threshold and show blank, unknown-like, or impossible numeric-only names as Unknown street context
chart_type: Horizontal bar chart
probability: 0.22
WRITTEN ANSWER:
This data can answer only part of the question: among named Manhattan streets with at least 500 crashes with known death status, West End Avenue has the highest fatal-crash share, 4 of 782 crashes (0.51%). This framing compares the 2013–2025 share of Manhattan crash rows with at least one person killed among rows with known persons-killed status, grouped by trimmed, case-normalized on_street_name; only named streets with at least 500 such rows are ranked, and West End Avenue leads at 4/782 (0.51%) while Unknown street is context only. This is a defensible measure of fatal severity conditional on a reported crash, but it cannot establish risk per trip, vehicle, pedestrian, or mile. Of 2,132,218 rows, 659,713 (30.94%) lack borough and are excluded; 69,575 of 322,466 Manhattan rows (21.58%) have missing, blank, or unknown-like street names and 2 have impossible numeric-only names, so all 69,577 are shown as Unknown street, while 6 missing death outcomes are excluded; the 2,101 named groups below the 500-row threshold (94,279 known-outcome rows) are excluded, leaving 119 eligible groups. Partial 2012 and 2026 are excluded (20,720 and 5,299 Manhattan rows); annual Manhattan rows fell by 15,738 between 2019 (26,593) and 2020 (10,855), the largest neighboring-year change, so a year-to-year fatal-crash-share change across those years can reflect a changing crash-row denominator rather than an outcome change and should be compared with caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
street,crashes_with_known_death_status,fatal_crashes,fatal_crash_share,fatal_crash_share_percent
WEST END AVENUE,782,4,0.005115089514066497,0.5115089514066496
YORK AVENUE,1465,6,0.004095563139931741,0.40955631399317405
PARK AVENUE SOUTH,735,3,0.004081632653061225,0.40816326530612246
EAST 79 STREET,740,3,0.004054054054054054,0.40540540540540543
SAINT NICHOLAS AVENUE,988,4,0.004048582995951417,0.4048582995951417
WEST 96 STREET,500,2,0.004,0.4
EAST 106 STREET,503,2,0.003976143141153081,0.3976143141153081
EAST 72 STREET,591,2,0.00338409475465313,0.338409475465313
EAST 116 STREET,898,3,0.0033407572383073497,0.33407572383073497
CENTRE STREET,624,2,0.003205128205128205,0.3205128205128205
Unknown street,69572,11,0.00015810958431552923,0.015810958431552922

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
pwd && ls
# bash
ls
# bash
ls out
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import json, pathlib, csv; root=pathlib.Path("out"); plans=[json.loads((root/f"plan_{i}.json").read_text()) for i in (1,2,3)]; options=json.loads((root/"options.json").read_text()); print("plans_valid", len(plans)); print("options_valid", len(options["options"]), "probability_sum", sum(x["probability"] for x in options["options"])); print("values_rows", [sum(1 for _ in csv.DictReader((root/f"values_{i}.csv").open())) for i in (1,2,3)]); print("charts", [ (root/f"option_{i}.png").stat().st_size for i in (1,2,3)])'
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import json,pathlib,csv; p=pathlib.Path("out"); plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2,3)]; o=json.loads((p/"options.json").read_text())["options"]; assert len(o)==3 and abs(sum(x["probability"] for x in o)-1)<1e-9; assert all(json.loads((p/f"plan_{i}.json").read_text())["final_plan"]["limitations"] for i in (1,2,3)); print("valid plans/options; probabilities",sum(x["probability"] for x in o)); print("row counts by values file",[sum(1 for _ in csv.DictReader((p/f"values_{i}.csv").open())) for i in (1,2,3)]); print("all artifacts present",all((p/name).exists() for i in (1,2,3) for name in [f"check_{i}.csv",f"values_{i}.csv",f"option_{i}.png"]))'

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