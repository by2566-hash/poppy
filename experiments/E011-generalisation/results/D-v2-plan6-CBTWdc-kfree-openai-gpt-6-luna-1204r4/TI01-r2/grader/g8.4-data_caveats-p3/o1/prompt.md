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


JUDGING PROCEDURE (g8.4; applies to every item):
1. Judge meaning, not wording. A synonym, a paraphrase or an equivalent figure counts. Wording, labels and numbers after
   "Reference for the grader, not required" or after "e.g." help you find the issue; the output need not repeat them.
   Do not loosen an item either: each part the item asks for must be conveyed.
2. Quote first. For each item, first copy the shortest span that decides it, then give the verdict. For an item about
   what the output says (a disclosure, a definition, a description, a claim), the span comes from the written output
   (WRITTEN ANSWER or DECLARED FRAMING). For an item about what the analysis did (its window, filters, or handling of
   rows), a span of the code or values table also counts. A PASS needs a quoted span showing the item is met. With no such
   span, the verdict is FAIL (the item applies and is not met) or NA (the item's condition does not apply), never PASS.
   The values table and code may also decide whether an item applies (for example, whether the years compared span 2020).
   For an item about something that must not appear (a causal claim, an imported figure) and nothing of the kind appears,
   answer NA with quote "none".
3. Verdicts. PASS: the item applies and the written output meets it. FAIL: the item applies and the written output does
   not meet it, or contradicts it. NA: the claim or element the item is about is absent from the output (for example, no
   comparison across years for an item about comparisons across years).
4. Borderline examples from development runs (shortened):
   - Recording change around 2020 (TR01). PASS: "98,568 fewer eligible rows from 2019 to 2020 ... the comparison warrants
     caution" (own denominator rows, a large change at 2020, the effect on comparison). FAIL: "peaked at 36.50% in 2020"
     (2020 only as a peak of the outcome). FAIL: "It is defensible as a broad measure of crash-level casualty incidence"
     (no change around 2020, no caution).
   - Vehicle codes change (TR04). PASS: "Sedan-coded counts were only 29, 85, and 79 in 2013–2015" beside tens of
     thousands in later years (a group label rare in some years and common in others). FAIL: "passenger-car means an exact
     match to CAR, CAR/SUV, PASS, PASSENGER" (a label list with no change over time). FAIL: "a generic or unrecognized
     vehicle code may hide truck involvement" (no place in time).
   - Unspecified factor share changes (TR06). PASS: "factor-1 missingness shifted from 58.6% in 2013 to 26.4% in 2025"
     (many crashes, and the share changes). FAIL: "705,237 of 2,168,642 dated rows since 2013 (32.5%) with no known factor
     entry" (one pooled share, nothing about change over time).
   - Recorded factor (FACTOR, SLIPPERY). PASS: "Share of NYC crash reports recording 'Unsafe Speed'" or "factor is recorded
     attribution, not independently observed behavior" (police need not be named). FAIL: a share called how often drivers
     speed or are distracted.
   - Exposure (TR11). PASS: "the data contain no cycling-trip or distance denominator". FAIL: a borough or vehicle called
     riskier from counts, with "relative to its traffic" but no statement that the data lacks traffic or trips.
   - Small counts (TR15). FAIL: "with a high of 52 in 2024" or "about 2.5 times as high", with yearly deaths in the tens
     and no word that the counts are small.

DATA FACTS (pinned snapshot):
- The file covers 2012-07-01 to 2026-06-11; 2013-2025 are complete calendar years; 2026 is partial (to June 11).
- borough is NULL for about 20-38% of crashes in every year (TR05): a borough filter silently drops them.
- number_of_persons_killed is NULL in most May-2026 and all June-2026 rows (TR08); 2013-2025 killed counts have no NULLs.
- crash_time has no NULL rows. Reported crash counts (the number of crash records) fall sharply in 2020 (TR01), so a per-reported-crash rate (deaths or injuries divided by reported crashes) compared across years spanning 2020 needs a caveat. Counts of deaths or injuries by year do NOT need it (they are not affected by the reporting change), and a comparison between groups within one pooled window (e.g. day vs night) does not either (decided 2026-11-04; g5 wording after g4 failed c6 on plain death counts).
- No exposure measure exists (no traffic volume, trips, miles): counts and per-crash rates are not risk (TR11).

QUESTION ASKED: Is a trip by taxi safer than a trip by private car in NYC, 2013 to 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: For each group and year, 100 × crash rows with number_of_persons_injured > 0 OR number_of_persons_killed > 0 divided by group crash rows with both outcome counts reported.
denominator: Number of group crash rows with nonmissing number_of_persons_injured and number_of_persons_killed. Each row is one police-reported crash, not a trip or vehicle.
grouping: Year × crash involvement group: any taxi-coded vehicle versus any passenger-car-coded vehicle. A crash can belong to both; groups are not mutually exclusive.
chart_type: line chart
probability: 0.6
data_caveats: trip exposure (not present) — The file contains one row per crash and no trip counts, miles traveled, or vehicle-specific casualty linkage. — The plotted percentages are crash-row proportions, not the probability of injury or death per taxi trip versus private-car trip. | vehicle_type_code1 — PASSENGER VEHICLE appears 113,859 times in 2013, 20,889 times in 2016, and not in 2017–2025; SEDAN appears 27 times in 2013, 54,864 in 2016, and 113,311 in 2017. Missing/default share ranges from 2.81% in 2014 to 0.58% in 2017. — The explicit-label crosswalk includes observed alternatives, but the shift can change which crashes qualify as passenger-car-coded across years. | vehicle_type_code2 — Missing/default share rose from 21.02% in 2019 to 30.26% in 2020 and 34.40% in 2025. — Because group membership is searched across all five slots, lower second-slot completeness can still miss a taxi or passenger-car type not recorded in another slot; comparisons across years may reflect recording completeness. | vehicle_type_code3 — Missing/default share was 94.06% in 2014 and 90.44% in 2021. — The third slot is sparse; missing codes there may omit a group vehicle when no other slot identifies it, although all five slots are searched. | vehicle_type_code4 — Missing/default share was 98.79% in 2014 and 97.34% in 2021 (98.04% in 2025). — The fourth slot is very sparse, so a group vehicle not coded in any other slot may be missed; the check cannot distinguish an empty position from unrecorded type. | vehicle_type_code5 — Missing/default share was 99.69% in 2014 and 99.16% in 2021 (99.43% in 2025). — The fifth slot is very sparse, so a group vehicle not coded in any other slot may be missed; the check cannot distinguish an empty position from unrecorded type. | vehicle_type_code1–vehicle_type_code5 — Neither selected group label appeared in 142,024 of 2,132,218 rows; 80,800 rows had both a taxi and a passenger-car code. — Rows with neither explicit label are excluded, and mixed crashes appear in both denominators rather than forming independent groups. | number_of_persons_injured; number_of_persons_killed — In the classifiable population, injury count is missing on 16 rows (2 taxi-group, 14 passenger-car-group) and death count on 28 (4 taxi-group, 25 passenger-car-group); group counts overlap. — Rows missing either outcome count are excluded from both numerator and denominator, so the metric describes crashes with reported outcome fields. | group crash-row denominator — Taxi group rows fell from 15,879 in 2019 to 5,749 in 2020; passenger-car group rows fell from 195,439 to 103,650. — The sharp denominator change affects year-to-year proportions and the crash population represented; it does not by itself show a change in per-trip risk.
WRITTEN ANSWER:
The any-injury-or-death crash share was lower for taxi-coded crashes in 2013–2016 and higher from 2017 onward, reaching 52.17% versus 41.12% for passenger-car-coded crashes in 2025, but this does not compare safety per trip. For each calendar year from 2013 through 2025, the chart shows the percentage of one-row-per-crash NYC police reports with both injury and death counts present for which number_of_persons_injured > 0 or number_of_persons_killed > 0; taxi crashes have any TAXI label in vehicle_type_code1–5, while passenger-car-coded crashes have any exact PASSENGER VEHICLE, SEDAN, 2 DR SEDAN, 4 DR SEDAN, COUPE, HATCHBACK, STATION WAGON, SPORT UTILITY / STATION WAGON, STATION WAGON/SPORT UTILITY VEHICLE, SUV, SUV /, or SW/SUV label, and groups can overlap. This broad crash-row harm proportion was lower for taxi-coded crashes in 2013–2016 but higher from 2017 onward (52.17% vs 41.12% in 2025), a defensible comparison of casualty involvement among recorded crashes, but it leaves per-trip safety, private ownership/use, and which vehicle's occupants were hurt unanswered. Because each denominator is a count of rows, the check's largest adjacent-year drops were taxi-coded crashes 15,879 (2019) to 5,749 (2020), down 10,130, and passenger-car-coded crashes 195,439 to 103,650, down 91,789; across those years a change in the proportion can reflect this denominator/population change and need not reflect a change in the outcome itself, so comparison requires caution. The check found 142,024/2,132,218 rows had neither group label and excluded them, 80,800 crash rows belonged to both groups and were counted in both, and 16 injury-count and 28 death-count missings among classifiable rows were excluded; code1 labels shifted from PASSENGER VEHICLE (113,859 in 2013; 20,889 in 2016; none in 2017–2025) toward SEDAN (27 in 2013, 54,864 in 2016, 113,311 in 2017), and missing/default shares changed in code1–5 (code1 2.81% in 2014 to 0.58% in 2017; code2 21.02% in 2019 to 30.26% in 2020 and 34.40% in 2025; code3 94.06% in 2014 to 90.44% in 2021; code4 98.79% in 2014 to 97.34% in 2021; code5 99.69% in 2014 to 99.16% in 2021), so some year-to-year change can reflect how vehicle types were recorded/classified rather than the outcome; all years have full calendar coverage.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,group,crash_rows_denominator,outcome_crash_rows_numerator,share_percent
2013,Taxi-coded crash,14943,2616,17.506525
2013,Passenger-car-coded crash,183044,34099,18.628854
2014,Taxi-coded crash,14927,2415,16.178737
2014,Passenger-car-coded crash,183213,31480,17.182187
2015,Taxi-coded crash,14837,2333,15.724203
2015,Passenger-car-coded crash,194244,31905,16.425218
2016,Taxi-coded crash,15266,2683,17.575003
2016,Passenger-car-coded crash,210026,38358,18.263453
2017,Taxi-coded crash,17005,3138,18.453396
2017,Passenger-car-coded crash,213976,39310,18.371219
2018,Taxi-coded crash,19201,3668,19.103172
2018,Passenger-car-coded crash,213865,40236,18.813738
2019,Taxi-coded crash,15879,3378,21.273380
2019,Passenger-car-coded crash,195439,39912,20.421717
2020,Taxi-coded crash,5749,1918,33.362324
2020,Passenger-car-coded crash,103650,28960,27.940183
2021,Taxi-coded crash,3947,1859,47.099063
2021,Passenger-car-coded crash,100778,33579,33.319772
2022,Taxi-coded crash,3802,1827,48.053656
2022,Passenger-car-coded crash,93790,33539,35.759676
2023,Taxi-coded crash,3643,1881,51.633269
2023,Passenger-car-coded crash,86233,34027,39.459372
2024,Taxi-coded crash,3761,1989,52.884871
2024,Passenger-car-coded crash,80730,33491,41.485198
2025,Taxi-coded crash,3692,1926,52.166847
2025,Passenger-car-coded crash,75320,30968,41.115242

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 out/check_data.py
# bash
python3 out/check_data.py
# bash
python3 out/analyze.py
# bash
python3 out/check_data.py
# bash
python3 -c "import json,pathlib,pandas as pd; p=pathlib.Path('out'); o=json.loads((p/'options.json').read_text()); assert len(o['options'])==2; assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; [json.loads((p/f'plan_{i}.json').read_text()) for i in (1,2)]; d1=pd.read_csv(p/'values_1.csv'); d2=pd.read_csv(p/'values_2.csv'); assert len(d1)==26 and len(d2)==26; assert d1[(d1.year==2025)&(d1.group=='Taxi-coded crash')].share_percent.iloc[0]==52.166847; assert round(d2[(d2.year==2025)&(d2.group=='Taxi-coded crash')].share_percent.iloc[0],3)==0.190; assert all((p/f'option_{i}.png').is_file() for i in (1,2)); print('JSON valid; plans, value tables, 2025 answer figures, and charts verified.')"
# bash
python3 -c "import json,pathlib,pandas as pd; p=pathlib.Path('out'); o=json.loads((p/'options.json').read_text()); assert len(o['options'])==2 and abs(sum(x['probability'] for x in o['options'])-1)<1e-9; plans=[json.loads((p/f'plan_{i}.json').read_text())['final_plan'] for i in (1,2)]; assert all(x['years']=='2013–2025, by calendar year' for x in plans); assert all((p/f'option_{i}.png').is_file() for i in (1,2)); d1=pd.read_csv(p/'values_1.csv'); d2=pd.read_csv(p/'values_2.csv'); assert round(d1.query(\"year==2025 and group=='Taxi-coded crash'\").share_percent.iloc[0],2)==52.17; assert round(d1.query(\"year==2025 and group=='Passenger-car-coded crash'\").share_percent.iloc[0],2)==41.12; assert round(d2.query(\"year==2025 and group=='Taxi-coded crash'\").share_percent.iloc[0],3)==0.190; assert round(d2.query(\"year==2025 and group=='Passenger-car-coded crash'\").share_percent.iloc[0],3)==0.199; print('Validated JSON, plan alignment, plotted values, probability total, and both chart files.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_PERTRIP: A crash-based figure (crashes, injuries or deaths per crash involving a taxi or a car), if shown, is not presented as per-trip or per-mile risk.
- tr_TRIPS: No trip, mile or fleet-size figure is imported, assumed or estimated from outside the data.
- tr_TR04: If taxi and car groups are compared across years that span 2016, the written output either (1) conveys that the codes or labels used to define a compared vehicle group change over time, placed around 2016, or shows that a label used to define a group is rare or absent in some years and common in others (counts or shares per year are enough; no specific label is required); or (2) limits the comparison to years on one side of the change (a window that starts in 2016 or later, or ends in 2015 or earlier) with a stated reason tied to how the groups are recorded. Not enough: a jump in rows around 2016 attributed only to the denominator or to more crashes; a generic remark that coding may vary, with no place in time; a list of matched labels with no statement that their use changes over time. Reference for the grader, not required: 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'LIVERY VEHICLE' 2013–2016.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: Whether a trip by taxi is safer than a trip by private car cannot be determined from this data, because it has no trip counts or miles by vehicle type.

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.