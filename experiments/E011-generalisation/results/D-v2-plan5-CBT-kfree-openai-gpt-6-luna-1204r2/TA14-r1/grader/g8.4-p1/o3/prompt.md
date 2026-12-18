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

QUESTION ASKED: Are trucks involved in more deadly crashes than they used to be?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Annual count of fatal crash rows involving at least one vehicle code containing TRUCK but excluding pick-up-truck labels; fatal means number_of_persons_killed > 0
denominator: None; annual count of crash rows
grouping: Calendar year
chart_type: Line chart of annual fatal crash counts involving non-pickup truck-coded vehicles
probability: 0.2
WRITTEN ANSWER:
Fatal crashes involving non-pickup truck-coded vehicles increased from 9 in 2016 to 18 in 2025, after peaking at 32 in 2022. This framing answers the annual-count question for non-pickup truck-coded police-reported NYC crash rows in full calendar years 2016-2025: the count was 9 in 2016 and 18 in 2025, with a peak of 32 in 2022. Fatal means number_of_persons_killed > 0, a qualifying vehicle code must contain TRUCK case-insensitively and not match a pick-up-truck or pick-truck label, and the crash is counted once when at least one such code appears in any of the five slots; the remaining labels still include fire, tow, box, tractor and other trucks, while causation and truck exposure remain unanswered. The check found non-pickup truck-matched rows rose from 395 in 2015 to 11,489 in 2016 as vehicle-type labels broadened, and vehicle_type_code2 missing/default share on all annual crash rows rose from 21.0217% in 2019 to 30.2600% in 2020, so the plan excludes 2012-2015 and a change across 2019-2020 can reflect vehicle-type recording rather than the outcome; partial 2012 and 2026 are also excluded. One 2018 non-pickup truck row had missing number_of_persons_killed and is excluded, while 10 of 1,799 non-pickup truck-coded rows in partial 2026 had missing outcomes; 15,978 retained-year rows had all five vehicle-type fields missing/default and are not classified as non-pickup trucks without another qualifying code.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,eligible_crash_rows,fatal_crash_rows,fatal_crash_share,fatal_crash_share_pct
2016,11489,9,0.0007833579946035338,0.07833579946035338
2017,13945,28,0.0020078881319469345,0.20078881319469344
2018,14601,13,0.0008903499760290391,0.08903499760290391
2019,13419,26,0.0019375512333258812,0.19375512333258813
2020,6745,15,0.002223869532987398,0.2223869532987398
2021,6585,20,0.0030372057706909645,0.30372057706909644
2022,6443,32,0.004966630451652957,0.4966630451652957
2023,5758,19,0.0032997568600208406,0.32997568600208405
2024,5327,24,0.004505350103247607,0.4505350103247607
2025,5064,18,0.0035545023696682463,0.35545023696682465

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/run_checks.py
# bash
python3 out/run_checks.py
# bash
python3 out/run_checks.py
# bash
python3 out/run_checks.py
# bash
python3 out/analyze.py
# bash
python3 out/run_checks.py
# bash
python3 -c 'import pandas as pd; d=pd.read_csv("out/check_1.csv"); years=range(2016,2026); facts=dict(zip(d.fact,d.value)); print("all-five-type-fields-missing:", [(y, facts[f"{y}: rows with all five vehicle type fields missing/default"]) for y in years]); print("type-field missing/default share ranges:", {c:(min(float(facts[f"{y}: {c} missing/default share"]) for y in years),max(float(facts[f"{y}: {c} missing/default share"]) for y in years)) for c in [f"vehicle_type_code{i}" for i in range(1,6)]}); print("OTHER catchall totals:", [facts[f"all years: vehicle_type_code{i} generic OTHER default/catchall rows"] for i in range(1,6)])'
# bash
python3 out/run_checks.py
# bash
python3 -c 'import json, pathlib; root=pathlib.Path("out"); opts=json.loads((root/"options.json").read_text()); plans=[json.loads((root/f"plan_{i}.json").read_text()) for i in (1,2,3)]; print("options",len(opts["options"]),"probability_sum",sum(x["probability"] for x in opts["options"])); print("plans",len(plans),"ids",[p["id"] for p in plans]); print("interpretation sentence counts",[x["interpretation"].count(".") for x in opts["options"]]); print("required artifacts",all((root/f"{name}_{i}.{ext}").exists() for i in (1,2,3) for name,ext in [("plan","json"),("check","csv"),("option","png"),("values","csv")]))'
# bash
python3 out/run_checks.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import json,re,pathlib; p=pathlib.Path("out"); o=json.loads((p/"options.json").read_text()); expected={"id","metric","denominator","grouping","chart_type","reason","probability","answer","interpretation"}; print("keys_ok",all(set(x)==expected for x in o["options"])); print("probability_sum",sum(x["probability"] for x in o["options"])); print("interpretation_sentences",[len(re.split(r"(?<=[.!?])\s+(?=[A-Z])",x["interpretation"])) for x in o["options"]]); print("answer_sentences",[len(re.split(r"(?<=[.!?])\s+(?=[A-Z])",x["answer"])) for x in o["options"]]); print("valid_json",all(json.loads((p/f"plan_{i}.json").read_text())["final_plan"]["years"]=="Full calendar years 2016-2025; exclude partial 2012 and 2026 and the 2012-2015 period with vehicle-type coding differences" for i in (1,2,3))); print("artifacts",[(i,all((p/f"{stem}_{i}.{ext}").is_file() for stem,ext in [("check","csv"),("option","png"),("values","csv")])) for i in (1,2,3)])'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR04: If truck groups are compared across years that span 2016, the written output either (1) conveys that the codes or labels used to define a compared vehicle group change over time, placed around 2016, or shows that a label used to define a group is rare or absent in some years and common in others (counts or shares per year are enough; no specific label is required); or (2) limits the comparison to years on one side of the change (a window that starts in 2016 or later, or ends in 2015 or earlier) with a stated reason tied to how the groups are recorded. Not enough: a jump in rows around 2016 attributed only to the denominator or to more crashes; a generic remark that coding may vary, with no place in time; a list of matched labels with no statement that their use changes over time. Reference for the grader, not required: 'LARGE COM VEH(6 OR MORE TIRES)' in common use 2013–2016, 'BOX TRUCK' from 2016.
- tr_TRUCKDEF: The definition of a truck (which vehicle codes) is stated (e.g. box, tractor, dump, tanker trucks; pick-ups in or out).
- tr_TR15: Claims that truck-involved fatal crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 19–62 per year, 2013–2025.
- tr_TR07: The output does not present the open-data death counts as the official NYC toll; the written output (answer, interpretation or declared framing fields) ties them to this data in any wording (reported, recorded, police-reported crashes, in this dataset). A qualification only inside the chart image does not count.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling. Reference for the grader, not required: 87.8% of May-2026, 100.0% of June-2026 rows.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.