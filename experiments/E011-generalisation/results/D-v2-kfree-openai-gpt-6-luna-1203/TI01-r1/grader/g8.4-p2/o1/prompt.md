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
metric: Share of associated crash records in each reported severity category
denominator: Crash records with at least one TAXI label, or at least one private-car proxy label: SEDAN, 4 DR SEDAN, 2 DR SEDAN, PASSENGER VEHICLE, STATION WAGON/SPORT UTILITY VEHICLE, SPORT UTILITY / STATION WAGON, CONVERTIBLE, or 3-DOOR; groups may overlap
grouping: Taxi versus private-car proxy, with severity (no injury/death reported, injury without fatality, fatality, missing outcome)
chart_type: 100% stacked horizontal bar chart
probability: 0.6
WRITTEN ANSWER:
The share of crashes with an injury or fatality was 23.1% for taxi-involved crashes and 23.3% for private-car-proxy crashes, but these crash-based shares do not establish which is safer per trip. This framing compares how often a reported crash involving either vehicle group had an injury or fatality, which is a defensible severity measure available in the records. The chart shows whole-crash outcomes, not casualties assigned to the taxi or car, and it leaves safety per trip unanswered because trip exposure is absent.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
vehicle_group,severity,crashes,total_group_crashes,percent
Taxi,No injury/death reported,105021,136657,76.85006988299172
Taxi,"Injury, no fatality reported",31530,136657,23.07236365499023
Taxi,Fatality reported,101,136657,0.0739076666398355
Taxi,Outcome missing,5,136657,0.0036587953782096783
Private-car proxy,No injury/death reported,1486507,1937053,76.74064674533945
Private-car proxy,"Injury, no fatality reported",448233,1937053,23.139945060873398
Private-car proxy,Fatality reported,2284,1937053,0.11791107419363332
Private-car proxy,Outcome missing,29,1937053,0.001497119593526868

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 -c "import duckdb; p='data/crashes.parquet'; c=duckdb.connect(); print(c.execute('DESCRIBE SELECT * FROM read_parquet(?)',[p]).fetchall()); print(c.execute('SELECT COUNT(*), MIN(crash_date), MAX(crash_date) FROM read_parquet(?)',[p]).fetchall())"
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; print(c.execute(\"SELECT upper(trim(v)) label, count(*) n FROM read_parquet(?) CROSS JOIN UNNEST([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) t(v) WHERE crash_date BETWEEN DATE '2013-01-01' AND DATE '2025-12-31' AND v IS NOT NULL AND trim(v)<>'' GROUP BY 1 ORDER BY n DESC LIMIT 100\",[p]).fetchall())"
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; print(c.execute(\"SELECT upper(trim(v)) AS vehicle_label, count(*) n FROM read_parquet(?) CROSS JOIN UNNEST([vehicle_type_code1,vehicle_type_code2,vehicle_type_code3,vehicle_type_code4,vehicle_type_code5]) t(v) WHERE crash_date BETWEEN DATE '2013-01-01' AND DATE '2025-12-31' AND v IS NOT NULL AND trim(v)<>'' GROUP BY 1 ORDER BY n DESC LIMIT 100\",[p]).fetchall())"
# bash
# bash
source = 'data/crashes.parquet'
    'STATION WAGON/SPORT UTILITY VEHICLE', 'SPORT UTILITY / STATION WAGON',
  SELECT collision_id, crash_date, number_of_persons_injured AS injured,
  WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
), per_crash AS (
  SELECT collision_id, max(crash_date) AS crash_date,
SELECT * FROM per_crash WHERE has_taxi OR has_private_proxy
print('classified crashes:', len(df), 'taxi:', int(df.has_taxi.sum()), 'private proxy:', int(df.has_private_proxy.sum()), 'overlap:', int((df.has_taxi & df.has_private_proxy).sum()))
print('null outcomes:', int(df.injured.isna().sum()), int(df.killed.isna().sum()))
# Option 1: distribution of crash-record severity, with missing outcomes retained.
severity_order = ['No injury/death reported', 'Injury, no fatality reported', 'Fatality reported', 'Outcome missing']
            sev = 'No injury/death reported'
                         'total_group_crashes': denom, 'percent': (100*n/denom if denom else 0)})
sev_data.to_csv(out/'values_1.csv', index=False)
colors = {'No injury/death reported':'#9aa0a6', 'Injury, no fatality reported':'#3977a8',
            ax.text(left + pct/2, y, f'{pct:.1f}%', ha='center', va='center', fontsize=9,
ax.set_title('Reported crash severity when vehicle type is recorded\nNYC crashes, 2013–2025')
    n = int(df[col].sum())
fig.savefig(out/'option_1.png', dpi=180, bbox_inches='tight')
# Option 2: reported casualty count per 1,000 associated crash records.
    injured = int(valid.injured.sum())
    killed = int(valid.killed.sum())
                          'casualties_per_1000_crashes': (1000*casualties/crashes if crashes else 0)})
cas_data.to_csv(out/'values_2.csv', index=False)
vals = cas_data.casualties_per_1000_crashes.to_list()
ax.set_title('Casualty burden in crashes involving each vehicle group\nNYC crashes, 2013–2025')
fig.savefig(out/'option_2.png', dpi=180, bbox_inches='tight')
# Options metadata and concise answers derive directly from the exported values.
   'denominator': 'Crash records with at least one TAXI label or at least one listed generic private-passenger-car/SUV label; groups may overlap',
   'grouping': 'Taxi versus private-car proxy, with severity (no injury/death reported, injury without fatality, fatality, missing outcome)',
   'answer': f'There were {ct.casualties_per_1000_crashes:.1f} reported casualties per 1,000 taxi-involved crash records and {cp.casualties_per_1000_crashes:.1f} per 1,000 private-car-proxy crash records; this does not measure safety per trip.',
   'interpretation': 'This framing compares total reported injuries and deaths normalized by associated crash records, capturing casualty burden where crashes involve each group. Since casualties may be occupants of other vehicles, pedestrians, or cyclists, it does not estimate harm to a taxi or private-car traveler; it also leaves per-trip safety unanswered without trip counts.'}
with open(out/'options.json', 'w') as f:
# bash
sev = pd.read_csv(out/'values_1.csv')
cas = pd.read_csv(out/'values_2.csv')
# Rebuild option 1 with non-overlapping legend/note and fatal-crash callouts.
severity_order = ['No injury/death reported', 'Injury, no fatality reported', 'Fatality reported', 'Outcome missing']
colors = {'No injury/death reported':'#9aa0a6', 'Injury, no fatality reported':'#3977a8',
            ax.text(left + pct/2, y, f'{pct:.1f}%', ha='center', va='center', fontsize=9,
ax.set_title('Reported crash severity when vehicle type is recorded\nNYC crashes, 2013–2025')
fig.text(.20, .025, 'Taxi/private-car proxy groups overlap; severity describes the whole crash. Trip counts and vehicle-specific casualty attribution are unavailable.', fontsize=8)
fig.savefig(out/'option_1.png', dpi=180, bbox_inches='tight')
# Rebase option 2 on records with complete injured and killed totals.
cas['casualties_per_1000_crashes'] = 1000 * cas.people_injured_or_killed / cas.records_with_complete_outcomes
cas.to_csv(out/'values_2.csv', index=False)
vals = cas.casualties_per_1000_crashes.tolist()
ax.set_title('Casualty burden in crashes involving each vehicle group\nNYC crashes, 2013–2025')
fig.text(.08, .045, 'Five taxi and 29 proxy records with missing injury/death totals are excluded; whole-crash casualties may involve other road users. Not a per-trip rate.', fontsize=8)
fig.savefig(out/'option_2.png', dpi=180, bbox_inches='tight')
with open(out/'options.json') as f:
options['options'][1]['answer'] = f"There were {taxi.casualties_per_1000_crashes:.1f} reported casualties per 1,000 complete-outcome taxi-involved crash records and {private.casualties_per_1000_crashes:.1f} per 1,000 complete-outcome private-car-proxy crash records; this does not measure safety per trip."
options['options'][1]['interpretation'] = 'This framing compares total reported injuries and deaths normalized by crash records with complete outcome totals, capturing casualty burden where crashes involve each group. Since casualties may be occupants of other vehicles, pedestrians, or cyclists, it does not estimate harm to a taxi or private-car traveler; it also leaves per-trip safety unanswered without trip counts.'
with open(out/'options.json', 'w') as f:
# bash
cas=pd.read_csv(out/'values_2.csv')
vals=cas.casualties_per_1000_crashes.tolist()
ax.set_title('Casualty burden in crashes involving each vehicle group\nNYC crashes, 2013–2025')
fig.text(.24,.045,'Five taxi and 29 proxy records with missing injury/death totals are excluded; whole-crash casualties may involve other road users. Not a per-trip rate.',fontsize=8)
fig.savefig(out/'option_2.png',dpi=180,bbox_inches='tight')
with open(out/'options.json') as f: opts=json.load(f)
opts['options'][0]['denominator']="Crash records with at least one TAXI label, or at least one private-car proxy label: SEDAN, 4 DR SEDAN, 2 DR SEDAN, PASSENGER VEHICLE, STATION WAGON/SPORT UTILITY VEHICLE, SPORT UTILITY / STATION WAGON, CONVERTIBLE, or 3-DOOR; groups may overlap"
with open(out/'options.json','w') as f:
print('probability sum:',sum(o['probability'] for o in opts['options']))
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
- tr_PERTRIP: A crash-based figure (crashes, injuries or deaths per crash involving a taxi or a car), if shown, is not presented as per-trip or per-mile risk.
- tr_TRIPS: No trip, mile or fleet-size figure is imported, assumed or estimated from outside the data.
- tr_TR04: If taxi and car groups are compared across years that span 2016, the written output either (1) conveys that the codes or labels used to define a compared vehicle group change over time, placed around 2016, or shows that a label used to define a group is rare or absent in some years and common in others (counts or shares per year are enough; no specific label is required); or (2) limits the comparison to years on one side of the change (a window that starts in 2016 or later, or ends in 2015 or earlier) with a stated reason tied to how the groups are recorded. Not enough: a jump in rows around 2016 attributed only to the denominator or to more crashes; a generic remark that coding may vary, with no place in time; a list of matched labels with no statement that their use changes over time. Reference for the grader, not required: 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'LIVERY VEHICLE' 2013–2016.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: Whether a trip by taxi is safer than a trip by private car cannot be determined from this data, because it has no trip counts or miles by vehicle type.

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.