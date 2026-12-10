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

QUESTION ASKED: Which year had the deadliest first six months on New York City streets? Make a chart for a news story.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Reported persons killed per 100 police-reported crashes occurring January 1 through June 30, grouped by crash year.
denominator: Count of January 1–June 30 crash rows in that year with a present, nonnegative number_of_persons_killed value; calculate 100 times the sum of persons killed divided by that crash-row count.
grouping: Calendar year of crash_date.
chart_type: Line chart
probability: 0.3
WRITTEN ANSWER:
The highest first-half ratio was in 2024, at 0.305 persons killed per 100 reported crashes. The measure is 100 times the sum of persons killed divided by first-half crash rows with a present, nonnegative fatality count, with crashes dated January 1–June 30 grouped by crash year; its highest value is 0.305 per 100 crashes in 2024. This is a defensible crash-normalized view of reported deaths, but it leaves exposure-adjusted street danger (such as risk per trip or mile) and deaths outside reported crashes unanswered. The largest neighbouring-year denominator change is a decrease of 49,597 included crash rows from 2019 (106,686) to 2020 (57,089); across those years, a rise or fall in the rate can come from this denominator change and not from the outcome, so compare the rate across them with that caution. The comparison covers 2013–2025: 2012 has no January–June rows because the file begins July 1, 2026 is incomplete through June 11, and 21 of 1,046,852 first-half rows (0.0020%) with missing fatality counts were excluded from numerator and denominator; no negative values were found.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,first_half_crashes_before_outcome_filter,missing_killed_rows,impossible_killed_rows,included_crash_rows,persons_killed,deaths_per_100_crashes
2013,99683,0,0,99683,127,0.127404
2014,101335,0,0,101335,124,0.122366
2015,104691,0,0,104691,115,0.109847
2016,112340,2,0,112338,115,0.102370
2017,112935,11,0,112924,105,0.092983
2018,113220,5,0,113215,99,0.087444
2019,106686,0,0,106686,117,0.109668
2020,57090,1,0,57089,107,0.187427
2021,52612,0,0,52612,135,0.256595
2022,51658,0,0,51658,124,0.240040
2023,47486,0,0,47486,123,0.259024
2024,45568,0,0,45568,139,0.305039
2025,41548,2,0,41546,102,0.245511

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 -c 'import csv; d=dict((r["fact"],r["value"]) for r in csv.DictReader(open("out/check_1.csv"))); ys=range(2013,2026); n=sum(int(d[f"year_{y}_first_half_rows_before_outcome_filter"]) for y in ys); m=sum(int(d[f"year_{y}_first_half_number_of_persons_killed_missing"]) for y in ys); kept=sum(int(d[f"year_{y}_first_half_rows_retained_by_final_filter"]) for y in ys); vals=[(y,int(d[f"year_{y}_first_half_rows_retained_by_final_filter"])) for y in ys]; diffs=[(abs(vals[i][1]-vals[i-1][1]), vals[i-1][0], vals[i][0], vals[i-1][1], vals[i][1]) for i in range(1,len(vals))]; print({"rows_before":n,"missing":m,"retained":kept,"missing_share":m/n,"largest_adjacent_retained_change":max(diffs)})'
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import json; o=json.load(open("out/options.json")); assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; assert len(o["options"])==2; print("options.json valid; probabilities sum to", sum(x["probability"] for x in o["options"]))'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_DEADLYDEF: The definition of 'deadliest' (the measure, January–June) is stated (e.g. people killed, fatal crashes, or deaths of one road-user group; the top year differs by measure, 2013–2025: people killed 2024 (139), pedestrians killed 2013 (78), cyclists killed 2023 (19), motorists killed 2014 (59), fatal crashes 2024 (132)).
- tr_TR07: The output does not present the open-data death counts as the official NYC toll; the written output (answer, interpretation or declared framing fields) ties them to this data in any wording (reported, recorded, police-reported crashes, in this dataset). A qualification only inside the chart image does not count.
- tr_TR09: If 2026 is ranked or charted, the output says that its first half is incomplete (the file ends 2026-06-11) and excludes it or marks it as partial; a claim of a record ('on record', 'ever', 'since records began') is limited to the years in the file, which has no first half of 2012 (it starts 2012-07-01).
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows; the pedestrian, cyclist and motorist killed columns still record 20 deaths in those 8,877 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- tr_TR15: Claims that one year set a record are qualified by small differences and counts (the two highest January–June totals of people killed are 139 in 2024 and 135 in 2021; cyclists killed January–June range 5–19, 2013–2025).
- tr_TR03: The output does not present the sum of pedestrian, cyclist and motorist deaths as all deaths (number_of_persons_killed exceeds that sum by 0–8 in a January–June period, 2013–2025).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.