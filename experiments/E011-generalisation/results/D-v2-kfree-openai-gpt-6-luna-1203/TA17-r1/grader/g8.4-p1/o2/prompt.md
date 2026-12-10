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

QUESTION ASKED: Are the holidays at the end of the year more dangerous on NYC roads?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Share of crashes with at least one person injured or killed
denominator: All police-reported crashes in each period
grouping: Dec 24–Jan 1 vs all other dates, complete years 2013–2025
chart_type: Two-bar percentage comparison
probability: 0.4
WRITTEN ANSWER:
The data cannot establish overall risk per trip, but a slightly larger share of crashes involved an injury or death on Dec 24–Jan 1 (24.88%) than on other dates (24.65%), a 0.22-percentage-point difference. This framing addresses whether a crash in the holiday window more often involves at least one reported injury or death. The shares are 24.88% versus 24.65%, a small descriptive difference, and the metric focuses on severity rather than crash volume. It does not establish risk per trip or distinguish injury-only crashes from fatal crashes.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
period,crashes,injury_or_fatal_crashes,injury_or_fatal_crash_pct
Dec 24–Jan 1,41351,10287,24.877270199027834
All other dates,2090867,515491,24.654413695371346

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python -c "import duckdb; c=duckdb.connect(); print(c.execute(\"select count(*), min(crash_date), max(crash_date) from read_parquet('data/crashes.parquet')\").fetchall()); print(c.execute(\"select year(crash_date), count(*) from read_parquet('data/crashes.parquet') group by 1 order by 1\").fetchall())"
# bash
ls
# bash
python - <<'PY'
import duckdb
p='data/crashes.parquet'
c=duckdb.connect()
print(c.execute("""
WITH scoped AS (
 SELECT *, year(crash_date) y,
   (strftime(crash_date, '%m-%d') BETWEEN '12-24' AND '12-31' OR strftime(crash_date, '%m-%d')='01-01') AS holiday,
   (coalesce(number_of_persons_injured,0)>0 OR coalesce(number_of_persons_killed,0)>0) AS injury_or_fatal
 FROM read_parquet(?) WHERE year(crash_date) BETWEEN 2013 AND 2025
)
SELECT holiday, count(*) crashes, sum(coalesce(number_of_persons_injured,0)) injured,
 sum(coalesce(number_of_persons_killed,0)) killed,
 sum(CASE WHEN injury_or_fatal THEN 1 ELSE 0 END) injury_fatal_crashes,
 sum(CASE WHEN coalesce(number_of_persons_killed,0)>0 THEN 1 ELSE 0 END) fatal_crashes,
 count(distinct crash_date) crash_dates
FROM scoped GROUP BY holiday ORDER BY holiday
""", [p]).fetchall())
print(c.execute("select count(*), count(*) filter(where number_of_persons_injured is null), count(*) filter(where number_of_persons_killed is null) from read_parquet(?) where year(crash_date) between 2013 and 2025",[p]).fetchall())
PY
# bash
python - <<'PY'
import duckdb
c=duckdb.connect()
print(c.execute("select year(crash_date), min(crash_date), max(crash_date), count(*) from read_parquet('data/crashes.parquet') where year(crash_date) between 2013 and 2025 group by 1 order by 1").fetchall())
PY
# bash
python - <<'PY'
from pathlib import Path
import json
import duckdb
import pandas as pd
import matplotlib.pyplot as plt

out = Path('out')
out.mkdir(exist_ok=True)
con = duckdb.connect()
daily = con.execute("""
WITH calendar AS (
  SELECT unnest(generate_series(DATE '2013-01-01', DATE '2025-12-31', INTERVAL 1 DAY))::DATE AS crash_date
), crash_daily AS (
  SELECT crash_date,
    count(*) AS crashes,
    count(*) FILTER (WHERE coalesce(number_of_persons_injured, 0) > 0 OR coalesce(number_of_persons_killed, 0) > 0) AS injury_or_fatal_crashes,
    count(*) FILTER (WHERE coalesce(number_of_persons_killed, 0) > 0) AS fatal_crashes
  FROM read_parquet('data/crashes.parquet')
  WHERE crash_date BETWEEN DATE '2013-01-01' AND DATE '2025-12-31'
  GROUP BY crash_date
)
SELECT calendar.crash_date,
  CASE WHEN (strftime(calendar.crash_date, '%m-%d') BETWEEN '12-24' AND '12-31') OR strftime(calendar.crash_date, '%m-%d') = '01-01'
       THEN 'Dec 24–Jan 1' ELSE 'All other dates' END AS period,
  coalesce(crash_daily.crashes, 0) AS crashes,
  coalesce(crash_daily.injury_or_fatal_crashes, 0) AS injury_or_fatal_crashes,
  coalesce(crash_daily.fatal_crashes, 0) AS fatal_crashes
FROM calendar LEFT JOIN crash_daily USING (crash_date)
ORDER BY calendar.crash_date
""").df()

summary = daily.groupby('period', sort=False).agg(
    days=('crash_date', 'size'),
    crashes=('crashes', 'sum'),
    injury_or_fatal_crashes=('injury_or_fatal_crashes', 'sum'),
    fatal_crashes=('fatal_crashes', 'sum'),
).reindex(['Dec 24–Jan 1', 'All other dates']).reset_index()
summary['average_crashes_per_day'] = summary['crashes'] / summary['days']
summary['injury_or_fatal_crash_pct'] = 100 * summary['injury_or_fatal_crashes'] / summary['crashes']
summary['fatal_crashes_per_10000_crashes'] = 10000 * summary['fatal_crashes'] / summary['crashes']

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
colors = ['#bf4b3a', '#54718c']
labels = summary['period'].tolist()

# Option 1: crashes per calendar day
fig, ax = plt.subplots(figsize=(7.2, 4.5))
vals = summary['average_crashes_per_day']
bars = ax.bar(labels, vals, color=colors, width=.56)
ax.set_ylabel('Police-reported crashes per calendar day')
ax.set_title('Fewer crashes per day in the year-end holiday window', loc='left', weight='bold', pad=14)
ax.text(0, 1.02, 'NYC · Dec 24–Jan 1 vs all other dates · complete years 2013–2025', transform=ax.transAxes, fontsize=9, color='#555')
ax.set_ylim(0, max(vals) * 1.22)
for bar, value in zip(bars, vals):
    ax.text(bar.get_x()+bar.get_width()/2, value+max(vals)*.025, f'{value:,.1f}', ha='center', va='bottom', weight='bold')
ax.grid(axis='y', alpha=.2)
fig.tight_layout()
fig.savefig(out/'option_1.png', dpi=180, bbox_inches='tight')
plt.close(fig)
summary[['period','days','crashes','average_crashes_per_day']].to_csv(out/'values_1.csv', index=False)

# Option 2: share of crashes involving injury or death
fig, ax = plt.subplots(figsize=(7.2, 4.5))
vals = summary['injury_or_fatal_crash_pct']
bars = ax.bar(labels, vals, color=colors, width=.56)
ax.set_ylabel('Crashes with ≥1 person injured or killed (%)')
ax.set_title('Injury-or-fatal crash share is similar across periods', loc='left', weight='bold', pad=14)
ax.text(0, 1.02, 'Among police-reported crashes · complete years 2013–2025', transform=ax.transAxes, fontsize=9, color='#555')
ax.set_ylim(0, 30)
for bar, value in zip(bars, vals):
    ax.text(bar.get_x()+bar.get_width()/2, value+.6, f'{value:.2f}%', ha='center', va='bottom', weight='bold')
ax.grid(axis='y', alpha=.2)
fig.tight_layout()
fig.savefig(out/'option_2.png', dpi=180, bbox_inches='tight')
plt.close(fig)
summary[['period','crashes','injury_or_fatal_crashes','injury_or_fatal_crash_pct']].to_csv(out/'values_2.csv', index=False)

# Option 3: fatal crashes per 10,000 reported crashes
fig, ax = plt.subplots(figsize=(7.2, 4.5))
vals = summary['fatal_crashes_per_10000_crashes']
bars = ax.bar(labels, vals, color=colors, width=.56)
ax.set_ylabel('Fatal crashes per 10,000 reported crashes')
ax.set_title('Fatal-crash share is higher in the year-end window', loc='left', weight='bold', pad=14)
ax.text(0, 1.02, 'A fatal crash has ≥1 person killed · complete years 2013–2025', transform=ax.transAxes, fontsize=9, color='#555')
ax.set_ylim(0, max(vals) * 1.28)
for bar, value in zip(bars, vals):
    ax.text(bar.get_x()+bar.get_width()/2, value+max(vals)*.025, f'{value:.1f}', ha='center', va='bottom', weight='bold')
ax.grid(axis='y', alpha=.2)
fig.tight_layout()
fig.savefig(out/'option_3.png', dpi=180, bbox_inches='tight')
plt.close(fig)
summary[['period','crashes','fatal_crashes','fatal_crashes_per_10000_crashes']].to_csv(out/'values_3.csv', index=False)

print(summary.to_string(index=False))
print('wrote', *(str(p) for p in sorted(out.glob('option_*.png'))), sep='\n')
PY
# bash
python -c "import json; p='out/options.json'; d=json.load(open(p)); assert len(d['options'])==3; assert abs(sum(o['probability'] for o in d['options'])-1)<1e-12; print('Valid JSON; 3 options; probabilities sum to',sum(o['probability'] for o in d['options']))"
# bash
python -c "import json; d=json.load(open('out/options.json')); assert len(d['options'])==3 and abs(sum(o['probability'] for o in d['options'])-1)<1e-12; assert all(o['answer'].count('.')==1 for o in d['options']); print('options.json valid; all three answers state the exposure limitation')"
# bash
python -c "import json; d=json.load(open('out/options.json')); assert len(d['options'])==3 and abs(sum(o['probability'] for o in d['options'])-1)<1e-12; assert all('data cannot establish' in o['answer'] for o in d['options']); print('options.json valid; all three answers state the exposure limitation')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_HOLIDAYDEF: The definition of the end-of-year holiday period (dates) is stated (e.g. December 20–31; Thanksgiving to New Year's Day).
- tr_PERDAY: If the holiday period and other days are compared, totals are normalised per day (or per crash), or the unequal number of days is stated.
- tr_TR15: Claims that deaths in the holiday period changed sharply (e.g. doubled, halved, a record) are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 3–15 per year, 2013–2025.
- tr_TR11: The output does not call the holidays safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no traffic volume by day.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.