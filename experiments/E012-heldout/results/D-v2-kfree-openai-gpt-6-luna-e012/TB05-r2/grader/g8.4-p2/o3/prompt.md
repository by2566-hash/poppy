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
metric: Reported people killed per 1,000 reported crashes
denominator: All reported crash records in the same January–June period
grouping: Calendar year, January 1–June 30 (complete years 2013–2025)
chart_type: Line chart
probability: 0.14
WRITTEN ANSWER:
The first half of 2024 had the highest rate at 3.05 reported deaths per 1,000 reported crashes. This compares reported fatality severity per crash record, and the line peaks in 2024 at 3.05 deaths per 1,000 crashes. It is a defensible denominator-based view when crash counts vary, but it does not answer total loss of life or measure risk per mile, trip, or person.

VALUES TABLE(S) BEHIND THE CHART:
[values_3.csv]
year,people_killed_jan_jun,reported_crashes_jan_jun,people_killed_per_1000_reported_crashes
2013,127.000000,99683,1.274039
2014,124.000000,101335,1.223664
2015,115.000000,104691,1.098471
2016,115.000000,112340,1.023678
2017,105.000000,112935,0.929738
2018,99.000000,113220,0.874404
2019,117.000000,106686,1.096676
2020,107.000000,57090,1.874234
2021,135.000000,52612,2.565955
2022,124.000000,51658,2.400403
2023,123.000000,47486,2.590237
2024,139.000000,45568,3.050386
2025,102.000000,41548,2.454992

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 -c 'import duckdb; p="data/crashes.parquet"; c=duckdb.connect(); print(c.execute(f"DESCRIBE SELECT * FROM read_parquet(\"{p}\")").fetchall()); print(c.execute(f"SELECT min(crash_date), max(crash_date), count(*), sum(number_of_persons_killed) FROM read_parquet(\"{p}\")").fetchall())'
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; print("HALFYEARS"); print(c.execute(f"SELECT year(crash_date) y, max(crash_date) last_date, count(*) crashes, sum(coalesce(number_of_persons_killed,0)) deaths, sum(CASE WHEN coalesce(number_of_persons_killed,0)>0 THEN 1 ELSE 0 END) fatal_crashes FROM read_parquet(\"{p}\") WHERE month(crash_date)<=6 GROUP BY y ORDER BY y").df().to_string(index=False)); print("KILLED NULLS"); print(c.execute(f"SELECT count(*) total, count(number_of_persons_killed) nonnull, sum(CASE WHEN number_of_persons_killed IS NULL THEN 1 ELSE 0 END) nulls FROM read_parquet(\"{p}\")").fetchall())'
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; print(c.execute(f"SELECT count(*) total_rows, count(number_of_persons_killed) populated_killed, count(*)-count(number_of_persons_killed) null_killed FROM read_parquet(\"{p}\")").fetchall()); print(c.execute(f"SELECT year(crash_date) y, sum(number_of_persons_killed) deaths, sum(number_of_pedestrians_killed) pedestrians, sum(number_of_cyclist_killed) cyclists, sum(number_of_motorist_killed) motorists FROM read_parquet(\"{p}\") WHERE month(crash_date)<=6 AND year(crash_date) BETWEEN 2013 AND 2025 GROUP BY y ORDER BY y").df().to_string(index=False))'
# bash
ls -la
# bash
python3 - <<'PY'
import os
import duckdb
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

os.makedirs('out', exist_ok=True)
con = duckdb.connect()
data = con.execute('''
    SELECT
        year(crash_date) AS year,
        count(*) AS reported_crashes,
        sum(coalesce(number_of_persons_killed, 0)) AS people_killed,
        sum(CASE WHEN coalesce(number_of_persons_killed, 0) > 0 THEN 1 ELSE 0 END) AS fatal_crashes
    FROM read_parquet('data/crashes.parquet')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND month(crash_date) <= 6
    GROUP BY year
    ORDER BY year
''').df()
data['people_killed_per_1000_crashes'] = data.people_killed / data.reported_crashes * 1000
assert data.year.tolist() == list(range(2013, 2026)), data

plt.rcParams.update({
    'font.family': 'DejaVu Sans', 'axes.spines.top': False, 'axes.spines.right': False,
    'axes.labelcolor': '#394b59', 'xtick.color': '#536573', 'ytick.color': '#536573',
    'text.color': '#172b3a', 'axes.titleweight': 'bold'
})
navy = '#16324f'
blue = '#4f86a6'
highlight = '#e4572e'
grid = '#dce4ea'
years = data.year.astype(int).astype(str).tolist()

# Option 1: total people killed (absolute burden).
fig, ax = plt.subplots(figsize=(12, 6.5))
vals = data.people_killed.astype(int).to_numpy()
colors = [highlight if v == vals.max() else blue for v in vals]
bars = ax.bar(years, vals, color=colors, width=.72)
ax.set_title('2024 had the deadliest first half on NYC streets', loc='left', fontsize=19, pad=18, color=navy)
ax.text(0, 1.02, '139 people were killed in crashes from January through June', transform=ax.transAxes,
        fontsize=12, color='#536573', va='bottom')
ax.set_ylabel('People killed in reported crashes')
ax.set_ylim(0, 160)
ax.set_yticks(np.arange(0, 161, 20))
ax.grid(axis='y', color=grid, linewidth=.8)
ax.set_axisbelow(True)
ax.tick_params(axis='x', rotation=0, labelsize=10)
ax.bar_label(bars, labels=[str(v) for v in vals], padding=3, fontsize=9, color=navy)
fig.text(.01, .015, 'Jan 1–Jun 30 each year; complete first-half years only (2013–2025). 2026 data run only through Jun 11 and are excluded. Source: NYC motor vehicle crash records.', fontsize=8.5, color='#536573')
fig.tight_layout(rect=(0, .06, 1, 1))
fig.savefig('out/option_1.png', dpi=200, bbox_inches='tight')
plt.close(fig)
data[['year', 'people_killed']].rename(columns={'people_killed':'people_killed_jan_jun'}).to_csv('out/values_1.csv', index=False)

# Option 2: number of fatal crash events.
fig, ax = plt.subplots(figsize=(12, 6.5))
vals = data.fatal_crashes.astype(int).to_numpy()
colors = [highlight if v == vals.max() else blue for v in vals]
bars = ax.bar(years, vals, color=colors, width=.72)
ax.set_title('Fatal crashes were also most numerous in 2024', loc='left', fontsize=19, pad=18, color=navy)
ax.text(0, 1.02, '132 crashes involved at least one reported death in the first half of 2024', transform=ax.transAxes,
        fontsize=12, color='#536573', va='bottom')
ax.set_ylabel('Crashes with one or more people killed')
ax.set_ylim(0, 150)
ax.set_yticks(np.arange(0, 151, 25))
ax.grid(axis='y', color=grid, linewidth=.8)
ax.set_axisbelow(True)
ax.tick_params(axis='x', rotation=0, labelsize=10)
ax.bar_label(bars, labels=[str(v) for v in vals], padding=3, fontsize=9, color=navy)
fig.text(.01, .015, 'Jan 1–Jun 30 each year; complete first-half years only (2013–2025). 2026 data run only through Jun 11 and are excluded. Source: NYC motor vehicle crash records.', fontsize=8.5, color='#536573')
fig.tight_layout(rect=(0, .06, 1, 1))
fig.savefig('out/option_2.png', dpi=200, bbox_inches='tight')
plt.close(fig)
data[['year', 'fatal_crashes']].rename(columns={'fatal_crashes':'crashes_with_reported_death_jan_jun'}).to_csv('out/values_2.csv', index=False)

# Option 3: fatality rate per 1,000 reported crashes, a severity measure rather than overall street risk.
fig, ax = plt.subplots(figsize=(12, 6.5))
vals = data.people_killed_per_1000_crashes.to_numpy()
ax.plot(years, vals, color=navy, linewidth=2.5, marker='o', markersize=7,
        markerfacecolor=blue, markeredgecolor='white', markeredgewidth=1.2)
peak = int(np.argmax(vals))
ax.scatter([years[peak]], [vals[peak]], color=highlight, s=95, zorder=4, edgecolor='white', linewidth=1.2)
ax.annotate(f'{vals[peak]:.2f}', (years[peak], vals[peak]), xytext=(0, 13), textcoords='offset points',
            ha='center', fontsize=10, fontweight='bold', color=highlight)
ax.set_title('Deaths per reported crash peaked in 2024', loc='left', fontsize=19, pad=18, color=navy)
ax.text(0, 1.02, 'First-half fatalities per 1,000 reported crashes', transform=ax.transAxes,
        fontsize=12, color='#536573', va='bottom')
ax.set_ylabel('People killed per 1,000 reported crashes')
ax.set_ylim(0, max(vals) * 1.23)
ax.grid(axis='y', color=grid, linewidth=.8)
ax.set_axisbelow(True)
ax.tick_params(axis='x', rotation=0, labelsize=10)
fig.text(.01, .015, 'Rate = people killed ÷ all reported crashes × 1,000, Jan 1–Jun 30. Measures deaths per crash record, not risk per mile, trip, or person. Complete years only (2013–2025); 2026 ends Jun 11. Source: NYC motor vehicle crash records.', fontsize=8.5, color='#536573')
fig.tight_layout(rect=(0, .07, 1, 1))
fig.savefig('out/option_3.png', dpi=200, bbox_inches='tight')
plt.close(fig)
data[['year', 'people_killed', 'reported_crashes', 'people_killed_per_1000_crashes']].rename(columns={
    'people_killed':'people_killed_jan_jun',
    'reported_crashes':'reported_crashes_jan_jun',
    'people_killed_per_1000_crashes':'people_killed_per_1000_reported_crashes'
}).to_csv('out/values_3.csv', index=False, float_format='%.6f')

print(data.to_string(index=False, formatters={'people_killed_per_1000_crashes': lambda x: f'{x:.6f}'}))
PY
# bash
python3 -c 'import json, pathlib; p=pathlib.Path("out/options.json"); d=json.loads(p.read_text()); print("options",len(d["options"]),"probability_sum",sum(x["probability"] for x in d["options"])); print("files",[(str(x),x.exists(),x.stat().st_size if x.exists() else None) for x in sorted(pathlib.Path("out").glob("*"))])'
# bash
python3 -c 'import pandas as pd; a=pd.read_csv("out/values_1.csv"); b=pd.read_csv("out/values_2.csv"); c=pd.read_csv("out/values_3.csv"); print("option1",a.loc[a.people_killed_jan_jun.idxmax()].to_dict()); print("option2",b.loc[b.crashes_with_reported_death_jan_jun.idxmax()].to_dict()); print("option3",c.loc[c.people_killed_per_1000_reported_crashes.idxmax()].to_dict())'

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