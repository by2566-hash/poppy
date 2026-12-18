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
metric: Annual percentage of crashes with at least one recognized, non-Unspecified contributing-factor entry that have Driver Inattention/Distraction recorded in any of the five factor fields.
denominator: Crash rows in that calendar year with at least one factor value, after trimming and case-folding, in the recognized factor-label set other than Unspecified.
grouping: Calendar year of crash_date.
chart_type: line chart
probability: 0.3
WRITTEN ANSWER:
This data cannot determine whether actual distracted driving is getting worse; among crashes with a usable factor, recorded distraction attributions were 28.01% in 2013, peaked at 36.58% in 2020, and were 35.61% in 2025. This data answers the question only partly: it cannot establish whether actual distracted driving is worsening, but among NYC police-reported crashes with a usable factor the recorded distraction share was 28.01% in 2013, peaked at 36.58% in 2020, and was 35.61% in 2025. A usable entry is a recognized factor category other than Unspecified after trimming and case-folding, the numerator counts a crash once if any such entry is Driver Inattention/Distraction, and years are complete calendar years 2013–2025; this is defensible for comparing attribution among reports with classified factors. It leaves actual behavior and crashes without usable factors unanswered; 2012 (100,545 rows) and 2026 (36,424 rows) are partial and excluded, 697,000 of 2,132,218 complete-year crashes have no usable factor and are excluded, and the usable-factor denominator fell by 78,708 between 2019 and 2020 (161,425 to 82,717), so a share change can arise from this population shift. Individual missing/unknown field counts for slots 1–5 are 695,002/1,844,340/2,121,456/2,130,140/2,131,639, including Unspecified defaults of 687,036/1,495,174/144,122/33,484/9,198, with 2,074/77/5/0/0 unrecognized values (counts can overlap); I exclude a crash only when all five slots lack a usable factor and do not treat those entries as evidence of no distraction.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,total_crashes,distraction_attributed_crashes,crashes_with_known_factor,distraction_crashes_with_known_factor,percent_all_crashes,percent_known_factor_crashes
2013,203742,23634,84365,23634,11.599965,28.013987
2014,206046,26523,97020,26523,12.872368,27.337662
2015,217708,34267,119661,34267,15.739890,28.636732
2016,229833,52178,165276,52178,22.702571,31.570222
2017,231007,57357,180514,57357,24.829118,31.774267
2018,231564,60304,180640,60304,26.042045,33.383525
2019,211486,58241,161425,58241,27.538939,36.079294
2020,112918,30255,82717,30255,26.793780,36.576520
2021,110558,27889,81983,27889,25.225673,34.018028
2022,103887,27184,78255,27184,26.166893,34.737716
2023,96607,25618,72736,25618,26.517747,35.220524
2024,91316,23674,67849,23674,25.925358,34.892187
2025,85546,22353,62777,22353,26.129802,35.606990

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/analyze.py
# bash
python out/analyze.py
# bash
python out/data_check.py
# bash
python out/analyze.py
# bash
python -c "import json,pathlib; p=pathlib.Path('out'); files=[*p.glob('plan_*.json'),p/'options.json']; [json.loads(f.read_text()) for f in files]; print('JSON valid:', ', '.join(f.name for f in files))"
# bash
python -c "import json,pathlib; p=pathlib.Path('out'); files=[*sorted(p.glob('plan_*.json')),p/'options.json']; [(json.loads(f.read_text()), print(f.name, 'valid')) for f in files]"
# bash
python out/analyze.py
# bash
python -c "import json,pathlib,pandas as pd; p=pathlib.Path('out'); o=json.loads((p/'options.json').read_text()); assert len(o['options'])==3; assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; assert all((p/f'option_{x[\"id\"]}.png').exists() and (p/f'values_{x[\"id\"]}.csv').exists() for x in o['options']); d=[pd.read_csv(p/f'values_{i}.csv') for i in (1,2,3)]; assert all(len(x)==13 and x.year.min()==2013 and x.year.max()==2025 for x in d); assert d[0].distraction_attributed_crashes.max()==60304 and d[0].loc[d[0].year.eq(2025),'distraction_attributed_crashes'].iloc[0]==22353; assert round(d[1].percent_all_crashes.max(),2)==27.54; assert round(d[2].percent_known_factor_crashes.max(),2)==36.58; checks=[pd.read_csv(p/f'check_{i}.csv').set_index('fact').value.to_dict() for i in (1,2,3)]; assert checks[0]['largest_adjacent_change_all_crash_rows_before_after_delta']=='211486,112918,-98568'; assert checks[2]['largest_adjacent_change_known_factor_rows_before_after_delta']=='161425,82717,-78708'; print('Validated JSON, probabilities, 13 annual rows per option, reported chart values, and denominator checks.')"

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