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
metric: Annual percentage of all dated police-reported crash rows with Driver Inattention/Distraction recorded in at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5
denominator: All crash rows with a non-NULL crash_date in that calendar year, including rows whose contributing-factor fields are uninformative
grouping: Calendar year of crash_date, 2013–2025
chart_type: Line chart
probability: 0.55
WRITTEN ANSWER:
This data can answer only partly: crashes coded Driver Inattention/Distraction were 11.60% of dated NYC crash rows in 2013, peaked at 27.54% in 2019, and were 26.13% in 2025. This data can answer only partly: for each calendar year, the chart shows the percentage of all dated police-reported NYC crash rows with Driver Inattention/Distraction in any of the five contributing-factor slots, a defensible measure of recorded coding share, not actual distracted-driving prevalence, exposure-adjusted risk, or causation. The share was 11.60% in 2013, peaked at 27.54% in 2019, and was 26.13% in 2025. The 2019–2020 denominator fell by 98,568 crash rows (211,486 to 112,918), the largest neighboring-year change in 2013–2025; across those years a rise or fall in the share can come from this denominator change and not from the outcome, so compare them with caution. The final series excludes partial-date years 2012 (100,545 rows, July–December) and 2026 (36,424 rows, January–June); in the initial 2012–2026 check, 764,845 of 2,269,187 dated rows (33.7%) had no informative factor slot, while missing/unknown/default-unspecified counts for slots 1–5 were 764,845, 1,967,494, 2,257,818, 2,267,006, and 2,268,582, respectively; those rows stay in the denominator but cannot qualify for the numerator without an explicit code, no rows are excluded as impossible labels because the schema provides no allowed-value codebook, and full-year date extents do not guarantee complete reporting.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,population_crashes,distraction_coded_crashes,share_percent
2013,203742,23634,11.599965
2014,206046,26523,12.872368
2015,217708,34267,15.739890
2016,229833,52178,22.702571
2017,231007,57357,24.829118
2018,231564,60304,26.042045
2019,211486,58241,27.538939
2020,112918,30255,26.793780
2021,110558,27889,25.225673
2022,103887,27184,26.166893
2023,96607,25618,26.517747
2024,91316,23674,25.925358
2025,85546,22353,26.129802


CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py
# bash
python3 -c "import json, pathlib; root=pathlib.Path('out'); opts=json.loads((root/'options.json').read_text()); plans=[json.loads((root/f'plan_{i}.json').read_text()) for i in (1,2)]; assert len(opts['options'])==2 and abs(sum(o['probability'] for o in opts['options'])-1)<1e-9; assert all(p['status']=='final plan after data check' for p in plans); assert all((root/f'option_{i}.png').is_file() and (root/f'values_{i}.csv').is_file() and (root/f'check_{i}.csv').is_file() for i in (1,2)); print('Validated options JSON, final plans, and all chart/value/check outputs.')"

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