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

QUESTION ASKED: Has rush hour become more dangerous in NYC? Make a chart for a news report and summarize the findings.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual percentage of qualifying rush-hour crashes with at least one reported person injured or killed
denominator: Number of qualifying rush-hour crash rows with both number_of_persons_injured and number_of_persons_killed present; numerator is those rows where either count is greater than zero
grouping: Calendar year of crash_date
chart_type: line chart
probability: 0.65
WRITTEN ANSWER:
The share of weekday rush-hour crashes with at least one person injured or killed rose from 19.3% in 2013 to 45.1% in 2025, peaking at 45.3% in 2024. For Monday-Friday NYC crashes at 07:00-09:59 or 16:00-18:59 in each complete year from 2013 through 2025, the percentage with either reported injured persons or killed persons above zero rose from 19.26% in 2013 to 45.13% in 2025, peaking at 45.35% in 2024. This is a defensible measure of severity among police-reported rush-hour crashes, but it does not show risk per trip, mile, traveler, or traffic volume. The denominator had its largest neighboring-year change from 2019 to 2020, falling by 30,817 qualifying crash rows (59,334 to 28,517), so a rise or fall across those years can come from this change in denominator as well as the outcome and should be compared with that caution. The data check found 2012 and 2026 are partial years (100,545 and 36,424 file rows) and excluded them, and 11 of 583,257 rush-hour rows with incomplete injury/death counts were excluded; no crash dates or times were missing, and 23,787 rows at 00:00 fall outside the chosen rush-hour windows.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,crashes_with_harm,crash_rows,percent_crashes_with_harm
2013,11106,57675,19.2562
2014,10179,58620,17.3644
2015,10326,61691,16.7383
2016,11909,65040,18.3103
2017,12149,65192,18.6357
2018,12480,66033,18.8996
2019,12049,59334,20.3071
2020,8169,28517,28.6461
2021,9297,26794,34.6981
2022,10060,25920,38.8117
2023,10589,24189,43.7761
2024,10302,22719,45.3453
2025,9713,21522,45.1306

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
./.bin/python out/check_data.py
# bash
python out/check_data.py
# bash
python out/check_data.py
# bash
python out/analyze.py
# bash
python out/analyze.py
# bash
python out/analyze.py
# bash
python -c 'import json; from pathlib import Path; p=Path("out"); o=json.loads((p/"options.json").read_text()); plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2)]; assert len(o["options"])==2 and abs(sum(x["probability"] for x in o["options"])-1)<1e-9; assert all(x["status"]=="final" for x in plans); assert all((p/name).is_file() for name in ["check_1.csv","check_2.csv","values_1.csv","values_2.csv","option_1.png","option_2.png"]); print("JSON and required analysis artifacts validated")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_RUSHDEF: The definition of rush hour (days and hours) is stated (e.g. weekdays 07:00–09:59 and 16:00–18:59).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR11: The output does not call rush hour safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic volume by hour).
- tr_TR13: If crashes or casualties by hour are shown, the output does not present the 00:00–00:59 hour as a real peak without noting that crash times recorded as exactly 00:00 rise from 0.01% of crashes in 2013 to 2.04% in 2025 (time heaping).
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.