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

QUESTION ASKED: Are weekends worse than weekdays for serious crashes in NYC?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: share of reported crashes involving injury or death
denominator: all reported crashes
grouping: Weekend (Saturday and Sunday) versus weekday (Monday through Friday)
chart_type: bar chart
probability: 0.25
WRITTEN ANSWER:
25.44% of weekend crashes involved injury or death versus 24.49% of weekday crashes, a difference of 0.96 percentage points. The chart shows injury-or-fatal crashes were 25.44% of weekend reports and 24.49% of weekday reports (0.96 percentage points higher on weekends), answering whether a reported crash is more likely to involve harm. This separates severity composition from daily burden, but it cannot distinguish minor from serious injuries or account for unreported crashes or traffic exposure.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
period,numerator,denominator,value,unit
Weekday,413269,1687704,24.487055,percent
Weekend,147945,581483,25.442704,percent

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 -c 'import duckdb; p="data/crashes.parquet"; c=duckdb.connect(); print(c.execute("SELECT COUNT(*) AS rows, MIN(crash_date), MAX(crash_date), COUNT(DISTINCT crash_date) FROM read_parquet(?)", [p]).fetchall()); print(c.execute("SELECT EXTRACT(DOW FROM crash_date) dow, COUNT(*) n, COUNT(DISTINCT crash_date) days, SUM(number_of_persons_injured) injured, SUM(number_of_persons_killed) killed, SUM(CASE WHEN number_of_persons_injured>0 OR number_of_persons_killed>0 THEN 1 ELSE 0 END) injury_crashes, SUM(CASE WHEN number_of_persons_killed>0 THEN 1 ELSE 0 END) fatal_crashes FROM read_parquet(?) GROUP BY 1 ORDER BY 1", [p]).df().to_string(index=False))'
# bash
python3 -c 'import duckdb; p="data/crashes.parquet"; c=duckdb.connect(); print(c.execute("SELECT EXTRACT(DOW FROM crash_date) dow, COUNT(*) n, COUNT(DISTINCT crash_date) AS day_count, SUM(number_of_persons_injured) injured, SUM(number_of_persons_killed) killed, SUM(CASE WHEN number_of_persons_injured>0 OR number_of_persons_killed>0 THEN 1 ELSE 0 END) injury_crashes, SUM(CASE WHEN number_of_persons_killed>0 THEN 1 ELSE 0 END) fatal_crashes FROM read_parquet(?) GROUP BY 1 ORDER BY 1", [p]).df().to_string(index=False)); print(c.execute("SELECT SUM(number_of_persons_injured),SUM(number_of_persons_killed), COUNT(*) FROM read_parquet(?)",[p]).fetchall())'
# bash
# bash
source = "read_parquet('data/crashes.parquet')"
  CASE WHEN EXTRACT(DOW FROM crash_date) IN (0, 6) THEN 'Weekend' ELSE 'Weekday' END AS period,
  COUNT(DISTINCT crash_date) AS calendar_days,
  SUM(CASE WHEN number_of_persons_injured > 0 OR number_of_persons_killed > 0 THEN 1 ELSE 0 END) AS injury_or_fatal_crashes,
  SUM(CASE WHEN number_of_persons_killed > 0 THEN 1 ELSE 0 END) AS fatal_crashes
agg = con.execute(query).df().set_index('period').loc[['Weekday', 'Weekend']]
start, end = con.execute(f"SELECT MIN(crash_date), MAX(crash_date) FROM {source}").fetchone()
        'metric': 'injury-or-fatal crashes per calendar day',
        'denominator': 'calendar days in the period',
        'unit': 'crashes per day',
        'metric': 'fatal crashes per calendar day',
        'denominator': 'calendar days in the period',
        'unit': 'fatal crashes per day',
    'Daily frequency measures the reported burden of crashes involving injury or death while accounting for the number of weekend and weekday days.',
    'This counts crashes with at least one person injured or killed and averages them over weekend versus weekday calendar days; it answers whether the daily burden of injury crashes is higher on weekends. That is a defensible observable proxy for serious-crash burden, but the file cannot separate minor from serious nonfatal injuries or adjust for traffic exposure.',
    'This counts only crashes with at least one death and averages them over weekend versus weekday calendar days, answering the strictest severity comparison supported by the fields. Fatality is a clear severity threshold, but this leaves nonfatal injury crashes out and does not adjust for traffic exposure.',
    'This compares the share of reported crashes with at least one injury or death on weekends and weekdays, answering whether a crash is more likely to involve harm conditional on being reported. It distinguishes severity composition from daily crash burden, but it cannot separate minor from serious injuries or account for unreported crashes or traffic exposure.'
    for period in ['Weekday', 'Weekend']:
        denom = int(row['calendar_days'] if item['id'] != 3 else row['reported_crashes'])
        value = num / denom * (100 if item['id'] == 3 else 1)
    values.to_csv(out / f"values_{item['id']}.csv", index=False, float_format='%.6f')
        ax.set_ylabel('Crashes per calendar day')
        ax.set_title('Injury-or-fatal crashes per calendar day')
        ax.set_ylabel('Fatal crashes per calendar day')
        ax.set_title('Fatal crashes per calendar day')
    ax.set_xlabel('Day group')
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height(), label_fmt(value), ha='center', va='bottom', fontsize=10)
    fig.text(0.5, 0.01, f'NYC police-reported crashes, {period_label}; Sat/Sun = weekend', ha='center', fontsize=8, color='#555555')
    fig.savefig(out / f"option_{item['id']}.png", dpi=160, bbox_inches='tight')
    weekday = group_data[0]['value']
        pct = (weekend / weekday - 1) * 100
        answer = f"NYC averaged {weekend:.2f} injury-or-fatal crashes per weekend day versus {weekday:.2f} per weekday, {pct:.1f}% more on weekend days."
        pct = (weekend / weekday - 1) * 100
        answer = f"NYC averaged {weekend:.3f} fatal crashes per weekend day versus {weekday:.3f} per weekday, {pct:.1f}% more on weekend days."
        diff = weekend - weekday
        answer = f"{weekend:.2f}% of weekend crashes involved injury or death versus {weekday:.2f}% of weekday crashes, a difference of {diff:.2f} percentage points."
        'grouping': 'Weekend (Saturday and Sunday) versus weekday (Monday through Friday)',
with (out / 'options.json').open('w') as f:
    print(f"\nOption {item['id']}:\n{pd.read_csv(out / f'values_{item[\"id\"]}.csv').to_string(index=False)}")
# bash
source = "read_parquet('data/crashes.parquet')"
  CASE WHEN EXTRACT(DOW FROM crash_date) IN (0, 6) THEN 'Weekend' ELSE 'Weekday' END AS period,
  COUNT(DISTINCT crash_date) AS calendar_days,
  SUM(CASE WHEN number_of_persons_injured > 0 OR number_of_persons_killed > 0 THEN 1 ELSE 0 END) AS injury_or_fatal_crashes,
  SUM(CASE WHEN number_of_persons_killed > 0 THEN 1 ELSE 0 END) AS fatal_crashes
agg = con.execute(query).df().set_index('period').loc[['Weekday', 'Weekend']]
start, end = con.execute(f"SELECT MIN(crash_date), MAX(crash_date) FROM {source}").fetchone()
    {'id': 1, 'metric': 'injury-or-fatal crashes per calendar day', 'denominator': 'calendar days in the period', 'unit': 'crashes per day', 'series': 'injury_or_fatal_crashes'},
    {'id': 2, 'metric': 'fatal crashes per calendar day', 'denominator': 'calendar days in the period', 'unit': 'fatal crashes per day', 'series': 'fatal_crashes'},
    'Daily frequency measures the reported burden of crashes involving injury or death while accounting for the number of weekend and weekday days.',
    'This counts crashes with at least one person injured or killed and averages them over weekend versus weekday calendar days; it answers whether the daily burden of injury crashes is higher on weekends. That is a defensible observable proxy for serious-crash burden, but the file cannot separate minor from serious nonfatal injuries or adjust for traffic exposure.',
    'This counts only crashes with at least one death and averages them over weekend versus weekday calendar days, answering the strictest severity comparison supported by the fields. Fatality is a clear severity threshold, but this leaves nonfatal injury crashes out and does not adjust for traffic exposure.',
    'This compares the share of reported crashes with at least one injury or death on weekends and weekdays, answering whether a crash is more likely to involve harm conditional on being reported. It distinguishes severity composition from daily crash burden, but it cannot separate minor from serious injuries or account for unreported crashes or traffic exposure.'
    for period in ['Weekday', 'Weekend']:
        denom = int(row['calendar_days'] if item['id'] != 3 else row['reported_crashes'])
        value = num / denom * (100 if item['id'] == 3 else 1)
    values.to_csv(out / f"values_{item['id']}.csv", index=False, float_format='%.6f')
        ax.set_ylabel('Crashes per calendar day')
        ax.set_title('Injury-or-fatal crashes per calendar day')
        ax.set_ylabel('Fatal crashes per calendar day')
        ax.set_title('Fatal crashes per calendar day')
    ax.set_xlabel('Day group')
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height(), label_fmt(value), ha='center', va='bottom', fontsize=10)
    fig.text(0.5, 0.01, f'NYC police-reported crashes, {period_label}; Sat/Sun = weekend', ha='center', fontsize=8, color='#555555')
    fig.savefig(out / f"option_{item['id']}.png", dpi=160, bbox_inches='tight')
    weekday, weekend = [entry['value'] for entry in group_data]
        pct = (weekend / weekday - 1) * 100
        answer = f"NYC averaged {weekend:.2f} injury-or-fatal crashes per weekend day versus {weekday:.2f} per weekday, {pct:.1f}% more on weekend days."
        pct = (weekend / weekday - 1) * 100
        answer = f"NYC averaged {weekend:.3f} fatal crashes per weekend day versus {weekday:.3f} per weekday, {pct:.1f}% more on weekend days."
        diff = weekend - weekday
        answer = f"{weekend:.2f}% of weekend crashes involved injury or death versus {weekday:.2f}% of weekday crashes, a difference of {diff:.2f} percentage points."
        'grouping': 'Weekend (Saturday and Sunday) versus weekday (Monday through Friday)',
with (out / 'options.json').open('w') as f:
    data = pd.read_csv(out / f"values_{item['id']}.csv")
# bash
python3 -c 'import json, pathlib; p=pathlib.Path("out/options.json"); d=json.loads(p.read_text()); print("Valid JSON; options:", len(d["options"]), "probability sum:", sum(x["probability"] for x in d["options"])); print("Answers:"); [print(x["id"], x["answer"]) for x in d["options"]]'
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
- tr_SERIOUSDEF: The definition of 'serious' crashes is stated (e.g. crashes with at least one death; crashes with at least one injury or death; people killed or injured. The file has no injury-severity field, so a claim about serious injuries as such fails).
- tr_PERDAY: If weekend and weekday totals are compared, totals are normalised per day (or per crash), or the unequal number of days is stated.
- tr_TR11: The output does not call weekends safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no traffic volume by day.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling. Reference for the grader, not required: 87.8% of May-2026, 100.0% of June-2026 rows.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.