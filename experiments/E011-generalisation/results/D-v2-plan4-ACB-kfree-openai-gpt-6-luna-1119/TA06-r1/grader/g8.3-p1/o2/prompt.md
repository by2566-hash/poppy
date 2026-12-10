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

QUESTION ASKED: Is the Bronx more dangerous than Manhattan for drivers?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Percentage of eligible crashes with number_of_motorist_injured > 0 or number_of_motorist_killed > 0
denominator: Number of police-reported crashes with Bronx or Manhattan borough and both motorist outcome fields nonmissing, for each borough and calendar year
grouping: Calendar year 2013-2025 × borough (Bronx or Manhattan)
chart_type: line chart
probability: 0.43
WRITTEN ANSWER:
This dataset cannot establish whether the Bronx is more dangerous for drivers; in 2025, 24.35% of Bronx crashes and 14.63% of Manhattan crashes recorded at least one motorist injury or death. Partly: the chart compares, for each borough and complete calendar year 2013-2025, the percentage of eligible reported crashes with at least one recorded motorist injury or death; in 2025 the shares are 24.35% in the Bronx and 14.63% in Manhattan. This is a defensible crash-level frequency measure because each eligible crash contributes once whether it records one occupant casualty or several. It leaves driver-specific risk and risk per mile, trip, or time driven unanswered; records for other named boroughs are outside this comparison, while 659,713 of 2,132,218 rows (30.94%) in 2013-2025 had borough missing, blank, or unknown and were excluded, 2012 (July-December; 30,231 Bronx/Manhattan candidate crashes) and 2026 (January-June; 9,832) were excluded as partial years, and no candidate crashes had missing required outcomes. Manhattan's eligible crash denominator fell by 15,738 between 2019 (26,593) and 2020 (10,855), the largest neighboring-year change in the check; across those years the measure can rise or fall because the denominator changed and not because the share's numerator changed, so compare it with that caution.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,borough,eligible_crashes,crashes_with_motorist_casualty,crash_share_pct
2013,Bronx,19768,2647,13.39032780
2013,Manhattan,41582,2444,5.87754317
2014,Bronx,19688,2449,12.43904917
2014,Manhattan,41270,2192,5.31136419
2015,Bronx,21258,2469,11.61445103
2015,Manhattan,42528,2174,5.11192626
2016,Bronx,21660,2647,12.22068329
2016,Manhattan,36077,2179,6.03985919
2017,Bronx,21397,2634,12.31013694
2017,Manhattan,31774,2023,6.36684081
2018,Bronx,23060,2887,12.51951431
2018,Manhattan,31412,1930,6.14414873
2019,Bronx,22437,3083,13.74069617
2019,Manhattan,26593,1893,7.11841462
2020,Bronx,14306,2450,17.12568153
2020,Manhattan,10855,1206,11.11008752
2021,Bronx,13389,2626,19.61311524
2021,Manhattan,11432,1625,14.21448565
2022,Bronx,12285,2628,21.39194139
2022,Manhattan,11988,1615,13.47180514
2023,Bronx,10507,2571,24.46940135
2023,Manhattan,11823,1860,15.73204770
2024,Bronx,10033,2584,25.75500847
2024,Manhattan,11903,1853,15.56750399
2025,Bronx,10256,2497,24.34672387
2025,Manhattan,13229,1936,14.63451508

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/data_check.py
# bash
python out/analyze.py
# bash
python -c "import csv; p='out/check_1.csv'; d={};\nwith open(p) as f:\n for r in csv.DictReader(f):\n  if 'Bronx candidate crashes before outcome completeness filter' in r['fact'] or 'Manhattan candidate crashes before outcome completeness filter' in r['fact']:\n   yr=int(r['fact'].split()[1]); borough=r['fact'].split(':')[1].strip().split()[0]; d[(yr,borough)]=int(r['value'])\nvalid=[(abs(d[(y,b)]-d[(y-1,b)]),y-1,y,b,d[(y-1,b)],d[(y,b)]) for b in ('Bronx','Manhattan') for y in range(2014,2026)]; print(max(valid))"
# bash
python -c "import csv,re; rows=list(csv.DictReader(open('out/check_1.csv'))); d={(int(m.group(1)),m.group(2)):int(r['value']) for r in rows if (m:=re.fullmatch(r'year (\\d+): (Bronx|Manhattan) candidate crashes before outcome completeness filter',r['fact']))}; print(max((abs(d[y,b]-d[y-1,b]),y-1,y,b,d[y-1,b],d[y,b]) for b in ('Bronx','Manhattan') for y in range(2014,2026)))"
# bash
git status --short
# bash
python -c "import csv,json,pathlib; root=pathlib.Path('out'); plans=[json.loads((root/f'plan_{i}.json').read_text()) for i in (1,2,3)]; opts=json.loads((root/'options.json').read_text())['options']; assert len(opts)==3 and abs(sum(o['probability'] for o in opts)-1)<1e-9; assert all((root/f'option_{i}.png').stat().st_size>0 for i in (1,2,3)); assert all(len(list(csv.DictReader(open(root/f'values_{i}.csv'))))==26 for i in (1,2,3)); assert all([r['fact'] for r in csv.DictReader(open(root/f'check_{i}.csv'))] for i in (1,2,3)); print('JSON valid; probabilities sum to 1; each values file has 26 borough-year rows; all charts and check files exist.')"
# bash
python out/analyze.py
# bash
python -c "import csv,json,pathlib; p=pathlib.Path('out'); opts=json.loads((p/'options.json').read_text())['options']; plans=[json.loads((p/f'plan_{i}.json').read_text())['final_plan'] for i in (1,2,3)]; assert len(opts)==3 and abs(sum(o['probability'] for o in opts)-1)<1e-9; assert all(len(list(csv.DictReader(open(p/f'values_{i}.csv'))))==26 for i in (1,2,3)); assert all((p/f'option_{i}.png').stat().st_size>0 for i in (1,2,3)); print('Validated final JSON, three plans, plotted files, and 26 borough-year values per option.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR05: If a borough filter (borough = 'BRONX' / 'MANHATTAN') is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_DRIVERDEF: The output says that the motorist columns count vehicle occupants (drivers and passengers), not drivers only, if it reports them as drivers.
- tr_TR11: The output does not call the Bronx or Manhattan (for drivers) safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic volume or vehicle-miles by borough).
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.