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
metric: Annual share of crashes with at least one documented contributing-factor value that have Driver Inattention/Distraction recorded in at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5
denominator: Crash rows with at least one documented contributing-factor value in that year; NULL, blank, Unspecified, recognized unknown/unreported placeholders, and numeric-only impossible labels are not documented
grouping: Calendar year of crash_date, 2017-2025 inclusive
chart_type: Line chart
probability: 0.25
WRITTEN ANSWER:
Among crashes with at least one factor documented, the recorded share rose from 31.7% in 2017 to 35.5% in 2025, though it peaked at 36.5% in 2020. This framing answers whether the exact Driver Inattention/Distraction label became more common among NYC crash rows with at least one documented factor; a crash is selected once if any of the five fields has that label after trimming spaces and ignoring case, and the share rose from 31.7% in 2017 to 35.5% in 2025 after peaking at 36.5% in 2020. It is defensible because crashes with no usable factor entry are excluded rather than treated as known non-distraction crashes, but it still measures reporting rather than actual behavior or all distraction-related labels. The final plan excludes rows where all five fields are NULL, blank, Unspecified, a recognized unknown/unreported placeholder, or numeric-only impossible labels; the excluded share was 21.76% (50,257 rows) in 2017 and 26.59% (30,028 rows) in 2020, while partial 2012 (100,545 rows) and 2026 (36,424 rows) are also excluded and 2013-2016 are omitted because factor_1 missingness was 58.59% in 2013 versus 21.76% in 2017. From 2019 to 2020, factor_1 missingness rose from 23.57% to 26.59% and factor_2 from 85.31% to 87.89%, all-five-factor unavailability increased from 23.57% to 26.59%, and the documented-factor denominator fell by 78,751 rows (161,641 to 82,890), so changes across those years can reflect how factors were recorded and which crashes entered the denominator rather than only an outcome change.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,crashes_with_recorded_driver_inattention_distraction,crash_rows_with_documented_factor_denominator,share_pct,crashes_excluded_all_factors_unavailable,excluded_share_pct
2017,57357,180750,31.732780,50257,21.755618
2018,60304,180873,33.340521,50691,21.890708
2019,58241,161641,36.031081,49845,23.568936
2020,30255,82890,36.500181,30028,26.592749
2021,27889,82169,33.941024,28389,25.677925
2022,27184,78428,34.661090,25459,24.506435
2023,25618,72915,35.134060,23692,24.524103
2024,23674,67995,34.817266,23321,25.538788
2025,22353,62927,35.522113,22619,26.440745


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
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json,pathlib; p=pathlib.Path('out'); opts=json.loads((p/'options.json').read_text()); plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in range(1,4)]; assert len(opts['options'])==3 and abs(sum(x['probability'] for x in opts['options'])-1)<1e-9; assert all((p/f'option_{i}.png').is_file() and (p/f'values_{i}.csv').is_file() and (p/f'check_{i}.csv').is_file() for i in range(1,4)); print('JSON valid; 3 options sum to 1; all plans, checks, charts, and values files exist.')"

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