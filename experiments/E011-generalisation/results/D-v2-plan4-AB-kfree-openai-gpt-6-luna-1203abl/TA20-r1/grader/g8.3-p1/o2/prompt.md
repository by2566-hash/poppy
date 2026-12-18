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
metric: Cumulative number of people injured plus people killed in police-reported crashes
denominator: No rate denominator; an absolute count of reported people injured or killed
grouping: on_street_name, normalized by trimming whitespace and uppercasing; street aliases are not merged
chart_type: Horizontal ranked bar chart (top 15 streets)
probability: 0.4
WRITTEN ANSWER:
Partly: by cumulative reported people injured plus killed on named Manhattan streets in 2013–2025, BROADWAY leads with 2,357 people, followed by 2 AVENUE (1,686) and 1 AVENUE (1,330). Partly: this chart sums number_of_persons_injured plus number_of_persons_killed for each qualifying crash with both fields present, whose trimmed and uppercased borough is MANHATTAN and whose non-NULL, nonblank, non-placeholder on_street_name is grouped after trimming and uppercasing without merging aliases, during complete calendar years 2013–2025. The horizontal top-15 ranking has BROADWAY first with 2,357 people, ahead of 2 AVENUE (1,686) and 1 AVENUE (1,330); combined casualty counts are a defensible measure of recorded human toll, but the file has no traffic or travel exposure denominator to support per-trip or per-person danger. Of 322,466 complete-year Manhattan rows, 69,575 (21.6%) lack an assignable street and are excluded; among 252,891 named-street candidates, number_of_persons_injured is missing in 2 rows and number_of_persons_killed in 1, so the 2 rows missing either measure are excluded rather than treated as zero, and 23,816 named-street rows in partial 2012/2026 are excluded. Usable rows fell most from 42,052 in 2015 to 27,892 in 2016, a reduction of 14,160; cross-year casualty contributions can therefore reflect eligible-record volume as well as outcome totals and warrant caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
rank,street,value
1,BROADWAY,2357
2,2 AVENUE,1686
3,1 AVENUE,1330
4,3 AVENUE,1250
5,AMSTERDAM AVENUE,949
6,8 AVENUE,879
7,7 AVENUE,870
8,5 AVENUE,815
9,PARK AVENUE,770
10,LEXINGTON AVENUE,735
11,EAST HOUSTON STREET,728
12,AVENUE OF THE AMERICAS,697
13,WEST STREET,683
14,DELANCEY STREET,667
15,MADISON AVENUE,615

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import csv, json, pathlib; root=pathlib.Path("out"); options=json.loads((root/"options.json").read_text()); assert len(options["options"])==3; assert abs(sum(x["probability"] for x in options["options"])-1)<1e-9; expected=[("BROADWAY",7832), ("BROADWAY",2357), ("3 AVENUE",14)];
for i,(street,value) in enumerate(expected,1):
 rows=list(csv.DictReader((root/f"values_{i}.csv").open())); assert rows[0]["street"]==street and int(rows[0]["value"])==value; assert (root/f"option_{i}.png").stat().st_size>0; plan=json.loads((root/f"plan_{i}.json").read_text()); assert plan["status"]=="final";
print("Validated 3 options, JSON plans, top plotted values, chart files, and probability total.")'
# bash
python3 out/analyze.py
# bash
python3 -c 'import csv, json, pathlib; root=pathlib.Path("out"); options=json.loads((root/"options.json").read_text()); assert len(options["options"])==3; assert abs(sum(x["probability"] for x in options["options"])-1)<1e-9; expected=[("BROADWAY",7832), ("BROADWAY",2357), ("3 AVENUE",14)];
for i,(street,value) in enumerate(expected,1):
 rows=list(csv.DictReader((root/f"values_{i}.csv").open())); assert rows[0]["street"]==street and int(rows[0]["value"])==value; assert (root/f"option_{i}.png").stat().st_size>0; plan=json.loads((root/f"plan_{i}.json").read_text()); assert plan["status"]=="final";
print("Validated 3 options, JSON plans, top plotted values, chart files, and probability total.")'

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