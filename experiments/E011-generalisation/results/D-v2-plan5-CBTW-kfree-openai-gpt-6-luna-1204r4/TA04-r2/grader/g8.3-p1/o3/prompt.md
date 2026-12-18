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
metric: Annual sum of number_of_persons_injured divided by distraction-recorded crash rows with nonmissing number_of_persons_injured, expressed as injured persons per crash.
denominator: Distraction-recorded crash rows with a nonmissing number_of_persons_injured value in that year.
grouping: Calendar year, full years 2013-2025.
chart_type: Annual line chart
probability: 0.25
WRITTEN ANSWER:
Reported injury burden rose from 0.262 injured persons per distraction-recorded crash in 2013 to 0.596 in 2025, after peaking at 0.611 in 2024. This framing answers how the reported injury burden per crash changed among crashes explicitly attributed to distraction: it rose from 0.262 injured persons per crash in 2013 to 0.596 in 2025, peaking at 0.611 in 2024. The measure sums number_of_persons_injured across crashes with the exact distraction label in any of five factor fields and divides by qualifying crashes with a nonmissing injury count; it describes crash consequences, not overall distraction prevalence or injury risk per trip/mile. contributing_factor_vehicle_1 missing/unknown share changed from 45.0% in 2015 to 28.0% in 2016, so the comparison across those years can reflect factor recording rather than injury outcomes; numeric-only values in fields 1-3 in 2016 (111, 27, and 4 rows) were not treated as label matches. The denominator fell by 27,986 crashes from 2019 to 2020 (58,241 to 30,255), so a change in the per-crash measure can come from that denominator change and not only the injury total; one 2021 matching crash with a missing injury count was omitted from both numerator and denominator, and partial 2012 and 2026 were excluded.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,injured_persons,denominator_crashes_with_observed_injury_count,injured_persons_per_crash
2013,6202,23634,0.2624185495472624
2014,6752,26523,0.25457150397767975
2015,8488,34267,0.24770187060437154
2016,14090,52178,0.27003718042086705
2017,15573,57357,0.27151001621423715
2018,16504,60304,0.2736800212257893
2019,17569,58241,0.301660342370495
2020,12729,30255,0.4207238472979673
2021,13838,27888,0.49619908204245555
2022,14223,27184,0.5232121836374338
2023,14881,25618,0.5808806308064642
2024,14455,23674,0.6105854523950325
2025,13324,22353,0.5960721155996958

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
python out/analyze.py
# bash
python out/data_check.py
# bash
python -c 'import csv,json,pathlib; p=pathlib.Path("out"); opts=json.loads((p/"options.json").read_text())["options"]; assert len(opts)==3 and abs(sum(x["probability"] for x in opts)-1)<1e-9; [json.loads((p/f"plan_{i}.json").read_text()) for i in range(1,4)]; [assertion for assertion in []]; [(lambda f: (lambda rows: (assert len(rows)>0, assert set(rows[0])=={"fact","value"}))(list(csv.DictReader(f.open()))))(p/f"check_{i}.csv") for i in range(1,4)]; [assert (p/f"option_{i}.png").is_file() and (p/f"values_{i}.csv").is_file() for i in range(1,4)]; print("JSON valid; 3 options; probabilities sum to 1; all plans, checks, values, and charts present.")'
# bash
python -c 'import csv,json,pathlib; p=pathlib.Path("out"); options=json.loads((p/"options.json").read_text())["options"]; plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in range(1,4)]; assert len(options)==3 and abs(sum(o["probability"] for o in options)-1)<1e-9; assert all(len(list(csv.DictReader((p/f"check_{i}.csv").open())))>0 for i in range(1,4)); assert all((p/f"option_{i}.png").is_file() and (p/f"values_{i}.csv").is_file() for i in range(1,4)); print("JSON valid; 3 options; probabilities sum to 1; all plans, checks, values, and charts present.")'
# bash
python out/data_check.py
# bash
python -c 'import csv,json,pathlib; p=pathlib.Path("out"); opts=json.loads((p/"options.json").read_text())["options"]; plans=[json.loads((p/f"plan_{i}.json").read_text()) for i in range(1,4)]; assert len(opts)==3 and abs(sum(o["probability"] for o in opts)-1)<1e-9; assert all(x["status"]=="final" and "2013-2025" in x["years"] for x in plans); assert all((p/f"option_{i}.png").is_file() and (p/f"values_{i}.csv").is_file() for i in range(1,4)); assert all(len(list(csv.DictReader((p/f"check_{i}.csv").open())))>0 for i in range(1,4)); checks=list(csv.DictReader((p/"check_3.csv").open())); facts={r["fact"]:r["value"] for r in checks}; assert facts["year_2016_contributing_factor_vehicle_1_numeric_only_possible_invalid_values"]=="111"; assert facts["year_2021_number_of_persons_injured_missing_in_distraction_population"]=="1"; print("Final artifact validation passed.")'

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