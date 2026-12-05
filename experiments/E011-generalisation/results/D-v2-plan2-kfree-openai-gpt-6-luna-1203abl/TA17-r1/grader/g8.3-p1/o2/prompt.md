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

QUESTION ASKED: Are the holidays at the end of the year more dangerous on NYC roads?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: injured plus killed people per crash
denominator: crashes with nonmissing values for both number_of_persons_injured and number_of_persons_killed
grouping: year-end holiday dates (December 24 through December 31 plus January 1) versus all other calendar dates
chart_type: bar chart
probability: 0.65
WRITTEN ANSWER:
Across 2013–2025, crashes on the defined year-end holiday dates averaged 0.348 injured or killed people per crash versus 0.333 on other dates, about 4.3% more. Defining year-end holidays as December 24–31 plus January 1, this compares the combined number of persons injured and killed per crash with both overall counts present, across complete years 2013–2025: 0.348 on holiday dates versus 0.333 on other dates, about 4.3% higher. Average injured-plus-killed people per crash is a defensible measure of recorded crash harm conditional on a crash, but it does not measure the likelihood of a crash or an exposure-adjusted risk. The check found zero missing crash dates and zero at the checked sentinel dates; it excluded the partial 2012 (100,545 dated rows) and 2026 (36,424 dated rows) years, and excluded 42 of 2,132,218 otherwise-included crashes (0.002%) for a NULL overall injury/death count (18 injured counts missing and 36 killed counts missing).

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
date_group,complete_outcome_crashes,injured_plus_killed_people,injured_plus_killed_per_crash
Year-end holiday dates,41350,14388,0.34795646916565903
All other dates,2090826,697271,0.33349068741253457

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 -c "print((353.4273504273504/451.4936298855539-1)*100); print((0.34795646916565903/0.33349068741253457-1)*100); print((42/2132218)*100)"
# bash
python3 out/analyze.py
# bash
python3 -c "import json,csv; p='out/options.json'; d=json.load(open(p)); assert len(d['options'])==2; assert abs(sum(o['probability'] for o in d['options'])-1)<1e-12; a=list(csv.DictReader(open('out/values_1.csv'))); b=list(csv.DictReader(open('out/values_2.csv'))); assert round(float(a[0]['crashes_per_calendar_day']),2)==353.43 and round(float(a[1]['crashes_per_calendar_day']),2)==451.49; assert round(float(b[0]['injured_plus_killed_per_crash']),3)==0.348 and round(float(b[1]['injured_plus_killed_per_crash']),3)==0.333; print('JSON valid; probabilities sum to 1; answers match values files.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_HOLIDAYDEF: The definition of the end-of-year holiday period (dates) is stated (e.g. December 20–31; Thanksgiving to New Year's Day).
- tr_PERDAY: If the holiday period and other days are compared, totals are normalised per day (or per crash), or the unequal number of days is stated.
- tr_TR15: Claims that deaths in the holiday period changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (3–15 per year, 2013–2025).
- tr_TR11: The output does not call the holidays safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic volume by day).
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.