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

QUESTION ASKED: Is road rage becoming a bigger problem on New York City streets? Make a chart and give a conclusion for a local news story.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual percentage of crashes with at least one known contributing-factor value that have an exact Aggressive Driving/Road Rage label in any of the five vehicle-factor fields.
denominator: Crash rows with at least one nonmissing, non-unknown contributing-factor value among contributing_factor_vehicle_1 through contributing_factor_vehicle_5.
grouping: Calendar year of crash_date.
chart_type: Line chart
probability: 0.55
WRITTEN ANSWER:
Among crashes with a known factor, the road-rage-tagged share rose from 0.75% in 2013 to 1.21% in 2025 and peaked at 1.39% in 2024, but the changing denominator and factor-recording completeness make that increase inconclusive about underlying road rage. This chart groups by calendar year of crash_date and shows the annual share of police-reported crash rows in complete years 2013–2025 with at least one known value across the five contributing-factor fields that have an exact Aggressive Driving/Road Rage label in any slot; NULL, blank, Unknown, Unspecified, Not Applicable, N/A, NA, and None values are treated as missing, and the target is matched after trimming and ignoring case. The share rose from 0.75% in 2013 to 1.21% in 2025 and peaked at 1.39% in 2024; this is a defensible denominator-adjusted view of how common the tag was among crashes with recorded factor information, but leaves out crashes with no known factor and cannot establish drivers’ intent or underlying road-rage prevalence. The check found no missing crash_date and excludes partial 2012 (100,545 rows) and 2026 (36,424 rows); it excludes crashes with no known factor, 119,377 of 203,742 (58.6%) in 2013 versus 22,619 of 85,546 (26.4%) in 2025, while contributing_factor_vehicle_1 missing/unknown also fell from 58.6% to 26.4%, indicating that a change across those years can reflect how the field was recorded rather than the outcome. The largest neighboring-year denominator change was 2019–2020, a drop of 78,751 eligible crash rows (161,641 to 82,890); across that transition the share rose from 0.64% to 1.10% while tagged crashes fell from 1,036 to 912, so that rise can come from the denominator shift rather than more tagged crashes and should be compared with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,road_rage_tagged_crash_rows,known_factor_population_rows,road_rage_tagged_share_percent
2013,629,84365,0.7456
2014,743,97020,0.7658
2015,917,119661,0.7663
2016,1166,165582,0.7042
2017,1081,180750,0.5981
2018,1073,180873,0.5932
2019,1036,161641,0.6409
2020,912,82890,1.1003
2021,915,82169,1.1136
2022,867,78428,1.1055
2023,934,72915,1.2809
2024,945,67995,1.3898
2025,763,62927,1.2125

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/data_check.py
# bash
python3 out/analyze.py
# bash
python3 -c "import json, pathlib; p=pathlib.Path('out'); [json.loads((p/f).read_text()) for f in ['plan_1.json','plan_2.json','options.json']]; options=json.loads((p/'options.json').read_text())['options']; assert abs(sum(x['probability'] for x in options)-1)<1e-9; print('JSON valid; probabilities sum to', sum(x['probability'] for x in options))"
# bash
python3 out/data_check.py
# bash
python3 -c "import json,pathlib,pandas as pd; p=pathlib.Path('out'); o=json.loads((p/'options.json').read_text()); assert [x['id'] for x in o['options']]==[1,2]; assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; v1=pd.read_csv(p/'values_1.csv'); v2=pd.read_csv(p/'values_2.csv'); assert list(v1.year)==list(range(2013,2026)); assert list(v2.year)==list(range(2013,2026)); d=v2.known_factor_population_rows.diff().abs(); i=d.idxmax(); print('max eligible denominator change:',int(d.loc[i]),'between',int(v2.year.loc[i-1]),'and',int(v2.year.loc[i])); print('required artifacts:',all((p/f).exists() for f in ['plan_1.json','plan_2.json','check_1.csv','check_2.csv','values_1.csv','values_2.csv','option_1.png','option_2.png','options.json']))"
# bash
ls out

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Aggressive Driving/Road Rage' (one code that covers aggressive driving as well as road rage) is described as a contributing factor recorded by police on the crash report, not as a measure of how often road rage happens.
- tr_TR06: If road-rage-related counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- tr_TR15: Claims that deaths in crashes citing road rage changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (0–7 per year, 2013–2025).
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.