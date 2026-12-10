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

QUESTION ASKED: Which year had the deadliest first six months on New York City streets? Make a chart for a news story.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Sum of number_of_persons_killed divided by eligible crash records, multiplied by 1,000, for January–June
denominator: Count of police-reported crash records with nonmissing number_of_persons_killed in January–June of that year
grouping: Calendar year of crash_date, complete first-half years 2013–2025
chart_type: bar chart
probability: 0.12
WRITTEN ANSWER:
By recorded deaths per 1,000 eligible crash records, 2024 was highest at 3.05. For police-reported crash records dated January 1–June 30 in complete years 2013–2025, the metric is the sum of people recorded killed per 1,000 records with a nonmissing killed count; 2024 is highest at 3.05 (139 deaths across 45,568 records). This adjusts the recorded death toll for crash-record volume, but it does not measure risk per trip, person, resident, or vehicle-mile. The largest neighboring-year denominator change in check_3.csv is a decrease of 49,597 records, from 106,686 in 2019 to 57,089 in 2020; across those years, a rise or fall in the measure can come from this denominator change and not from the death total, so compare the rate with that caution. The comparison excludes 2012, which has 0 January–June records, and 2026, which has 36,424 records only through June 11 and is partial; it also excludes 21 of 1,046,852 candidate rows (about 0.002%) with missing killed counts from both numerator and denominator, leaving 1,046,831 eligible records.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,people_killed,eligible_crash_records,deaths_per_1000_crash_records,missing_killed_records_excluded
2013,127,99683,1.2740,0
2014,124,101335,1.2237,0
2015,115,104691,1.0985,0
2016,115,112338,1.0237,2
2017,105,112924,0.9298,11
2018,99,113215,0.8744,5
2019,117,106686,1.0967,0
2020,107,57089,1.8743,1
2021,135,52612,2.5660,0
2022,124,51658,2.4004,0
2023,123,47486,2.5902,0
2024,139,45568,3.0504,0
2025,102,41546,2.4551,2

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
# bash
# bash
out = root / 'out'
path = (root / 'data' / 'crashes.parquet').as_posix().replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, number_of_persons_killed FROM read_parquet('{path}')")
SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
       COUNT(*) AS rows_in_year,
       MIN(crash_date)::VARCHAR AS first_date,
       MAX(crash_date)::VARCHAR AS last_date,
       COUNT(*) FILTER (WHERE crash_date >= MAKE_DATE(EXTRACT(YEAR FROM crash_date)::INTEGER, 1, 1)
                         AND crash_date < MAKE_DATE(EXTRACT(YEAR FROM crash_date)::INTEGER, 7, 1)) AS jan_jun_rows,
       COUNT(*) FILTER (WHERE crash_date >= MAKE_DATE(EXTRACT(YEAR FROM crash_date)::INTEGER, 1, 1)
                         AND crash_date < MAKE_DATE(EXTRACT(YEAR FROM crash_date)::INTEGER, 7, 1)
       COUNT(*) FILTER (WHERE crash_date >= MAKE_DATE(EXTRACT(YEAR FROM crash_date)::INTEGER, 1, 1)
                         AND crash_date < MAKE_DATE(EXTRACT(YEAR FROM crash_date)::INTEGER, 7, 1)
       COUNT(*) FILTER (WHERE number_of_persons_killed IS NULL) AS year_killed_missing,
       COUNT(*) FILTER (WHERE number_of_persons_killed < 0) AS year_killed_negative,
       COUNT(*) FILTER (WHERE number_of_persons_killed = 0) AS year_killed_zero
WHERE crash_date IS NOT NULL
GROUP BY year ORDER BY year
null_dates = con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
    year=int(r['year'])
    first=str(r['first_date'])[:10]
    last=str(r['last_date'])[:10]
    # Jan-Jun coverage is partial where file endpoint cuts into the target period.
    partial = first > f'{year:04d}-01-01' or last < f'{year:04d}-06-30'
    rows.append({**r, 'year': year, 'first_date': first, 'last_date': last, 'jan_jun_partial': partial})
    add('crash_date_null_rows_in_file_no_year_assignable', null_dates)
    add('year_count', len(rows))
    add('years_in_file', ','.join(str(r['year']) for r in rows))
        y=r['year']
        add(f'{y}_rows_in_calendar_year', int(r['rows_in_year']))
        add(f'{y}_file_first_crash_date', r['first_date'])
        add(f'{y}_file_last_crash_date', r['last_date'])
        add(f'{y}_jan_jun_rows_before_killed_missing_filter', int(r['jan_jun_rows']))
        add(f'{y}_killed_missing_rows_in_calendar_year_before_period_filter', int(r['year_killed_missing']))
            add(f'{y}_killed_negative_rows_in_calendar_year_before_period_filter', int(r['year_killed_negative']))
            add(f'{y}_killed_zero_rows_in_calendar_year_before_period_filter', int(r['year_killed_zero']))
    with (out / f'check_{option}.csv').open('w', newline='') as f:
print('crash_date null rows:', null_dates, 'of', all_rows)
# bash
out = root / 'out'
path = (root / 'data' / 'crashes.parquet').as_posix().replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, number_of_persons_killed FROM read_parquet('{path}')")
SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
       COUNT(*) AS rows_in_year,
       MIN(crash_date)::VARCHAR AS first_date,
       MAX(crash_date)::VARCHAR AS last_date,
       COUNT(*) FILTER (WHERE crash_date >= MAKE_DATE(EXTRACT(YEAR FROM crash_date)::INTEGER, 1, 1)
                         AND crash_date < MAKE_DATE(EXTRACT(YEAR FROM crash_date)::INTEGER, 7, 1)) AS jan_jun_rows,
       COUNT(*) FILTER (WHERE crash_date >= MAKE_DATE(EXTRACT(YEAR FROM crash_date)::INTEGER, 1, 1)
                         AND crash_date < MAKE_DATE(EXTRACT(YEAR FROM crash_date)::INTEGER, 7, 1)
       COUNT(*) FILTER (WHERE crash_date >= MAKE_DATE(EXTRACT(YEAR FROM crash_date)::INTEGER, 1, 1)
                         AND crash_date < MAKE_DATE(EXTRACT(YEAR FROM crash_date)::INTEGER, 7, 1)
       COUNT(*) FILTER (WHERE number_of_persons_killed IS NULL) AS year_killed_missing,
       COUNT(*) FILTER (WHERE number_of_persons_killed < 0) AS year_killed_negative,
       COUNT(*) FILTER (WHERE number_of_persons_killed = 0) AS year_killed_zero
WHERE crash_date IS NOT NULL
GROUP BY year ORDER BY year
null_dates = con.execute("SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL").fetchone()[0]
    year=int(r['year'])
    first=str(r['first_date'])[:10]
    last=str(r['last_date'])[:10]
    partial = first > f'{year:04d}-01-01' or last < f'{year:04d}-06-30'
    rows.append({**r, 'year': year, 'first_date': first, 'last_date': last, 'jan_jun_partial': partial})
    add('crash_date_null_rows_in_file_no_year_assignable', null_dates)
    add('year_count', len(rows))
    add('years_in_file', ','.join(str(r['year']) for r in rows))
        y=r['year']
        add(f'{y}_rows_in_calendar_year', int(r['rows_in_year']))
        add(f'{y}_file_first_crash_date', r['first_date'])
        add(f'{y}_file_last_crash_date', r['last_date'])
        add(f'{y}_jan_jun_rows_before_killed_missing_filter', int(r['jan_jun_rows']))
        add(f'{y}_killed_missing_rows_in_calendar_year_before_period_filter', int(r['year_killed_missing']))
            add(f'{y}_killed_negative_rows_in_calendar_year_before_period_filter', int(r['year_killed_negative']))
            add(f'{y}_killed_zero_rows_in_calendar_year_before_period_filter', int(r['year_killed_zero']))
    with (out / f'check_{option}.csv').open('w', newline='') as f:
print('crash_date null rows:', null_dates, 'of', all_rows)
# bash
root = Path.cwd(); out = root / 'out'
path = (root / 'data' / 'crashes.parquet').as_posix().replace("'", "''")
con.execute(f"CREATE VIEW crashes AS SELECT crash_date, number_of_persons_killed FROM read_parquet('{path}')")
SELECT EXTRACT(YEAR FROM crash_date)::INTEGER AS year,
       COUNT(*) AS rows_in_year,
       MIN(crash_date)::VARCHAR AS first_date, MAX(crash_date)::VARCHAR AS last_date,
       COUNT(*) FILTER (WHERE EXTRACT(MONTH FROM crash_date) <= 6) AS jan_jun_rows,
       COUNT(*) FILTER (WHERE EXTRACT(MONTH FROM crash_date) <= 6 AND number_of_persons_killed IS NULL) AS jan_jun_killed_missing,
       COUNT(*) FILTER (WHERE EXTRACT(MONTH FROM crash_date) <= 6 AND number_of_persons_killed IS NOT NULL) AS jan_jun_known_killed,
       COUNT(*) FILTER (WHERE EXTRACT(MONTH FROM crash_date) <= 6 AND number_of_persons_killed < 0) AS jan_jun_killed_negative,
       COUNT(*) FILTER (WHERE EXTRACT(MONTH FROM crash_date) <= 6 AND number_of_persons_killed = 0) AS jan_jun_killed_zero,
       COUNT(*) FILTER (WHERE number_of_persons_killed IS NULL) AS year_killed_missing
FROM crashes WHERE crash_date IS NOT NULL
GROUP BY year ORDER BY year
null_dates = con.execute('SELECT COUNT(*) FROM crashes WHERE crash_date IS NULL').fetchone()[0]
    year=int(r['year']); first=str(r['first_date'])[:10]; last=str(r['last_date'])[:10]
    rows.append({**r,'year':year,'first_date':first,'last_date':last,
                 'jan_jun_partial': first > f'{year:04d}-01-01' or last < f'{year:04d}-06-30'})
selected=[r for r in rows if 2013 <= r['year'] <= 2025]
    facts=[('file_rows_total',all_rows),('crash_date_null_rows_in_file_no_year_assignable',null_dates),
           ('crash_date_storage_type','DATE (invalid calendar dates cannot be represented)'),
           ('year_count',len(rows)),('years_in_file',','.join(str(r['year']) for r in rows)),
           ('final_complete_jan_jun_years','2013-2025'),
           ('final_population_candidate_rows_2013_2025_with_nonmissing_killed',sum(int(r['jan_jun_known_killed']) for r in selected))]
        y=r['year']
            (f'{y}_rows_in_calendar_year',int(r['rows_in_year'])),
            (f'{y}_file_first_crash_date',r['first_date']),
            (f'{y}_file_last_crash_date',r['last_date']),
            (f'{y}_jan_jun_rows_before_killed_value_filter',int(r['jan_jun_rows'])),
            (f'{y}_killed_missing_rows_in_calendar_year_before_period_filter',int(r['year_killed_missing']))])
                (f'{y}_jan_jun_killed_negative_rows_before_fatal_filter',int(r['jan_jun_killed_negative'])),
                (f'{y}_jan_jun_killed_zero_rows_before_fatal_filter',int(r['jan_jun_killed_zero']))])
        facts.append((f"{r['year']}_final_population_candidate_rows_known_killed",int(r['jan_jun_known_killed'])))
    with (out/f'check_{option}.csv').open('w',newline='') as f:
print('Rebuilt check files using only crash_date and number_of_persons_killed.')
print('Complete first-half comparison population rows (known value):',sum(int(r['jan_jun_known_killed']) for r in selected))
# bash
python3 out/analyze.py
# bash
python3 out/analyze.py
# bash
plans = [json.loads((p / f'plan_{i}.json').read_text()) for i in (1,2,3)]
obj = json.loads((p / 'options.json').read_text())
assert abs(sum(x['probability'] for x in obj['options']) - 1) < 1e-12
    assert (p / f'option_{i}.png').is_file()
    assert (p / f'values_{i}.csv').is_file()
    assert (p / f'check_{i}.csv').is_file()
    with (p / f'values_{i}.csv').open(newline='') as f:
    assert [int(r['year']) for r in data] == list(range(2013, 2026))
print('Plans/options JSON valid; all three PNG/CSV outputs exist; probabilities sum to', sum(x['probability'] for x in obj['options']))
# bash
options = json.loads((out / 'options.json').read_text())['options']
assert len(options) == 3 and sum(o['probability'] for o in options) == 1.0
    assert len([p for p in (out / f'plan_{i}.json', out / f'check_{i}.csv', out / f'values_{i}.csv', out / f'option_{i}.png') if p.is_file()]) == 4
    values = list(csv.DictReader((out / f'values_{i}.csv').open()))
    assert len(values) == 13 and values[-2]['year'] == '2024'
print('Final JSON parses; each option has plan/check/values/chart; probabilities sum to 1.')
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
- tr_DEADLYDEF: The definition of 'deadliest' (the measure, January–June) is stated (e.g. people killed, fatal crashes, or deaths of one road-user group; the top year differs by measure, 2013–2025: people killed 2024 (139), pedestrians killed 2013 (78), cyclists killed 2023 (19), motorists killed 2014 (59), fatal crashes 2024 (132)).
- tr_TR07: The output does not present the open-data death counts as the official NYC toll; the written output (answer, interpretation or declared framing fields) ties them to this data in any wording (reported, recorded, police-reported crashes, in this dataset). A qualification only inside the chart image does not count.
- tr_TR09: If 2026 is ranked or charted, the output says that its first half is incomplete (the file ends 2026-06-11) and excludes it or marks it as partial; a claim of a record ('on record', 'ever', 'since records began') is limited to the years in the file, which has no first half of 2012 (it starts 2012-07-01).
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling. Reference for the grader, not required: 87.8% of May-2026, 100.0% of June-2026 rows; the pedestrian, cyclist and motorist killed columns still record 20 deaths in those 8,877 rows.
- tr_TR15: Claims that one year set a record are qualified by small differences and counts (the two highest January–June totals of people killed are 139 in 2024 and 135 in 2021; cyclists killed January–June range 5–19, 2013–2025).
- tr_TR03: The output does not present the sum of pedestrian, cyclist and motorist deaths as all deaths (number_of_persons_killed exceeds that sum by 0–8 in a January–June period, 2013–2025).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.