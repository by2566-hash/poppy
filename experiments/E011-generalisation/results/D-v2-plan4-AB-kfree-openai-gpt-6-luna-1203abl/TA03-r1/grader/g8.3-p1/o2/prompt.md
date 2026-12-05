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

QUESTION ASKED: Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual share of eligible crash rows with at least one contributing_factor_vehicle_1 through contributing_factor_vehicle_5 equal to Unsafe Speed after trimming and case normalization
denominator: Crash rows in that year with at least one usable contributing-factor category among the five fields
grouping: Calendar year derived from crash_date
chart_type: Line chart
probability: 0.55
WRITTEN ANSWER:
Only partly: Unsafe Speed was recorded in 0.26% of eligible crash rows in 2013 and 5.29% in 2025, with a peak of 5.94% in 2023. Only partly; this chart answers what share of crashes with at least one usable contributing-factor entry cited Unsafe Speed, with 0.26% in 2013, 5.29% in 2025, and a peak of 5.94% in 2023. This share is defensible because its denominator is limited to crashes with at least one usable factor, but it measures recorded attribution rather than every speeding event, speed exposure, or a causal trend; the sharp 2015–2016 discontinuity could also reflect reporting or classification changes that this data cannot distinguish. The final plan excludes 695,002 of 2,132,218 crash rows (32.6%) because all five fields are missing, empty, or unknown/default; it retains eligible rows despite frequently absent secondary slots (vehicle_2 is missing/unknown in 1,149,338 of 1,437,216 eligible rows) and excludes partial 2026 (36,424 rows through June 11). The eligible denominator fell by 78,751 rows between neighboring years 2019 (161,641) and 2020 (82,890), so a rise or fall in the share across those years can partly come from the denominator change rather than the outcome alone, and should be compared with caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,unsafe_speed_crash_rows,eligible_crash_rows,share_pct
2013,216,84365,0.25603034433710664
2014,292,97020,0.3009688723974438
2015,338,119661,0.28246462924428173
2016,3803,165582,2.296747230979213
2017,4304,180750,2.38118948824343
2018,3901,180873,2.1567619268768694
2019,3492,161641,2.1603429822879097
2020,3689,82890,4.4504765351670885
2021,4452,82169,5.418101717192616
2022,4080,78428,5.202223695618911
2023,4333,72915,5.942535829390386
2024,3923,67995,5.769541878079271
2025,3326,62927,5.285489535493508

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls -la
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import csv,json,math,pathlib; p=pathlib.Path("out"); plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2)]; opts=json.loads((p/"options.json").read_text()); assert len(opts["options"])==2; assert abs(sum(x["probability"] for x in opts["options"])-1)<1e-9; assert all(x["status"]=="final" for x in plans); v1=list(csv.DictReader((p/"values_1.csv").open())); v2=list(csv.DictReader((p/"values_2.csv").open())); assert [int(x["year"]) for x in v1]==list(range(2013,2026)); assert [int(x["year"]) for x in v2]==list(range(2013,2026)); assert all(int(a["unsafe_speed_crash_rows"])==int(b["unsafe_speed_crash_rows"]) for a,b in zip(v1,v2)); assert all(math.isclose(float(r["share_pct"]),int(r["unsafe_speed_crash_rows"])/int(r["eligible_crash_rows"])*100) for r in v2); assert all((p/f"option_{i}.png").stat().st_size>0 for i in (1,2)); print("JSON, years, numerator agreement, shares, and charts validated")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Unsafe Speed' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers speed.
- tr_TR06: If speed-related counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.