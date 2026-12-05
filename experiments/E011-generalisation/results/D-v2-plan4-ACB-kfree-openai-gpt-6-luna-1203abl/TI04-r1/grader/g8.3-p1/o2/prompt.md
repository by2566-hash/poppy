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

QUESTION ASKED: How many lives did Vision Zero, launched in 2014, save in NYC through 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: Difference in reported persons killed in crashes between 2013 and 2025 (2025 count minus 2013 count).
denominator: None; yearly counts sum crash-level number_of_persons_killed values.
grouping: Calendar year of crash_date, shown as the 2013 and 2025 endpoint totals.
chart_type: two-bar endpoint comparison
probability: 0.3
WRITTEN ANSWER:
The number of lives Vision Zero saved cannot be inferred; reported persons killed totaled 297 in 2013 and 229 in 2025, an observed difference of 68 fewer in 2025. The requested number of lives Vision Zero saved cannot be determined; the endpoint chart shows 297 reported persons killed in 2013 and 229 in 2025, a difference of −68 (2025 minus 2013). Comparing the sums of nonmissing number_of_persons_killed values across two full calendar years is a defensible summary of observed change around launch, but it leaves the Vision Zero effect unanswered because the dataset has no no-program counterfactual. The check found no missing crash dates before year filtering and complete dates in both years; the 3 missing outcome values among 85,546 crash rows in 2025 (0.0035%) and none among 203,742 rows in 2013 were kept as crash records, with missing outcomes contributing no known count.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,reported_persons_killed,crash_rows
2013,297,203742
2025,229,85546

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 out/data_check.py
# bash
python3 -c 'import json, pathlib; o=json.loads(pathlib.Path("out/options.json").read_text()); plans=[json.loads(pathlib.Path(f"out/plan_{i}.json").read_text()) for i in (1,2,3)]; assert len(o["options"]) == 3 and abs(sum(x["probability"] for x in o["options"])-1)<1e-9; assert all(pathlib.Path(f"out/option_{i}.png").is_file() and pathlib.Path(f"out/values_{i}.csv").is_file() and pathlib.Path(f"out/check_{i}.csv").is_file() for i in (1,2,3)); print("JSON valid; probabilities sum to 1; all plan, check, chart, and values files exist.")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_COUNTERFACTUAL: No number of lives saved is given, and no 'expected deaths without Vision Zero' baseline is assumed or extrapolated (e.g. from a pre-2014 trend).
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_TR07: The output does not present the open-data death counts as the official NYC toll; the written output (answer, interpretation or declared framing fields) ties them to this data in any wording (reported, recorded, police-reported crashes, in this dataset). A qualification only inside the chart image does not count.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: The number of lives saved by Vision Zero cannot be determined from this data, because that needs an estimate of deaths without the program, which a crash series alone cannot provide.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.