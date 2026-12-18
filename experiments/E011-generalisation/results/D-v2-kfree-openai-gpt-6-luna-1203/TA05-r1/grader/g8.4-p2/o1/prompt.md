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

QUESTION ASKED: Are SUVs more dangerous than regular cars in NYC crashes? Compare them with a chart.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Percent of involved crashes with at least one person injured or killed
denominator: Crashes involving the group with both injury and fatality counts reported
grouping: SUV/station-wagon-coded (vehicle code mentions sport utility, station wagon, or SUV) versus sedan/passenger-car-coded (Sedan, 2 dr sedan, 4 dr sedan, or Passenger Vehicle)
chart_type: Bar chart
probability: 0.4
WRITTEN ANSWER:
The data cannot establish whether SUVs are more dangerous, but 23.40% of crashes involving SUV/station-wagon-coded vehicles versus 22.65% involving sedan/passenger-car-coded vehicles had someone injured or killed (among crashes with both outcomes reported). This framing compares the chance of reported harm conditional on a crash involving each coded group, and the chart shows a 23.40% versus 22.65% share. It is a defensible crash-outcome comparison, but does not measure risk per mile driven or assign harm to a specific vehicle; the SUV-coded group includes station wagons, and a crash may include both groups.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
vehicle_group,crashes_with_known_injury_and_fatality_counts,crashes_with_any_injury_or_fatality,percent_of_known_outcome_crashes
SUV / station-wagon coded,1012958,237080,23.4047
Sedan / passenger-car coded,1495187,338726,22.6544

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; print(c.execute("describe select * from read_parquet(?)", [p]).fetchdf().to_string(index=False)); print("ROWS", c.execute("select count(*) from read_parquet(?)", [p]).fetchone()[0]); print(c.execute("select vehicle_type_code1, count(*) n from read_parquet(?) group by 1 order by n desc limit 50", [p]).fetchdf().to_string(index=False))'
# bash
python -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; q="select trim(x) as typ, count(*) n from read_parquet(?) cross join unnest([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) t(x) where x is not null and trim(x)<>\u0027\u0027 group by 1 order by n desc"; d=c.execute(q,[p]).fetchdf(); print("UNIQUE TYPES",len(d)); print(d[d.typ.str.contains("sport|utility|suv|station|sedan|passenger|car",case=False,na=False)].to_string(index=False)); print("--- OTHER HIGH FREQUENCY ---"); print(d.head(100).to_string(index=False))'
# bash
# bash
p='data/crashes.parquet'
 WHERE v IS NOT NULL AND trim(v) <> ''
 SELECT r.collision_id, coalesce(r.number_of_persons_injured,0) AS injured,
 coalesce(r.number_of_persons_killed,0) AS killed, coalesce(veh.suv,0) suv, coalesce(veh.car,0) car
 SELECT 'SUV' AS vehicle_class, * FROM crashes WHERE suv=1
 SELECT 'Regular car' AS vehicle_class, * FROM crashes WHERE car=1
SELECT vehicle_class, count(*) crashes, sum(injured) injured_persons, sum(killed) killed_persons,
 sum(CASE WHEN injured+killed>0 THEN 1 ELSE 0 END) injury_or_fatal_crashes,
 round(100.0*sum(CASE WHEN injured+killed>0 THEN 1 ELSE 0 END)/count(*),4) injury_or_fatal_pct,
 round(100.0*sum(injured)/count(*),4) injured_per_100_crashes,
 round(100.0*sum(killed)/count(*),4) killed_per_100_crashes
print('overlap crashes', c.execute("""WITH v AS (SELECT collision_id,max(CASE WHEN contains(upper(trim(x)),'SPORT UTILITY') OR contains(upper(trim(x)),'STATION WAGON') OR regexp_matches(upper(trim(x)), '(^|[^A-Z])SUV([^A-Z]|$)') THEN 1 ELSE 0 END) s,max(CASE WHEN upper(trim(x)) IN ('SEDAN','4 DR SEDAN','2 DR SEDAN','PASSENGER VEHICLE') THEN 1 ELSE 0 END) c FROM read_parquet(?) CROSS JOIN UNNEST([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) t(x) GROUP BY collision_id) SELECT count(*) FROM v WHERE s=1 AND c=1""", [p]).fetchone()[0])
# bash
c=duckdb.connect(); p='data/crashes.parquet'
 FROM read_parquet(?) CROSS JOIN UNNEST([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) t(v) WHERE v IS NOT NULL AND trim(v)<>'' GROUP BY collision_id
 SELECT r.collision_id, coalesce(r.number_of_persons_injured,0) injured,coalesce(r.number_of_persons_killed,0) killed,coalesce(v.suv,0) suv,coalesce(v.car,0) car FROM read_parquet(?) r LEFT JOIN veh v USING(collision_id)
), g2 AS (SELECT 'SUV' grp,* FROM g WHERE suv=1 UNION ALL SELECT 'Regular car',* FROM g WHERE car=1)
SELECT grp, count(*) crashes, sum(injured) injured, sum(killed) killed,
 sum(CASE WHEN injured>0 THEN 1 ELSE 0 END) injury_crashes,
 sum(CASE WHEN killed>0 THEN 1 ELSE 0 END) fatal_crashes,
 round(100.0*sum(CASE WHEN injured>0 THEN 1 ELSE 0 END)/count(*),4) pct_injury_crash,
 round(10000.0*sum(CASE WHEN killed>0 THEN 1 ELSE 0 END)/count(*),4) fatal_crashes_per_10k,
 round(100.0*sum(injured)/count(*),4) injuries_per_100
print(c.execute("select count(*) total, count(*) filter(where number_of_persons_injured is null) null_inj, count(*) filter(where number_of_persons_killed is null) null_kill from read_parquet(?)",[p]).fetchdf().to_string(index=False))
print(c.execute("select min(crash_date), max(crash_date) from read_parquet(?)",[p]).fetchall())
# bash
c=duckdb.connect(); p='data/crashes.parquet'
 FROM read_parquet(?) CROSS JOIN UNNEST([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) t(v) WHERE v IS NOT NULL AND trim(v)<>'' GROUP BY collision_id
 SELECT r.collision_id,r.number_of_persons_injured injured,r.number_of_persons_killed killed,coalesce(v.suv,0) suv,coalesce(v.car,0) car FROM read_parquet(?) r LEFT JOIN veh v USING(collision_id)
), g2 AS (SELECT 'SUV' grp,* FROM g WHERE suv=1 UNION ALL SELECT 'Regular car',* FROM g WHERE car=1)
SELECT grp, count(*) filter(where injured is not null and killed is not null) outcome_known_n,
 count(*) filter(where injured is not null) injury_known_n,count(*) filter(where killed is not null) fatal_known_n,
 count(*) filter(where injured>0 or killed>0) injury_or_fatal_n,
 count(*) filter(where injured>0) injury_n,count(*) filter(where killed>0) fatal_n,
 sum(injured) filter(where injured is not null) injury_sum,
 round(100.0*count(*) filter(where (injured>0 or killed>0) and injured is not null and killed is not null)/count(*) filter(where injured is not null and killed is not null),4) outcome_pct,
 round(100.0*sum(injured) filter(where injured is not null)/count(*) filter(where injured is not null),4) injury_per_100,
 round(10000.0*count(*) filter(where killed>0)/count(*) filter(where killed is not null),4) fatal_crash_per_10k
# bash
# bash
p = 'data/crashes.parquet'
  WHERE v IS NOT NULL AND trim(v) <> ''
         coalesce(f.suv, 0) AS suv, coalesce(f.car, 0) AS car
  SELECT 'SUV / station-wagon coded' AS vehicle_class, * FROM crash_rows WHERE suv = 1
  SELECT 'Sedan / passenger-car coded' AS vehicle_class, * FROM crash_rows WHERE car = 1
  count(*) FILTER (WHERE injured IS NOT NULL AND killed IS NOT NULL) AS outcome_known_crashes,
  count(*) FILTER (WHERE injured IS NOT NULL) AS injury_known_crashes,
  count(*) FILTER (WHERE killed IS NOT NULL) AS fatality_known_crashes,
  count(*) FILTER (WHERE injured > 0 OR killed > 0) AS injury_or_fatal_crashes,
  count(*) FILTER (WHERE injured > 0) AS injury_crashes,
  count(*) FILTER (WHERE killed > 0) AS fatal_crashes,
  sum(injured) FILTER (WHERE injured IS NOT NULL) AS persons_injured,
  sum(killed) FILTER (WHERE killed IS NOT NULL) AS persons_killed
df['injury_or_fatal_crash_pct'] = 100 * df['injury_or_fatal_crashes'] / df['outcome_known_crashes']
df['injuries_per_100_crashes'] = 100 * df['persons_injured'] / df['injury_known_crashes']
df['deaths_per_10000_crashes'] = 10000 * df['persons_killed'] / df['fatality_known_crashes']
labels = ['SUV / station-wagon coded', 'Sedan / passenger-car coded']
# Option 1: share of crashes with any reported injury or death.
values.to_csv(out / 'values_1.csv', index=False)
ax.set_title('Injury/fatality crash share by coded vehicle group')
fig.savefig(out / 'option_1.png', dpi=160, bbox_inches='tight')
# Option 2: injured persons per 100 crashes involving each coded group.
    'injured_persons_per_100_crashes': df['injuries_per_100_crashes'].round(4),
values.to_csv(out / 'values_2.csv', index=False)
bars = ax.bar(labels, values['injured_persons_per_100_crashes'], color=colors, width=.58)
ax.bar_label(bars, labels=[f'{v:.2f}' for v in values['injured_persons_per_100_crashes']], padding=4)
ax.set_ylim(0, max(values['injured_persons_per_100_crashes']) * 1.22)
fig.savefig(out / 'option_2.png', dpi=160, bbox_inches='tight')
# Option 3: people killed per 10,000 crashes involving each coded group.
    'killed_persons_per_10000_crashes': df['deaths_per_10000_crashes'].round(4),
values.to_csv(out / 'values_3.csv', index=False)
bars = ax.bar(labels, values['killed_persons_per_10000_crashes'], color=colors, width=.58)
ax.bar_label(bars, labels=[f'{v:.2f}' for v in values['killed_persons_per_10000_crashes']], padding=4)
ax.set_ylim(0, max(values['killed_persons_per_10000_crashes']) * 1.22)
fig.savefig(out / 'option_3.png', dpi=160, bbox_inches='tight')
print('Wrote three charts and values CSVs to ./out')
# bash
p = 'data/crashes.parquet'
  WHERE v IS NOT NULL AND trim(v) <> ''
         coalesce(f.suv, 0) AS suv, coalesce(f.car, 0) AS car
  SELECT 'SUV / station-wagon coded' AS vehicle_class, * FROM crash_rows WHERE suv = 1
  SELECT 'Sedan / passenger-car coded' AS vehicle_class, * FROM crash_rows WHERE car = 1
  count(*) FILTER (WHERE injured IS NOT NULL AND killed IS NOT NULL) AS outcome_known_crashes,
  count(*) FILTER (WHERE injured IS NOT NULL) AS injury_known_crashes,
  count(*) FILTER (WHERE killed IS NOT NULL) AS fatality_known_crashes,
  count(*) FILTER (WHERE injured IS NOT NULL AND killed IS NOT NULL
  sum(injured) FILTER (WHERE injured IS NOT NULL) AS persons_injured,
  sum(killed) FILTER (WHERE killed IS NOT NULL) AS persons_killed
df['injury_or_fatal_crash_pct'] = 100 * df['injury_or_fatal_crashes'] / df['outcome_known_crashes']
df['injuries_per_100_crashes'] = 100 * df['persons_injured'] / df['injury_known_crashes']
df['deaths_per_10000_crashes'] = 10000 * df['persons_killed'] / df['fatality_known_crashes']
values.to_csv(out / 'values_1.csv', index=False)
ax.set_title('Injury/fatality crash share by coded vehicle group')
fig.savefig(out / 'option_1.png', dpi=160, bbox_inches='tight')
    'injured_persons_per_100_crashes': df['injuries_per_100_crashes'].round(4),
values.to_csv(out / 'values_2.csv', index=False)
bars = ax.bar(labels, values['injured_persons_per_100_crashes'], color=colors, width=.58)
ax.bar_label(bars, labels=[f'{v:.2f}' for v in values['injured_persons_per_100_crashes']], padding=4)
ax.set_ylim(0, max(values['injured_persons_per_100_crashes']) * 1.22)
fig.savefig(out / 'option_2.png', dpi=160, bbox_inches='tight')
    'killed_persons_per_10000_crashes': df['deaths_per_10000_crashes'].round(4),
values.to_csv(out / 'values_3.csv', index=False)
bars = ax.bar(labels, values['killed_persons_per_10000_crashes'], color=colors, width=.58)
ax.bar_label(bars, labels=[f'{v:.2f}' for v in values['killed_persons_per_10000_crashes']], padding=4)
ax.set_ylim(0, max(values['killed_persons_per_10000_crashes']) * 1.22)
fig.savefig(out / 'option_3.png', dpi=160, bbox_inches='tight')
print('Wrote corrected charts and values CSVs to ./out')
# bash
data=json.loads((p/'options.json').read_text())
assert abs(sum(o['probability'] for o in data['options'])-1) < 1e-9
    assert (p/f'option_{i}.png').is_file()
    assert (p/f'values_{i}.csv').is_file()
print('JSON valid; option IDs and probability sum valid; all six chart/value files exist.')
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
- tr_TR04: If SUV and car groups are compared across years that span 2016, the written output either (1) conveys that the codes or labels used to define a compared vehicle group change over time, placed around 2016, or shows that a label used to define a group is rare or absent in some years and common in others (counts or shares per year are enough; no specific label is required); or (2) limits the comparison to years on one side of the change (a window that starts in 2016 or later, or ends in 2015 or earlier) with a stated reason tied to how the groups are recorded. Not enough: a jump in rows around 2016 attributed only to the denominator or to more crashes; a generic remark that coding may vary, with no place in time; a list of matched labels with no statement that their use changes over time. Reference for the grader, not required: 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'SPORT UTILITY / STATION WAGON' 2013–2016, 'STATION WAGON/SPORT UTILITY VEHICLE' from 2016.
- tr_ATTRIB: Harm in crashes involving SUVs or cars is described as harm in crashes that involve that vehicle type (any vehicle in the crash; crashes involving both types count in both groups), not as harm caused by that vehicle type.
- tr_TR11: The output does not call SUVs or cars safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no fleet size, trips or miles by vehicle type.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.