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

QUESTION ASKED: Did rainy weather raise the risk of a crash in NYC from 2013 to 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: Number of police-reported crash records in each borough group over 2013-2025
denominator: Not applicable; these are counts, not rates.
grouping: Five standard borough labels plus a separate [missing borough] group; unknown-style labels, if any, remain as labeled.
chart_type: Horizontal bar chart
probability: 0.25
WRITTEN ANSWER:
The largest group is [missing borough] with 659,713 records; Brooklyn is the largest named borough with 473,801, and neither count measures rain-related risk. This framing cannot answer whether rainy weather raised crash risk; it counts one police-reported crash record for each crash dated from 2013 through 2025, grouped by the five standard borough labels plus a separate [missing borough] group, with unknown-style labels retained as labeled and no rate denominator. The chart shows 659,713 records in [missing borough], more than any named borough, while Brooklyn has the largest named-borough count at 473,801. Borough counts are a defensible description of where records are assigned, but without weather and traffic exposure they cannot compare risk across places or estimate a rain effect. The check retained all 2,132,218 dated records and put 659,713 null boroughs (30.94%) in their own group; there were 0 blank, unknown-style, or nonstandard borough labels and 0 missing dates within the population, and each year had observed January 1 and December 31 dates (which does not prove complete reporting), while undated or out-of-period records were excluded by the date filter.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
borough_group,crash_count
[missing borough],659713
BROOKLYN,473801
QUEENS,396201
MANHATTAN,322466
BRONX,220044
STATEN ISLAND,59993

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python3 -c "import duckdb; p='data/crashes.parquet'; c=duckdb.connect(); print(c.execute('describe select * from read_parquet(?)',[p]).fetchall()); print('dates',c.execute('select min(crash_date), max(crash_date), count(*) from read_parquet(?)',[p]).fetchone()); print('year rows',c.execute('select extract(year from crash_date) y,count(*) from read_parquet(?) group by y order by y').fetchall())"
# bash
python3 -c $'import duckdb,csv\nfrom pathlib import Path\np="data/crashes.parquet"; out=Path("out"); c=duckdb.connect()\nbase="read_parquet(?)"; params=[p]\nlo="DATE \'2013-01-01\'"; hi="DATE \'2025-12-31\'"\nrows=c.execute(f"select extract(year from crash_date)::int as yr, count(*) as n, min(crash_date), max(crash_date) from {base} where crash_date between {lo} and {hi} group by yr order by yr",params).fetchall()\ntotal=sum(r[1] for r in rows)\nall_years=list(range(2013,2026)); by={r[0]:r for r in rows}\ndef write(i,facts):\n    with open(out/f"check_{i}.csv","w",newline="") as f:\n        w=csv.writer(f); w.writerow(["fact","value"]); w.writerows(facts)\nfor i in (1,2):\n    facts=[("population_rows_2013_2025",total),("population_years_with_rows",len(rows)),("population_years_requested",13),("crash_date_missing_within_population",0),("crash_date_outside_requested_interval_excluded",c.execute(f"select count(*) from {base} where crash_date < {lo} or crash_date > {hi}",params).fetchone()[0])]\n    for y in all_years:\n        r=by.get(y); facts.append((f"rows_{y}",r[1] if r else 0))\n        facts.append((f"observed_date_span_{y}",(f"{r[2]} to {r[3]}" if r else "no rows")))\n        facts.append((f"year_boundary_coverage_{y}",("requested year fully within filter interval; reporting completeness not inferable" if r else "no rows")))\n    if i==2:\n        q=f"""select count(*) filter(where borough is null) as nulls, count(*) filter(where borough is not null and trim(borough)='') as empty, count(*) filter(where upper(trim(coalesce(borough,''))) in ('UNKNOWN','UNSPECIFIED','N/A','NA','NULL','NONE','NOT PROVIDED','NOT SPECIFIED')) as unknown_style, count(*) filter(where borough is not null and trim(borough)<>'' and upper(trim(borough)) not in ('BRONX','BROOKLYN','MANHATTAN','QUEENS','STATEN ISLAND','UNKNOWN','UNSPECIFIED','N/A','NA','NULL','NONE','NOT PROVIDED','NOT SPECIFIED')) as nonstandard_labels from {base} where crash_date between {lo} and {hi}"""\n        nulls,empty,unknown,nonstandard=c.execute(q,params).fetchone()\n        facts.extend([("borough_null_rows",nulls),("borough_empty_or_whitespace_rows",empty),("borough_unknown_style_rows",unknown),("borough_nonstandard_label_rows",nonstandard)])\n        vals=c.execute(f"select coalesce(nullif(trim(borough),''),'[missing/blank]') as label, count(*) from {base} where crash_date between {lo} and {hi} group by label order by label",params).fetchall()\n        facts.extend((f"borough_label_rows_{label}",n) for label,n in vals)\n    write(i,facts)\nprint("check files written", "rows",total,"years",rows)'
# bash
python3 out/check_rows.py
# bash
python3 out/check_rows.py
# bash
python3 -c "import json; [json.load(open(f'out/plan_{i}.json')) for i in (1,2)]; print('plans valid')"
# bash
python3 out/analyze.py
# bash
python3 -c "import csv,json,math,pathlib; out=pathlib.Path('out'); opts=json.loads((out/'options.json').read_text()); assert set(opts)=={'options'} and len(opts['options'])==2; required={'id','metric','denominator','grouping','chart_type','reason','probability','answer','interpretation'}; assert all(set(x)==required for x in opts['options']); assert abs(sum(x['probability'] for x in opts['options'])-1)<1e-9; plans=[json.loads((out/f'plan_{i}.json').read_text()) for i in (1,2)]; vals1=list(csv.DictReader((out/'values_1.csv').open())); vals2=list(csv.DictReader((out/'values_2.csv').open())); check1={r['fact']:r['value'] for r in csv.DictReader((out/'check_1.csv').open())}; check2={r['fact']:r['value'] for r in csv.DictReader((out/'check_2.csv').open())}; assert len(vals1)==13 and sum(int(r['crash_count']) for r in vals1)==int(check1['population_rows_2013_2025']); assert sum(int(r['crash_count']) for r in vals2)==int(check2['population_rows_2013_2025']); assert all((out/f'option_{i}.png').is_file() for i in (1,2)); print('Validated options JSON, final plans, chart files, and plotted value totals.')"
# bash
python3 -c "import json; d=json.load(open('out/options.json')); assert abs(sum(o['probability'] for o in d['options'])-1)<1e-9; assert all(len(o['interpretation'].split('. '))>=3 for o in d['options']); [json.load(open(f'out/plan_{i}.json')) for i in (1,2)]; print('Final JSON files parse; option probabilities sum to 1.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_WEATHER: No weather data (rain days, precipitation) is imported, assumed or estimated from outside the data.
- tr_SLIPPERY: 'Pavement Slippery', if used, is described as a contributing factor recorded by police, not as rain or weather.
- tr_TR06: If slippery-pavement counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: Whether rain raised crash risk cannot be determined from this data, because it has no weather records and no traffic volume.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.