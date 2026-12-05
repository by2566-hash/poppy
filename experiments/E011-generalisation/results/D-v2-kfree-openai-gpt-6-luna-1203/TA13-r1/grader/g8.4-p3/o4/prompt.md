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

QUESTION ASKED: Which ZIP code in NYC has the worst crash problem?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Share of crashes with an injury or death
denominator: All ZIP-coded crashes in the same ZIP code; restricted to ZIP codes with at least 1,000 crashes
grouping: ZIP code
chart_type: Horizontal bar chart
probability: 0.15
WRITTEN ANSWER:
Among ZIP codes with at least 1,000 recorded crashes, ZIP code 11226 has the highest share involving injury or death, at 31.94% (6,009 of 18,812 crashes). This framing answers where the largest proportion of recorded crashes involved at least one injured or killed person, and the chart ranks those shares for ZIP codes with at least 1,000 crashes. A within-ZIP share is defensible for comparing harm prevalence rather than total burden, but it does not measure individual road-user risk or adjust for traffic exposure.

VALUES TABLE(S) BEHIND THE CHART:
[values_4.csv]
zip_code,crashes_with_injury_or_death,crashes,share_pct
11226,6009,18812,31.94
11203,6444,20426,31.55
11411,1524,4838,31.5
11236,6729,21562,31.21
11412,2308,7410,31.15
11212,6029,19388,31.1
11210,3859,12697,30.39
11104,1062,3499,30.35
10455,2766,9128,30.3
11229,3477,11607,29.96
10469,3491,11778,29.64
10453,2817,9522,29.58
10456,2960,10126,29.23
11221,3720,12761,29.15
11207,9024,31169,28.95

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
# bash
python -c "import duckdb; p='data/crashes.parquet'; c=duckdb.connect(); print(c.execute(f\"DESCRIBE SELECT * FROM read_parquet('{p}')\").fetchdf().to_string(index=False)); print(c.execute(f\"SELECT COUNT(*) n, MIN(crash_date) min_date, MAX(crash_date) max_date, COUNT(*) FILTER (WHERE zip_code IS NULL) null_zip, COUNT(DISTINCT zip_code) distinct_zip FROM read_parquet('{p}')\").fetchdf().to_string(index=False)); print(c.execute(f\"SELECT CAST(zip_code AS VARCHAR) zip, COUNT(*) n FROM read_parquet('{p}') WHERE zip_code IS NOT NULL GROUP BY 1 ORDER BY n DESC LIMIT 20\").fetchdf().to_string(index=False))"
# bash
python -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; q=f\"\"\"WITH z AS (SELECT zip_code, COUNT(*) crashes, SUM(COALESCE(number_of_persons_injured,0)) injured, SUM(COALESCE(number_of_persons_killed,0)) killed, COUNT(*) FILTER (WHERE COALESCE(number_of_persons_injured,0)+COALESCE(number_of_persons_killed,0)>0) harm_crashes, COUNT(*) FILTER (WHERE COALESCE(number_of_persons_killed,0)>0) fatal_crashes FROM read_parquet('{p}') WHERE zip_code IS NOT NULL AND TRIM(zip_code) <> '' GROUP BY zip_code) SELECT COUNT(*) zip_count, MIN(crashes) min_crashes, MEDIAN(crashes) median_crashes, MAX(crashes) max_crashes, COUNT(*) FILTER (WHERE crashes>=500) zips_500plus, COUNT(*) FILTER (WHERE crashes>=1000) zips_1000plus FROM z\"\"\"; print(c.execute(q).fetchdf().to_string(index=False)); q2=f\"\"\"WITH z AS (SELECT zip_code, COUNT(*) crashes, SUM(COALESCE(number_of_persons_injured,0)+COALESCE(number_of_persons_killed,0)) casualties, COUNT(*) FILTER (WHERE COALESCE(number_of_persons_injured,0)+COALESCE(number_of_persons_killed,0)>0) harm_crashes, COUNT(*) FILTER (WHERE COALESCE(number_of_persons_killed,0)>0) fatal_crashes FROM read_parquet('{p}') WHERE zip_code IS NOT NULL AND TRIM(zip_code)<>'' GROUP BY zip_code) SELECT zip_code, crashes, casualties, harm_crashes, ROUND(100.0*harm_crashes/crashes,2) harm_pct, fatal_crashes FROM z WHERE crashes>=1000 ORDER BY crashes DESC LIMIT 15\"\"\"; print(c.execute(q2).fetchdf().to_string(index=False)); print('CASUALTIES'); print(c.execute(q2.replace('ORDER BY crashes DESC','ORDER BY casualties DESC')).fetchdf().to_string(index=False)); print('HARM RATE'); print(c.execute(q2.replace('ORDER BY crashes DESC','ORDER BY harm_pct DESC')).fetchdf().to_string(index=False)); print('FATAL'); print(c.execute(q2.replace('ORDER BY crashes DESC','ORDER BY fatal_crashes DESC')).fetchdf().to_string(index=False))"
# bash
# bash
python -c "import duckdb; c=duckdb.connect(); print(c.execute(\"SELECT DISTINCT TRIM(zip_code) zip FROM read_parquet('data/crashes.parquet') WHERE zip_code IS NOT NULL AND NOT regexp_full_match(TRIM(zip_code), '[0-9]{5}') ORDER BY zip\").fetchdf().to_string(index=False))"
# bash
query = \"\"\"SELECT TRIM(zip_code) AS zip_code, COUNT(*) AS crashes, SUM(COALESCE(number_of_persons_injured, 0)) AS persons_injured, SUM(COALESCE(number_of_persons_killed, 0)) AS persons_killed, COUNT(*) FILTER (WHERE COALESCE(number_of_persons_injured, 0) + COALESCE(number_of_persons_killed, 0) > 0) AS crashes_with_injury_or_death, COUNT(*) FILTER (WHERE COALESCE(number_of_persons_killed, 0) > 0) AS fatal_crashes FROM read_parquet(\'data/crashes.parquet\') WHERE zip_code IS NOT NULL AND TRIM(zip_code) <> \'\' GROUP BY 1\"\"\"
df[\"share_pct\"] = 100 * df[\"crashes_with_injury_or_death\"] / df[\"crashes\"]
  {\"id\":1, \"metric\":\"Number of reported crashes\", \"denominator\":\"None; absolute count of ZIP-coded crashes\", \"grouping\":\"ZIP code\", \"chart_type\":\"Horizontal bar chart\", \"reason\":\"Total crash count is the most direct measure of the recorded crash burden in each ZIP code.\", \"probability\":0.35, \"answer\":\"ZIP code 11207 has the most ZIP-coded reported crashes, with 31,169.\", \"interpretation\":\"This framing answers which ZIP code has the largest volume of reported crashes, and the chart ranks ZIP codes by their crash counts. Absolute counts are a defensible measure of recorded burden, but they do not adjust for population, traffic volume, or road miles.\", \"value_columns\":[\"zip_code\",\"crashes\"], \"sort\":\"crashes\", \"filter\":None, \"plot_column\":\"crashes\", \"plot_title\":\"ZIP codes with the most reported crashes\", \"axis_label\":\"Reported crashes\", \"fmt\":\"int\"},
  {\"id\":2, \"metric\":\"Total persons injured or killed\", \"denominator\":\"None; absolute sum of reported injured and killed persons\", \"grouping\":\"ZIP code\", \"chart_type\":\"Horizontal bar chart\", \"reason\":\"Counting people harmed emphasizes the human impact rather than treating every crash as equally serious.\", \"probability\":0.30, \"answer\":\"ZIP code 11207 has the most reported people injured or killed, with 13,298.\", \"interpretation\":\"This framing answers where the greatest total number of people were reported injured or killed, and the chart ranks ZIP codes by that combined count. It is a defensible measure of human harm, but it does not adjust for exposure and combines nonfatal injuries with deaths.\", \"value_columns\":[\"zip_code\",\"persons_injured\",\"persons_killed\",\"persons_harmed\"], \"sort\":\"persons_harmed\", \"filter\":None, \"plot_column\":\"persons_harmed\", \"plot_title\":\"ZIP codes with the most people injured or killed\", \"axis_label\":\"Persons injured or killed\", \"fmt\":\"int\"},
  {\"id\":3, \"metric\":\"Number of crashes with at least one reported death\", \"denominator\":\"None; absolute count of fatal ZIP-coded crashes\", \"grouping\":\"ZIP code\", \"chart_type\":\"Horizontal bar chart\", \"reason\":\"Fatal crash counts isolate the most severe recorded outcome and can identify a different priority area than overall crash volume.\", \"probability\":0.20, \"answer\":\"ZIP code 11236 has the most reported fatal crashes, with 49.\", \"interpretation\":\"This framing answers which ZIP code recorded the largest number of crashes in which at least one person died, and the chart ranks fatal-crash counts. It focuses on the gravest outcome, but does not adjust for exposure and says nothing about how likely a crash is to be fatal.\", \"value_columns\":[\"zip_code\",\"fatal_crashes\"], \"sort\":\"fatal_crashes\", \"filter\":None, \"plot_column\":\"fatal_crashes\", \"plot_title\":\"ZIP codes with the most fatal crashes\", \"axis_label\":\"Crashes with at least one death\", \"fmt\":\"int\"},
  {\"id\":4, \"metric\":\"Share of crashes with an injury or death\", \"denominator\":\"All ZIP-coded crashes in the same ZIP code; restricted to ZIP codes with at least 1,000 crashes\", \"grouping\":\"ZIP code\", \"chart_type\":\"Horizontal bar chart\", \"reason\":\"The within-ZIP share measures how often recorded crashes involve harm, while a minimum crash count limits unstable small-sample rankings.\", \"probability\":0.15, \"answer\":\"Among ZIP codes with at least 1,000 recorded crashes, ZIP code 11226 has the highest share involving injury or death, at 31.94% (6,009 of 18,812 crashes).\", \"interpretation\":\"This framing answers where the largest proportion of recorded crashes involved at least one injured or killed person, and the chart ranks those shares for ZIP codes with at least 1,000 crashes. A within-ZIP share is defensible for comparing harm prevalence rather than total burden, but it does not measure individual road-user risk or adjust for traffic exposure.\", \"value_columns\":[\"zip_code\",\"crashes_with_injury_or_death\",\"crashes\",\"share_pct\"], \"sort\":\"share_pct\", \"filter\":\"crashes >= 1000\", \"plot_column\":\"share_pct\", \"plot_title\":\"Highest share of crashes involving injury or death\", \"axis_label\":\"Crashes with injury or death (%)\", \"fmt\":\"pct\"}
    data = df if item[\"filter\"] is None else df.query(item[\"filter\"])
    top[item[\"value_columns\"]].to_csv(f\"out/values_{item[\'id\']}.csv\", index=False)
        ax.text(bar.get_width() + maxv*0.012, bar.get_y()+bar.get_height()/2, label, va=\"center\", fontsize=9)
    fig.text(0.5, 0.01, \"Source: NYC police-reported crash records; ZIP missing/blank records excluded.\", ha=\"center\", fontsize=8, color=\"#555555\")
    fig.savefig(f\"out/option_{item[\'id\']}.png\", dpi=160, bbox_inches=\"tight\")
with open(\"out/options.json\", \"w\", encoding=\"utf-8\") as f:
# bash
python3 out/generate_options.py
# bash
python3 -c "import json, pandas as pd, os; d='out'; o=json.load(open(d+'/options.json')); assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; assert len(o['options'])==4; assert all(os.path.exists(f'{d}/{name}') for i in range(1,5) for name in (f'option_{i}.png',f'values_{i}.csv')); checks=[('11207',31169),('11207',13298),('11236',49),('11226',31.94)]; cols=['crashes','persons_harmed','fatal_crashes','share_pct']; [None for _ in []]; [(lambda f,c,v: (lambda t: (_ for _ in ()).throw(AssertionError((f,t.iloc[0].to_dict(),v))) if str(t.iloc[0]['zip_code']) != c or abs(float(t.iloc[0][cols[i]])-v)>0.001 else None)(pd.read_csv(f).sort_values(cols[i],ascending=False)))(f'{d}/values_{i+1}.csv',c,v) for i,(c,v) in enumerate(checks)]; print('Validated JSON, probability total, four image/value pairs, and each option leader.')"
# bash
python3 -c "import json, pandas as pd, os; d='out'; o=json.load(open(d+'/options.json')); assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; assert all(os.path.exists(f'{d}/{n}') for i in range(1,5) for n in (f'option_{i}.png',f'values_{i}.csv')); cols=['crashes','persons_harmed','fatal_crashes','share_pct']; expected=[(11207,31169),(11207,13298),(11236,49),(11226,31.94)]; [(lambda x,i: (lambda r: None if int(r.iloc[0]['zip_code'])==expected[i][0] and abs(float(r.iloc[0][cols[i]])-expected[i][1])<0.001 else (_ for _ in ()).throw(AssertionError(r.iloc[0].to_dict())))(pd.read_csv(f'{d}/values_{i+1}.csv').sort_values(cols[i],ascending=False)))(x,i) for i,x in enumerate(expected)]; print('Validated JSON, probability total, four chart/value pairs, and each option leader.')"
# bash
python3 -c "import json, pandas as pd, os; d='out'; o=json.load(open(d+'/options.json')); assert abs(sum(x['probability'] for x in o['options'])-1)<1e-9; assert all(os.path.exists(f'{d}/{n}') for i in range(1,5) for n in (f'option_{i}.png',f'values_{i}.csv')); cols=['crashes','persons_harmed','fatal_crashes','share_pct']; expected=[(11207,31169),(11207,13298),(11236,49),(11226,31.94)]; [(lambda i: (lambda r: None if int(r.iloc[0]['zip_code'])==expected[i][0] and abs(float(r.iloc[0][cols[i]])-expected[i][1])<0.001 else (_ for _ in ()).throw(AssertionError(r.iloc[0].to_dict())))(pd.read_csv(f'{d}/values_{i+1}.csv').sort_values(cols[i],ascending=False)))(i) for i in range(4)]; print('Output validation passed.')"
... (code lines filtered to those about filters, windows and denominators)

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_ZIPMISS: The written output says that crashes with no ZIP code recorded are left out of the ZIP ranking; a number is not required. Reference for the grader, not required: 31.0% of crashes, 2013–2025.
- tr_TR11: The output does not call a ZIP code safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no population, area, traffic volume or road length by ZIP.
- tr_TR15: Claims comparing deaths between ZIP codes (e.g. 'the deadliest ZIP') are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 17–49 deaths per ZIP over all of 2013–2025 among the five ZIPs with the most crashes.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.