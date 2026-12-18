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
metric: 100 times distinct crashes with at least one of the five contributing-factor fields equal to 'Driver Inattention/Distraction' divided by crashes with at least one recognized contributing-factor category.
denominator: Crash rows with at least one recognized category in contributing_factor_vehicle_1 through contributing_factor_vehicle_5; NULL, blank, Unspecified/unknown/not-reported labels, and unexpected numeric values are not recognized.
grouping: Calendar year of crash_date; complete calendar years 2013-2025.
chart_type: Line chart
probability: 0.3
WRITTEN ANSWER:
Among crashes with a recognized contributing-factor entry, the distraction-tagged share rose from 28.0% in 2013 to 35.5% in 2025, peaking at 36.5% in 2020. For complete years 2013-2025, this framing counts each crash once in the numerator when any of its five fields exactly says 'Driver Inattention/Distraction' and divides by crashes with at least one recognized factor category; NULL, blank, Unspecified/unknown/not-reported labels and unexpected numeric codes are unusable, and the share rises from 28.0% in 2013 to 35.5% in 2025 after a 36.5% peak in 2020. This is a defensible estimate of the distraction-tagged portion of crashes whose factors were classified, but it leaves unanswered distraction prevalence outside reported crashes and is conditional on factor reporting. It excludes crashes with no recognized factor entry (119,377 of 203,742 rows in 2013 and 22,619 of 85,546 in 2025) and excludes partial 2012 (100,545 rows, July-December only) and partial 2026 (36,424 rows through June 11); in 2016, numeric codes occurred in slots 1-3 (111, 27 and 4 rows respectively) and are treated as unusable. The recognized-factor denominator fell by 78,751 rows from 161,641 in 2019 to 82,890 in 2020, so the share change across those years can come from this denominator change rather than the outcome; factor_vehicle_1 missingness also fell from 45.0360% in 2015 to 27.9555% in 2016 while its selected-value count rose from 32,034 to 49,283, so coding/reporting differences may also affect comparisons.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,distraction_factor_crashes,recognized_factor_crashes,share_of_recognized_pct
2013,23634,84365,28.013987
2014,26523,97020,27.337662
2015,34267,119661,28.636732
2016,52178,165485,31.530350
2017,57357,180750,31.732780
2018,60304,180873,33.340521
2019,58241,161641,36.031081
2020,30255,82890,36.500181
2021,27889,82169,33.941024
2022,27184,78428,34.661090
2023,25618,72915,35.134060
2024,23674,67995,34.817266
2025,22353,62927,35.522113

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
./.bin/python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import json; from pathlib import Path; p=Path("out"); o=json.loads((p/"options.json").read_text()); plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in (1,2,3)]; print("options",len(o["options"]),"probability_sum",sum(x["probability"] for x in o["options"])); print("plans",[x["final_plan"]["years"] for x in plans]); print("required_outputs",all((p/f"{name}_{i}.{ext}").exists() for i in (1,2,3) for name,ext in (("check","csv"),("values","csv"),("option","png"))))'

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