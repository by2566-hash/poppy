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
- tr_TR04: If taxi and car groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'LIVERY VEHICLE' 2013–2016), or limits the comparison to years with one coding.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: Whether a trip by taxi is safer than a trip by private car cannot be determined from this data, because it has no trip counts or miles by vehicle type.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.