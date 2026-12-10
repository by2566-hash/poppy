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
metric: Percentage of police-reported NYC motor-vehicle crashes with at least one person injured or killed, defined by number_of_persons_injured > 0 or number_of_persons_killed > 0
denominator: Crashes with both number_of_persons_injured and number_of_persons_killed known
grouping: Year-end holiday dates versus non-holiday dates, pooled across included years
chart_type: Bar chart of pooled crash shares involving injury or death
probability: 0.47
WRITTEN ANSWER:
Partly: injury or death was recorded in 24.88% of known-outcome crashes on year-end dates and 24.65% on other dates, but this does not measure danger per trip. This answers the injury-severity-among-reported-crashes part of the question: for police-reported NYC crashes in complete years 2013–2025, with year-end dates defined as December 24–31 plus January 1 and all other dates as the comparison group, a crash counts if more than zero people were injured OR more than zero were killed; the pooled shares are 10,287/41,350 (24.88%) and 515,473/2,090,826 (24.65%), respectively. This is a defensible crash-level severity measure, but it gives equal binary status to any injury and any death, leaves trip-level risk and causation unanswered, and is conditional on a reported crash. The check found no missing crash dates, excluded partial 2012 (100,545 rows) and 2026 (36,424 rows), and excluded 42 of 2,132,218 complete-year rows for unknown outcome fields (18 missing injured count and 36 missing killed count, with overlap), leaving 2,132,176 with both fields known. The largest adjacent-year change in the checked known-outcome denominator was a decrease of 98,569 rows from 211,486 in 2019 to 112,917 in 2020; across those years, a rise or fall in this share can come from the changed denominator/pool rather than a changed injury/death outcome, so annual comparisons require that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
period,crashes_with_injury_or_death,crashes_with_both_outcomes_known,share_percent
Year-end holiday dates,10287,41350,24.877871825876664
Non-holiday dates,515473,2090826,24.65403625170148

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 -c 'import json, pathlib; root=pathlib.Path("out"); opts=json.loads((root/"options.json").read_text()); plans=[json.loads((root/f"plan_{i}.json").read_text()) for i in (1,2)]; assert abs(sum(x["probability"] for x in opts["options"])-1)<1e-9; print("JSON valid; probabilities sum to", sum(x["probability"] for x in opts["options"])); print("Outputs:", ", ".join(p.name for p in sorted(root.iterdir())))'
# bash
python3 out/data_check.py
# bash
python3 -c 'import csv,json,pathlib; p=pathlib.Path("out"); options=json.loads((p/"options.json").read_text())["options"]; plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2)]; assert len(options)==2 and abs(sum(o["probability"] for o in options)-1)<1e-9; v1=list(csv.DictReader((p/"values_1.csv").open())); v2=list(csv.DictReader((p/"values_2.csv").open())); assert round(int(v1[0]["reported_crashes"])/int(v1[0]["calendar_days"]),1)==353.4; assert round(int(v2[0]["crashes_with_injury_or_death"])/int(v2[0]["crashes_with_both_outcomes_known"])*100,2)==24.88; assert all((p/f"option_{i}.png").is_file() for i in (1,2)); print("Review passed: plans/options parse; chart files and value calculations agree.")'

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