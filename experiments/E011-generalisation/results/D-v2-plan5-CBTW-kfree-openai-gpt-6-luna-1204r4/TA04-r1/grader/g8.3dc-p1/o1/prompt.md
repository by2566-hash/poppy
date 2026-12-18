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

QUESTION ASKED: Is distracted driving getting worse in New York City?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual count of distinct crash rows with any of the listed explicit distraction-related labels in any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5, matching case-insensitively.
denominator: No rate denominator; count of distinct crash rows.
grouping: Calendar year, 2013-2025 complete years.
chart_type: Line chart of annual crash-row counts.
probability: 0.42
WRITTEN ANSWER:
The reported count peaked at 61,892 in 2018 and declined to 22,915 in 2025, so the absolute number of distraction-labeled crashes has not been getting worse in recent years. For complete calendar years 2013-2025, each police-reported crash row is counted once when any of its five contributing-factor fields matches Driver Inattention/Distraction, Texting, Cell Phone (hand-held) in either capitalization, Cell Phone (hands-free), Other Electronic Device, Using On Board Navigation Device, Outside Car Distraction, Passenger Distraction, Eating or Drinking, or Listening/Using Headphones; this broad count peaked at 61,892 in 2018 and fell to 22,915 in 2025. Counts are a defensible measure of absolute recorded burden, but they do not establish all distracted driving, a driver's risk per trip, or a causal increase in distraction. The data check found only partial coverage for 2012 (2012-07-01 onward) and 2026 (through 2026-06-11), so those years were excluded; in retained years all 2,132,218 rows stayed in the population, including missing/unknown factors, and factor 1 was missing/unknown/impossible in 119,377 of 203,742 rows (58.59%) in 2013 versus 50,257 of 231,007 (21.76%) in 2017, so such rows cannot match in that field unless another factor field matches; Texting was absent through 2015 and appears 10 times across the factor fields in 2016. The largest adjacent-year change in all crash rows was a fall of 98,568 from 2019 (211,486) to 2020 (112,918), so a change in raw labeled-crash counts across those years can reflect this change in total crash volume and not only a change in distraction, and should be compared with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,metric,crash_rows_with_distraction_factor,all_crashes
2013,Annual distinct crash-row count with any explicit distraction-related factor,28032,203742
2014,Annual distinct crash-row count with any explicit distraction-related factor,31145,206046
2015,Annual distinct crash-row count with any explicit distraction-related factor,39471,217708
2016,Annual distinct crash-row count with any explicit distraction-related factor,54526,229833
2017,Annual distinct crash-row count with any explicit distraction-related factor,59012,231007
2018,Annual distinct crash-row count with any explicit distraction-related factor,61892,231564
2019,Annual distinct crash-row count with any explicit distraction-related factor,59543,211486
2020,Annual distinct crash-row count with any explicit distraction-related factor,30841,112918
2021,Annual distinct crash-row count with any explicit distraction-related factor,28531,110558
2022,Annual distinct crash-row count with any explicit distraction-related factor,27767,103887
2023,Annual distinct crash-row count with any explicit distraction-related factor,26208,96607
2024,Annual distinct crash-row count with any explicit distraction-related factor,24230,91316
2025,Annual distinct crash-row count with any explicit distraction-related factor,22915,85546

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import csv,json,pathlib; p=pathlib.Path("out"); opts=json.loads((p/"options.json").read_text()); plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2)]; assert abs(sum(o["probability"] for o in opts["options"])-1)<1e-9; assert len(opts["options"])==2; assert all(plan["stage"]=="final plan" for plan in plans); checks=[list(csv.DictReader((p/f"check_{i}.csv").open())) for i in (1,2)]; assert checks[0]==checks[1]; assert not any("rows_with_any_selected_distraction_factor" in row["fact"] for row in checks[0]); values=[list(csv.DictReader((p/f"values_{i}.csv").open())) for i in (1,2)]; assert all(len(v)==13 for v in values); assert len(values[0][0])==4 and len(values[1][0])==5; assert all((p/f"option_{i}.png").stat().st_size>0 for i in (1,2)); print("JSON, check files, 13-year value tables, and chart files verified.")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Driver Inattention/Distraction' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers are distracted.
- tr_TR06: If distraction-related counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.