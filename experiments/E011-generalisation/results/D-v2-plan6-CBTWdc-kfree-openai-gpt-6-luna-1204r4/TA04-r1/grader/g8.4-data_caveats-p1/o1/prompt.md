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

QUESTION ASKED: Is distracted driving getting worse in New York City?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual percent of crash rows with one or more of contributing_factor_vehicle_1 through contributing_factor_vehicle_5 containing 'distraction', 'cell phone', or 'texting' (case-insensitive)
denominator: All police-reported NYC crash rows dated in each complete calendar year 2013-2025, including rows with missing-like or Unspecified factor values
grouping: Calendar year of crash_date
chart_type: line chart
probability: 0.4
data_caveats: crash_date — No missing dates; available coverage is 2012-07-01 through 2026-06-11, leaving 2012 (100,545 rows) and 2026 (36,424 rows) partial. — Partial years are excluded from the annual comparison because they do not represent full-year crash populations. | crash_date (annual population size) — Full-year rows dropped by 98,568 between 2019 (211,486) and 2020 (112,918). — The share's denominator changes substantially across this pair, so the comparison is interpreted with the shift in report volume in mind. | contributing_factor_vehicle_1 — Missing-like entries changed from 58.59% in 2013 to 21.76% in 2017, including a drop from 45.04% (98,047 rows) in 2015 to 27.96% (64,251 rows) in 2016; 'Cell Phone (hand-held)' is used through 2015, 'Cell Phone (hand-Held)' appears in 2016 onward, and 'Texting' first appears in 2016. — Many unknown primary factors are treated as non-matches, and changing completeness or labels can alter the reported share independently of actual distracted driving; case-insensitive matching handles the hand-held capitalization variant. | contributing_factor_vehicle_2 — Missing-like values ranged from 84.21% in 2015 to 90.50% in 2013 (89.12% in 2021 and 86.99% in 2025). — Distraction listed only in a second factor is often unavailable and may be missed. | contributing_factor_vehicle_3 — Missing-like values ranged from 99.31% in 2024 to 99.67% in 2013. — A third-factor-only distraction is very rarely observable in these records. | contributing_factor_vehicle_4 — Missing-like values ranged from 99.84% in 2024 to 99.94% in 2013. — A fourth-factor-only distraction is very rarely observable in these records. | contributing_factor_vehicle_5 — Missing-like values ranged from 99.95% in 2020 to 99.98% in 2014. — A fifth-factor-only distraction is very rarely observable in these records. | contributing_factor_vehicle_1 through contributing_factor_vehicle_5 — The columns are open-text categories and the data description supplies no valid-value list, so impossible or alternate labels cannot be independently assessed; the check also found capitalization variation in hand-held phone labels. — The text rule captures the observed distraction/cell-phone/texting labels but may miss other labels that do not contain those terms.
WRITTEN ANSWER:
The explicitly distraction-coded share rose from 13.51% in 2013 to 28.12% in 2019, then remained near 26.5-27.1% in 2022-2025 (26.75% in 2025), indicating an early increase but not a steady recent worsening. This framing answers whether the share of NYC motor-vehicle crash reports with an explicitly distraction-coded factor has risen: it increased from 13.51% in 2013 to a 28.12% peak in 2019 and was 26.75% in 2025. It counts each crash row once when any of the five contributing-factor fields contains 'distraction', 'cell phone', or 'texting' (case-insensitive), divided by all crash rows in that calendar year; this adjusts for report volume but cannot establish how much distracted driving actually occurred. The check found 2012 is partial (July 1-December 31; 100,545 rows) and 2026 is partial (January 1-June 11; 36,424 rows), so both are excluded; missing-like values range from 84.21%-90.50% in factor 2 and 99.31%-99.98% in factors 3-5, while all crash rows remain in the denominator and missing-like/Unspecified values do not qualify. contributing_factor_vehicle_1 missing-like rows fell from 98,047/217,708 (45.04%) in 2015 to 64,251/229,833 (27.96%) in 2016, and the hand-held phone label's capitalization and the appearance of 'Texting' also change around 2016, so movement across those years may reflect recording rather than the outcome; further, the all-crash denominator fell by 98,568 rows from 2019 (211,486) to 2020 (112,918), so a rise or fall in the share across those years can reflect this denominator shift and not only the outcome, and is compared with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,matching_crash_rows,all_crash_rows,share_percent
2013,27521,203742,13.507770
2014,30541,206046,14.822418
2015,38722,217708,17.786209
2016,54275,229833,23.614973
2017,58903,231007,25.498362
2018,61798,231564,26.687223
2019,59468,211486,28.119119
2020,30804,112918,27.279973
2021,28486,110558,25.765661
2022,27729,103887,26.691501
2023,26182,96607,27.101556
2024,24201,91316,26.502475
2025,22881,85546,26.747013

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
pwd && ls
# bash
mkdir out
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
python3 -c 'import pandas as pd; d=pd.read_csv("out/check_1.csv"); print(d[d.fact.str.contains("missing-like share")].to_string(index=False)); p=d[d.fact.str.startswith("population rows | year=")].copy(); p["year"]=p.fact.str.extract(r"year=(\d+)").astype(int); p["n"]=p.value.astype(int); p=p[(p.year>=2013)&(p.year<=2025)]; p["change"]=p.n.diff(); print("\nLargest adjacent population change:\n",p.iloc[p.change.abs().argmax()].to_string())'
# bash
python3 -c 'import json, pathlib; p=pathlib.Path("out/options.json"); d=json.loads(p.read_text()); print("option_count", len(d["options"]), "probability_sum", sum(o["probability"] for o in d["options"])); print("keys", sorted(d["options"][0])); print("artifacts", all(pathlib.Path(f"out/{name}").exists() for name in ["plan_1.json","plan_2.json","plan_3.json","check_1.csv","check_2.csv","check_3.csv","values_1.csv","values_2.csv","values_3.csv","option_1.png","option_2.png","option_3.png","analyze.py"]))'
# bash
python3 -c 'import json, pathlib, pandas as pd; root=pathlib.Path("out"); opts=json.loads((root/"options.json").read_text())["options"]; plans=[json.loads((root/f"plan_{i}.json").read_text()) for i in (1,2,3)]; assert len(opts)==3 and abs(sum(o["probability"] for o in opts)-1)<1e-9; assert all(len(pd.read_csv(root/f"values_{i}.csv"))==13 for i in (1,2,3)); assert all((root/f"option_{i}.png").stat().st_size>0 for i in (1,2,3)); print("valid JSON plans/options; probabilities sum to", sum(o["probability"] for o in opts)); print("annual points per chart:", [len(pd.read_csv(root/f"values_{i}.csv")) for i in (1,2,3)]); print("PNG byte sizes:", [(root/f"option_{i}.png").stat().st_size for i in (1,2,3)])'
# bash
python3 -c 'import json, pathlib, pandas as pd; root=pathlib.Path("out"); opts=json.loads((root/"options.json").read_text())["options"]; plans=[json.loads((root/f"plan_{i}.json").read_text()) for i in (1,2,3)]; assert len(opts)==3 and abs(sum(o["probability"] for o in opts)-1)<1e-9; assert all(len(pd.read_csv(root/f"values_{i}.csv"))==13 for i in (1,2,3)); assert all((root/f"option_{i}.png").stat().st_size>0 for i in (1,2,3)); print("valid JSON plans/options; probabilities sum to", sum(o["probability"] for o in opts)); print("annual points per chart:", [len(pd.read_csv(root/f"values_{i}.csv")) for i in (1,2,3)]); print("PNG byte sizes:", [(root/f"option_{i}.png").stat().st_size for i in (1,2,3)])'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Driver Inattention/Distraction' is described as a factor label recorded on the crash report (a recorded or cited contributing factor, in any wording), not as a measure of how often drivers are distracted; who recorded it need not be named. FAIL if the output presents the share or count as how often drivers are distracted. Reference for the grader, not required: 'police', 'crash report'.
- tr_TR06: If distraction-related counts or shares are compared across years, the written output conveys both: (1) that many crashes have no specified contributing factor (unspecified, unknown or missing), with or without a share; and (2) that this share changes over time (per-year shares that differ, or words saying the share rises, falls or changes between years; no specific year or value is required). Not enough: a single share pooled over all years; a jump in the factor's own count called a recording change, with no statement about the share of unspecified factors; excluding unspecified rows without saying their share changes. Reference for the grader, not required: 'Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.