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
metric: Sum of persons injured plus persons killed per 100 included crash records.
denominator: Included crash records with both person outcome fields present, separately for each vehicle involvement category; casualty sum divided by crash count and multiplied by 100.
grouping: Calendar year and independently counted involvement category: exact TAXI in any vehicle_type_code1–5, or passenger car/SUV/wagon codes (PASSENGER VEHICLE, SEDAN, 2 DR SEDAN, 4 DR SEDAN, SPORT UTILITY / STATION WAGON, STATION WAGON/SPORT UTILITY VEHICLE, STATION WA, SUV, SW/SUV) in any of those fields; groups can overlap.
chart_type: Line chart
probability: 0.4
WRITTEN ANSWER:
In 2025, taxi-involved crashes had 70.2 injured or killed people per 100 crashes versus 56.6 for passenger car/SUV/wagon-code crashes, a crash-level comparison that cannot show which trip is safer. This answers only how many people were reported injured plus killed per 100 NYC police-reported crashes in calendar years 2013–2025 involving exact TAXI codes or passenger car/SUV/wagon codes: the latter group means exact PASSENGER VEHICLE, SEDAN, 2 DR SEDAN, 4 DR SEDAN, SPORT UTILITY / STATION WAGON, STATION WAGON/SPORT UTILITY VEHICLE, STATION WA, SUV, or SW/SUV in any of five vehicle_type_code fields, while taxi means exact TAXI in any field; groups are counted independently and may overlap, and the measure sums crash-wide persons injured plus persons killed then divides by group crash records with both fields present and multiplies by 100. This is a defensible measure of casualty burden per crash, and the chart shows the taxi group above the passenger-code group from 2017 onward, reaching 70.2 versus 56.6 per 100 crashes in 2025; it does not answer risk per trip or assign casualties to the matching vehicle's occupants, and passenger-code involvement cannot confirm private use or ownership. The denominator is crash-record counts: from 2019 to 2020 it fell by 10,130 taxi crashes (15,879 to 5,749) and 91,789 passenger-code crashes (195,439 to 103,650), so a measure change across those years can reflect the denominator rather than a change in casualties alone. The check found vehicle_type_code1–5 labels changed: PASSENGER VEHICLE fell from 20,889/15,638 in the first two slots in 2016 to zero in both in 2017, while SEDAN rose from 54,864/41,618 to 113,311/85,693; vehicle_type_code2 missing/unknown rose from 21.0% in 2019 to 30.3% in 2020 and 34.4% in 2025, so cross-year changes can partly reflect recording; we include a row if any slot matches despite another missing type slot, exclude rows with no matching code, and exclude rows missing either outcome field (taxi: 1 in 2017 and 4 in 2018; passenger group: 2 in 2016, 13 in 2017, 10 in 2018, 1 in 2021, and 3 in 2025); there are no null crash dates and all 2013–2025 years cover Jan 1–Dec 31.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,category,crash_records,persons_injured,persons_killed,persons_casualties,casualties_per_100_crashes
2013,Passenger car/SUV/wagon codes,183044,48201,212,48413,26.448831974825726
2013,Taxi,14943,3511,10,3521,23.56287224787526
2014,Passenger car/SUV/wagon codes,183213,44111,173,44284,24.170773907965046
2014,Taxi,14927,3256,5,3261,21.846318751256113
2015,Passenger car/SUV/wagon codes,194244,44537,171,44708,23.016412347356933
2015,Taxi,14837,3081,9,3090,20.82631259688616
2016,Passenger car/SUV/wagon codes,210026,53638,179,53817,25.623970365573786
2016,Taxi,15266,3734,6,3740,24.498886414253896
2017,Passenger car/SUV/wagon codes,213976,54567,176,54743,25.58371032265301
2017,Taxi,17005,4412,14,4426,26.02763892972655
2018,Passenger car/SUV/wagon codes,213864,55817,184,56001,26.18533273482213
2018,Taxi,19201,5200,9,5209,27.128795375240873
2019,Passenger car/SUV/wagon codes,195439,55296,169,55465,28.37969903652802
2019,Taxi,15879,4676,9,4685,29.504376849927578
2020,Passenger car/SUV/wagon codes,103650,39849,203,40052,38.641582247949835
2020,Taxi,5749,2673,8,2681,46.634197251695944
2021,Passenger car/SUV/wagon codes,100778,46029,211,46240,45.88303002639465
2021,Taxi,3947,2706,6,2712,68.71041297187737
2022,Passenger car/SUV/wagon codes,93790,45552,206,45758,48.78771724064399
2022,Taxi,3802,2574,6,2580,67.859021567596
2023,Passenger car/SUV/wagon codes,86233,47018,181,47199,54.73426646411467
2023,Taxi,3643,2653,5,2658,72.96184463354378
2024,Passenger car/SUV/wagon codes,80730,46550,173,46723,57.87563483215657
2024,Taxi,3761,2726,8,2734,72.69343259771337
2025,Passenger car/SUV/wagon codes,75320,42469,163,42632,56.60116834838024
2025,Taxi,3692,2584,9,2593,70.2329360780065

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python out/data_check.py
# bash
python -c 'import duckdb; p="data/crashes.parquet"; q="""select year(crash_date) y, upper(trim(v)) value, count(*) n from read_parquet(?) cross join unnest([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) t(v) where crash_date between date \"2013-01-01\" and date \"2025-12-31\" and (lower(v) like \"%passeng%\" or lower(v) like \"%sedan%\" or lower(v) like \"%station%\" or lower(v) like \"%sport%\" or lower(v) like \"%suv%\" or lower(v) like \"%taxi%\" or lower(v) like \"%car%\") group by 1,2 order by 1,3 desc"""; print(duckdb.sql(q,[p]).df().to_string(index=False))'
# bash
python -c 'import duckdb; c=duckdb.connect(); d=c.execute("select year(crash_date) y, vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5 from read_parquet(?) where year(crash_date) between 2013 and 2025",["data/crashes.parquet"]).df(); import pandas as pd; x=d.melt(id_vars="y",var_name="slot",value_name="v"); x=x.dropna(); x.v=x.v.astype(str).str.strip().str.upper(); x=x[x.v.str.contains("PASSENG|SEDAN|STATION|SPORT|SUV|TAXI|CAR",regex=True)]; print(x.groupby(["y","v"]).size().to_string())'
# bash
python out/data_check.py
# bash
python -c 'import pandas as pd; d=pd.read_csv("out/check_1.csv"); q=d[d.fact.str.contains("missing/unknown share")]; print(q.to_string(index=False));'
# bash
python out/analyze.py
# bash
python out/data_check.py && python -c 'import pandas as pd; d=pd.read_csv("out/check_1.csv"); print(d[d.fact.str.contains("crash_date missing")].to_string(index=False))'
# bash
python -c 'import json, pathlib, pandas as pd; root=pathlib.Path("out"); o=json.loads((root/"options.json").read_text()); assert set(o)=={"options"} and len(o["options"])==2; assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; assert all(set(x)=={"id","metric","denominator","grouping","chart_type","reason","probability","answer","interpretation"} for x in o["options"]); assert all(3 <= x["interpretation"].count(". ")+1 <= 4 for x in o["options"]); [json.loads((root/f"plan_{i}.json").read_text()) for i in (1,2)]; v1=pd.read_csv(root/"values_1.csv"); v2=pd.read_csv(root/"values_2.csv"); c=pd.read_csv(root/"check_1.csv"); assert len(v1)==26 and len(v2)==26 and set(v1.year)==set(range(2013,2026)); assert set(c.columns)=={"fact","value"}; assert all((root/f"option_{i}.png").exists() for i in (1,2)); print("Validated JSON, 2 options, probabilities sum to 1, interpretations are 4 sentences, annual values cover 2013–2025, checks have fact/value columns, and both charts exist.")'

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