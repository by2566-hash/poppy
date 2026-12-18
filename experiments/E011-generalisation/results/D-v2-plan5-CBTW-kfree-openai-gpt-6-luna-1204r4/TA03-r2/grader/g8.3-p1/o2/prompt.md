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
metric: Annual percentage of crash rows with exact value 'Unsafe Speed' in any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5.
denominator: All police-reported NYC motor vehicle crash rows in that calendar year; numerator is the subset with exact 'Unsafe Speed' in any of the five factor fields.
grouping: Calendar year of crash_date, 2013-2025.
chart_type: line chart
probability: 0.55
WRITTEN ANSWER:
The share with 'Unsafe Speed' recorded rose from 0.11% in 2013 to 3.89% in 2025, but it is a share of reported crashes and its rise is confounded by recording changes and a much smaller crash-row denominator. This share chart answers what proportion of all NYC police-reported motor vehicle crash rows in each complete calendar year 2013-2025 had the exact factor 'Unsafe Speed' in any of the five contributing-factor fields: it increases from 0.11% in 2013 to 3.89% in 2025, with a 4.49% high in 2023. Comparing shares is defensible because it adjusts the recorded-speeding count for annual crash-row volume, but it cannot measure speeding outside crashes or normalize for trips, miles, or road users. The denominator fell by 98,568 rows from 2019 (211,486) to 2020 (112,918), while the share rose from 1.65% to 3.27%, so that increase can come from the smaller denominator and not only the numerator; additionally, factor 1 missing/unknown/impossible share fell from 45.04% in 2015 to 28.00% in 2016 as its 'Unsafe Speed' entries rose from 273 to 3,198, so I retained those rows in the denominator and counted only an exact 'Unsafe Speed' match in the numerator, disclosing the recording change. I excluded 36,424 rows from partial 2026 (coverage only January 1-June 11) and kept the complete 2013-2025 years.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,all_crashes,speeding_recorded_crashes,speeding_recorded_percent
2013,203742,216,0.10601643254704478
2014,206046,292,0.1417159275113324
2015,217708,338,0.15525382622595402
2016,229833,3803,1.6546797022185675
2017,231007,4304,1.8631470042033356
2018,231564,3901,1.6846314625762207
2019,211486,3492,1.6511731272992065
2020,112918,3689,3.266972493313732
2021,110558,4452,4.026845637583892
2022,103887,4080,3.9273441335297004
2023,96607,4333,4.48518223317151
2024,91316,3923,4.296070787156687
2025,85546,3326,3.887966707969981

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls && mkdir out
# bash
./.bin/python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json,csv,pathlib; p=pathlib.Path('out'); opts=json.loads((p/'options.json').read_text()); plans=[json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; assert len(opts['options'])==2 and all(x['final_plan'] for x in plans); rows1=list(csv.DictReader((p/'values_1.csv').open())); rows2=list(csv.DictReader((p/'values_2.csv').open())); assert len(rows1)==len(rows2)==13 and rows1[-1]['speeding_recorded_crashes']=='3326' and rows2[-1]['speeding_recorded_percent'].startswith('3.8879'); assert all((p/f'option_{i}.png').is_file() and (p/f'check_{i}.csv').is_file() for i in (1,2)); print('JSON, plans, 13-year plotted values, checks, and charts validated.')"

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