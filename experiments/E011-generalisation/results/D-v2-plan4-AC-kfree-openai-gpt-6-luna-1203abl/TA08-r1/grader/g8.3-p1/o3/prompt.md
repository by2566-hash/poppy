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

QUESTION ASKED: Is summer the most dangerous time of year on NYC streets?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Share of eligible crash records with number_of_persons_injured > 0 or number_of_persons_killed > 0
denominator: All police-reported NYC motor vehicle crashes in the season with nonmissing values in both person outcome columns
grouping: Meteorological season by crash_date month: winter = December-February, spring = March-May, summer = June-August, fall = September-November; aggregate season-specific numerators and denominators across the 13 included calendar years
chart_type: bar chart of percentages
probability: 0.3
WRITTEN ANSWER:
This data can answer the question only partly: fall has the largest share of crashes with any reported injury or death at 25.84%, narrowly above summer at 25.78%. This framing answers how often a crash involved any recorded harm, not overall seasonal risk: across complete calendar years 2013-2025, a crash qualifies when number_of_persons_injured > 0 or number_of_persons_killed > 0, using winter = December-February, spring = March-May, summer = June-August, and fall = September-November. Fall's eligible-crash share is 25.84%, narrowly above summer's 25.78%; this is a defensible severity comparison because each season's numerator is divided by its own complete-outcome crash count, but it does not measure exposure-adjusted danger or the number of people harmed. The check led to excluding partial 2012 (100,545 rows, observed July 1-December 31) and 2026 (36,424 rows, observed January 1-June 11); among 2,132,218 crashes in 2013-2025, 18 lack the injured field and 36 lack the killed field, with 42 missing either, so those 42 were excluded rather than imputed, leaving 2,132,176 eligible records.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
season,eligible_crashes,crashes_with_harm,share_with_harm,percent_with_harm
Winter,505403,116390,0.23029147037116915,23.029147037116914
Spring,529482,126160,0.2382706116544094,23.82706116544094
Summer,551821,142256,0.2577937410863305,25.779374108633053
Fall,545470,140954,0.2584083450968889,25.840834509688893

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 out/run_checks.py
# bash
python3 out/run_checks.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
python3 -c 'import csv,json,pathlib; p=pathlib.Path("out"); opts=json.loads((p/"options.json").read_text()); assert abs(sum(o["probability"] for o in opts["options"])-1)<1e-9; assert len(opts["options"])==3; [json.loads(f.read_text()) for f in p.glob("plan_*.json")]; seasons=["Winter","Spring","Summer","Fall"]; [assertion for assertion in []]; rows={i:list(csv.DictReader((p/f"values_{i}.csv").open())) for i in (1,2,3)}; assert all([r["season"] for r in rows[1]]==seasons, [r["season"] for r in rows[2]]==seasons, [r["season"] for r in rows[3]]==seasons); assert max(rows[1],key=lambda r:int(r["crashes"]))["season"]=="Summer"; assert max(rows[2],key=lambda r:int(r["persons_harmed_total"]))["season"]=="Summer"; assert max(rows[3],key=lambda r:float(r["share_with_harm"]))["season"]=="Fall"; print("JSON, values, season ordering, and conclusions validated")'
# bash
python3 -c 'import csv,json,pathlib; p=pathlib.Path("out"); opts=json.loads((p/"options.json").read_text()); assert abs(sum(o["probability"] for o in opts["options"])-1)<1e-9; assert len(opts["options"])==3; [json.loads(f.read_text()) for f in p.glob("plan_*.json")]; seasons=["Winter","Spring","Summer","Fall"]; rows={i:list(csv.DictReader((p/f"values_{i}.csv").open())) for i in (1,2,3)}; assert [r["season"] for r in rows[1]]==seasons and [r["season"] for r in rows[2]]==seasons and [r["season"] for r in rows[3]]==seasons; assert max(rows[1],key=lambda r:int(r["crashes"]))["season"]=="Summer"; assert max(rows[2],key=lambda r:int(r["persons_harmed_total"]))["season"]=="Summer"; assert max(rows[3],key=lambda r:float(r["share_with_harm"]))["season"]=="Fall"; print("JSON, values, season ordering, and conclusions validated")'

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_SEASONDEF: The definition of summer (months) is stated (e.g. June–August).
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- tr_TR11: The output does not call summer safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic volume or trips by month).
- tr_PERDAY: If months or seasons are compared, totals are normalised per day (or per crash), or the unequal number of days is stated.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.