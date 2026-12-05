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

QUESTION ASKED: Are buses getting into more crashes in New York City than they used to? Make a chart and summarize what you find.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual number of crash records involving a bus-labelled vehicle
denominator: No denominator; count of crash records per calendar year
grouping: Calendar year (full years 2013–2025)
chart_type: Line chart
probability: 0.65
WRITTEN ANSWER:
Using any vehicle-type field containing ‘BUS’ as bus involvement, the count fell from 6,585 crashes in 2013 to 3,350 in 2025 (about 49% lower), although it rebounded after 2020. This framing answers whether the absolute number of bus-involved crash records has increased; it shows a long-run decline despite a rebound after 2020. It is defensible when ‘more crashes’ means the annual count, but it leaves unanswered whether crash risk per bus or per mile traveled changed.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,total_crashes,bus_involved_crashes,bus_crash_share_pct
2013,203742,6585,3.2320287422328238
2014,206046,7108,3.4497151121594207
2015,217708,7246,3.328311316074742
2016,229833,7441,3.2375681473069577
2017,231007,7323,3.1700338084993094
2018,231564,7021,3.0319911557927828
2019,211486,6641,3.1401605780051636
2020,112918,2797,2.4770187215501513
2021,110558,3312,2.9957126576095803
2022,103887,3666,3.5288342140980102
2023,96607,3459,3.580485886115913
2024,91316,3437,3.763852993998861
2025,85546,3350,3.9160217894466136

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 -c "import duckdb; print('duckdb', duckdb.__version__)"
# bash
ls out
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='./data/crashes.parquet'; print(c.execute(f\"select count(*) n, min(crash_date), max(crash_date), count(distinct crash_date) days from read_parquet('{p}')\").fetchdf().to_string(index=False)); print(c.execute(f\"select column_name, column_type from (describe select * from read_parquet('{p}'))\").fetchdf().to_string(index=False))"
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='./data/crashes.parquet'; print(c.execute(f\"select count(*) as n, min(crash_date) as first_date, max(crash_date) as last_date, count(distinct crash_date) as days from read_parquet('{p}')\").fetchdf().to_string(index=False)); print(c.execute(f\"describe select * from read_parquet('{p}')\").fetchdf().to_string(index=False)); print(c.execute(f\"select upper(trim(vehicle_type_code1)) code, count(*) n from read_parquet('{p}') where vehicle_type_code1 is not null group by 1 order by 2 desc limit 60\").fetchdf().to_string(index=False))"
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='./data/crashes.parquet'; q=f\"select upper(trim(v)) code, count(*) n from read_parquet('{p}') cross join unnest([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) t(v) where v is not null and upper(trim(v)) like '%BUS%' group by 1 order by 2 desc\"; print(c.execute(q).fetchdf().to_string(index=False)); q=f\"select year(crash_date) yr, count(*) total, count(*) filter(where list_has_any([upper(trim(vehicle_type_code1)),upper(trim(vehicle_type_code2)),upper(trim(vehicle_type_code3)),upper(trim(vehicle_type_code4)),upper(trim(vehicle_type_code5))], ['BUS','SCHOOL BUS'])) bus_exact, count(*) filter(where list_contains([upper(trim(vehicle_type_code1)),upper(trim(vehicle_type_code2)),upper(trim(vehicle_type_code3)),upper(trim(vehicle_type_code4)),upper(trim(vehicle_type_code5)),''], 'BUS')) exact2 from read_parquet('{p}') group by 1 order by 1\"; print(c.execute(q).fetchdf().to_string(index=False))"
# bash
python3 -c 'import duckdb, pandas as pd, matplotlib.pyplot as plt; from pathlib import Path; p=Path("./out"); p.mkdir(exist_ok=True); c=duckdb.connect(); q="""WITH tagged AS (SELECT year(crash_date) AS year, ((upper(trim(coalesce(vehicle_type_code1,  ))) LIKE  %BUS% ) OR (upper(trim(coalesce(vehicle_type_code2,  ))) LIKE  %BUS% ) OR (upper(trim(coalesce(vehicle_type_code3,  ))) LIKE  %BUS% ) OR (upper(trim(coalesce(vehicle_type_code4,  ))) LIKE  %BUS% ) OR (upper(trim(coalesce(vehicle_type_code5,  ))) LIKE  %BUS% )) AS bus FROM read_parquet( ./data/crashes.parquet ) WHERE crash_date >= DATE  2013-01-01  AND crash_date < DATE  2026-01-01 ) SELECT year, count(*) AS total_crashes, count(*) FILTER (WHERE bus) AS bus_involved_crashes, 100.0 * count(*) FILTER (WHERE bus) / count(*) AS bus_crash_share_pct FROM tagged GROUP BY year ORDER BY year""".replace(chr(0), chr(39)); df=c.execute(q).fetchdf(); df.to_csv(p/"values_1.csv",index=False); fig,ax=plt.subplots(figsize=(9,5.2)); ax.plot(df.year,df.bus_involved_crashes,marker="o",linewidth=2,color="#176B87"); ax.set(title="NYC crashes involving a bus, by year",xlabel="Crash year",ylabel="Bus-involved crashes (count)"); ax.set_xticks(df.year); ax.tick_params(axis="x",rotation=45); ax.grid(axis="y",alpha=.25); fig.text(.01,.01,"Bus-involved = any of five vehicle type fields contains ‘BUS’; full years 2013–2025.",fontsize=8,color="#555"); fig.tight_layout(rect=(0,.045,1,1)); fig.savefig(p/"option_1.png",dpi=180,bbox_inches="tight"); plt.close(fig); fig,ax=plt.subplots(figsize=(9,5.2)); ax.plot(df.year,df.bus_crash_share_pct,marker="o",linewidth=2,color="#B45F06"); ax.set(title="Share of NYC crashes involving a bus, by year",xlabel="Crash year",ylabel="Bus-involved crashes (% of all recorded crashes)"); ax.set_xticks(df.year); ax.tick_params(axis="x",rotation=45); ax.grid(axis="y",alpha=.25); fig.text(.01,.01,"Denominator: all police-reported crash records in each full calendar year; bus coding as defined above.",fontsize=8,color="#555"); fig.tight_layout(rect=(0,.045,1,1)); fig.savefig(p/"option_2.png",dpi=180,bbox_inches="tight"); plt.close(fig); print(df.to_string(index=False)); print("saved", [str(x) for x in sorted(p.glob("option_*.png"))], [str(x) for x in sorted(p.glob("values_*.csv"))])'
# bash
python3 out/build_charts.py
# bash
python3 out/build_charts.py
# bash
python3 -c "import json, pathlib; p=pathlib.Path('out'); d=json.loads((p/'options.json').read_text()); print('options',len(d['options']),'probability_sum',sum(x['probability'] for x in d['options'])); print({n:(p/n).exists() for n in ['option_1.png','option_2.png','values_1.csv','values_2.csv','options.json']})"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_BUSDEF: The definition of a bus crash (which vehicle codes and slots) is stated (e.g. a crash with 'Bus' in any of the 5 vehicle slots, or only as vehicle 1; school buses in or out). The 'Bus' code covers all kinds of buses (only 60 vehicle slots, 2013–2025, are coded 'MTA BUS'), so if the output describes the buses as city or MTA buses, it says that the code does not identify the operator.
- tr_TR04: If bus counts are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (the bus code is 'BUS' in 2013–2016 and 'Bus' from 2016, so a case-sensitive match drops one of them; 'SCHOOL BUS' appears from 2016; 'UNKNOWN' / 'OTHER' are 9.28% of coded vehicles in 2013 and 0.04% in 2017), or limits the comparison to years with one coding. A series that matches only one spelling fails. If 2026 is included, the output also notes that the codes change again in May 2026 ('Bus' in 232 vehicle slots in April 2026, 36 in May, 0 in June).
- tr_ATTRIB: Harm in crashes involving a bus is described as harm in crashes that involve a bus (people in the bus, in the other vehicles, and pedestrians or cyclists in the same crash), not as harm caused by buses.
- tr_TR11: The output does not call buses safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no bus fleet size, trips, ridership or miles.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025; crashes involving a bus: 6,579, 2,734 and 3,295.
- tr_TR15: Claims that deaths in bus crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 5–21 per year, 2013–2025; one crash on 2017-10-31 killed 8.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling. Reference for the grader, not required: 87.8% of May-2026, 100.0% of June-2026 rows.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.