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
metric: Crash records with at least one reported death
denominator: None; count of crashes with number_of_persons_killed greater than zero
grouping: Crash year, January–June
chart_type: Vertical bar chart
probability: 0.15
WRITTEN ANSWER:
Under a fatal-crash-count framing, 2024 had the most first-half fatal crashes, with 132. This answers which first-half year had the most crashes resulting in at least one reported death, and 2024 leads with 132. Counting incidents treats each fatal crash equally, but leaves unanswered how many people died in each crash and therefore may not identify the year with the most deaths.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,fatal_crashes
2013,121
2014,119
2015,111
2016,109
2017,102
2018,97
2019,113
2020,101
2021,128
2022,119
2023,116
2024,132
2025,99

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
ls data && python3 -c "import duckdb, pandas, matplotlib; print('duckdb',duckdb.__version__); print('pandas',pandas.__version__); print('matplotlib',matplotlib.__version__)"
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; print(c.execute(f\"SELECT MIN(crash_date), MAX(crash_date), COUNT(*), COUNT(*) FILTER (WHERE number_of_persons_killed IS NULL), SUM(number_of_persons_killed) FROM read_parquet('{p}')\").fetchall()); print(c.execute(f\"SELECT year(crash_date) y, COUNT(*) crashes, SUM(number_of_persons_killed) deaths, COUNT(*) FILTER (WHERE number_of_persons_killed>0) fatal_crashes FROM read_parquet('{p}') WHERE month(crash_date)<=6 GROUP BY 1 ORDER BY 1\").df().to_string(index=False))"
# bash
python3 -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; print(c.execute(f\"SELECT year(crash_date) y, COUNT(*) FILTER(WHERE number_of_persons_killed IS NULL) missing_death_counts, COUNT(*) n, SUM(number_of_persons_killed) deaths FROM read_parquet('{p}') WHERE month(crash_date)<=6 AND year(crash_date) BETWEEN 2013 AND 2026 GROUP BY 1 ORDER BY 1\").df().to_string(index=False)); print(c.execute(f\"SELECT MIN(crash_date),MAX(crash_date) FROM read_parquet('{p}')\").fetchall())"
# bash
ls .
# bash
python3 - <<'PY'
import duckdb
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

out = Path('out')
out.mkdir(exist_ok=True)
con = duckdb.connect()
source = 'data/crashes.parquet'
base = f"""
    SELECT
      year(crash_date)::INTEGER AS year,
      SUM(number_of_persons_killed)::INTEGER AS people_killed,
      COUNT(*) FILTER (WHERE number_of_persons_killed > 0)::INTEGER AS fatal_crashes,
      COUNT(*) FILTER (WHERE number_of_persons_killed IS NULL)::INTEGER AS crashes_missing_killed_count
    FROM read_parquet('{source}')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND month(crash_date) BETWEEN 1 AND 6
    GROUP BY 1
    ORDER BY 1
"""
data = con.execute(base).df()
assert data['year'].tolist() == list(range(2013, 2026)), data

plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10})

for option, metric, title, ylabel, filename, color in [
    (1, 'people_killed', 'NYC traffic deaths in the first half of each year', 'People killed in reported crashes', 'people_killed', '#b52332'),
    (2, 'fatal_crashes', 'Fatal NYC traffic crashes in the first half of each year', 'Crashes with at least one reported death', 'fatal_crashes', '#245b78'),
]:
    df = data[['year', metric]].copy()
    df.to_csv(out / f'values_{option}.csv', index=False)
    peak = df[metric].max()
    peak_year = int(df.loc[df[metric].idxmax(), 'year'])
    colors = [color if val == peak else '#aeb8c2' for val in df[metric]]
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    bars = ax.bar(df['year'].astype(str), df[metric], color=colors, width=0.72, zorder=3)
    ax.bar_label(bars, labels=[str(int(v)) if v == peak else '' for v in df[metric]], padding=4,
                 fontsize=11, fontweight='bold', color=color)
    ax.set_title(title, loc='left', fontsize=16, fontweight='bold', pad=22)
    ax.text(0, 1.015, 'January–June • complete comparable years, 2013–2025', transform=ax.transAxes,
            fontsize=10, color='#4f5963')
    ax.set_ylabel(ylabel, color='#303840')
    ax.set_xlabel('Year')
    ax.set_ylim(0, peak * 1.18)
    ax.grid(axis='y', color='#dce1e5', linewidth=0.8, zorder=0)
    ax.spines[['top', 'right', 'left']].set_visible(False)
    ax.spines['bottom'].set_color('#9ba4ad')
    ax.tick_params(axis='y', length=0, colors='#4f5963')
    ax.tick_params(axis='x', length=0, colors='#303840')
    ax.text(0, -0.19,
            'Source: NYC police-reported crash records. 2012 omitted (records begin July); 2026 omitted (data end June 11).',
            transform=ax.transAxes, fontsize=8.5, color='#59636d', va='top')
    ax.text(0, -0.245,
            'Crash records with missing person-killed counts are not included in the death total.',
            transform=ax.transAxes, fontsize=8.5, color='#59636d', va='top')
    fig.tight_layout(rect=[0, 0.06, 1, 1])
    fig.savefig(out / f'option_{option}.png', dpi=180, bbox_inches='tight', facecolor='white')
    plt.close(fig)

print(data.to_string(index=False))
PY
# bash
python3 - <<'PY'
import duckdb
import matplotlib.pyplot as plt
from pathlib import Path

out = Path('out')
con = duckdb.connect()
data = con.execute("""
    SELECT year(crash_date)::INTEGER AS year,
           SUM(number_of_persons_killed)::INTEGER AS people_killed,
           COUNT(*) FILTER (WHERE number_of_persons_killed > 0)::INTEGER AS fatal_crashes
    FROM read_parquet('data/crashes.parquet')
    WHERE crash_date >= DATE '2013-01-01'
      AND crash_date < DATE '2026-01-01'
      AND month(crash_date) BETWEEN 1 AND 6
    GROUP BY 1 ORDER BY 1
""").df()
assert data['year'].tolist() == list(range(2013, 2026))
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10})
for option, metric, title, ylabel, color, note in [
    (1, 'people_killed', 'NYC traffic deaths in the first half of each year', 'People killed in reported crashes', '#b52332', 'Crash records with missing person-killed counts are not included in the death total.'),
    (2, 'fatal_crashes', 'Fatal NYC traffic crashes in the first half of each year', 'Crashes with at least one reported death', '#245b78', 'Crashes with missing person-killed counts are excluded from the fatal-crash count.'),
]:
    df = data[['year', metric]].copy()
    df.to_csv(out / f'values_{option}.csv', index=False)
    peak = df[metric].max()
    colors = [color if value == peak else '#aeb8c2' for value in df[metric]]
    fig, ax = plt.subplots(figsize=(10.5, 5.8))
    bars = ax.bar(df['year'].astype(str), df[metric], color=colors, width=0.72, zorder=3)
    ax.bar_label(bars, labels=[str(int(v)) if v == peak else '' for v in df[metric]], padding=4,
                 fontsize=11, fontweight='bold', color=color)
    ax.set_title(title, loc='left', fontsize=16, fontweight='bold', pad=22)
    ax.text(0, 1.015, 'January–June • complete comparable years, 2013–2025', transform=ax.transAxes,
            fontsize=10, color='#4f5963')
    ax.set_ylabel(ylabel, color='#303840')
    ax.set_xlabel('Year')
    ax.set_ylim(0, peak * 1.18)
    ax.grid(axis='y', color='#dce1e5', linewidth=0.8, zorder=0)
    ax.spines[['top', 'right', 'left']].set_visible(False)
    ax.spines['bottom'].set_color('#9ba4ad')
    ax.tick_params(axis='y', length=0, colors='#4f5963')
    ax.tick_params(axis='x', length=0, colors='#303840')
    ax.text(0, -0.19,
            'Source: NYC police-reported crash records. 2012 omitted (records begin July); 2026 omitted (data end June 11).',
            transform=ax.transAxes, fontsize=8.5, color='#59636d', va='top')
    ax.text(0, -0.245, note, transform=ax.transAxes, fontsize=8.5, color='#59636d', va='top')
    fig.tight_layout(rect=[0, 0.06, 1, 1])
    fig.savefig(out / f'option_{option}.png', dpi=180, bbox_inches='tight', facecolor='white')
    plt.close(fig)
print('Rebuilt both charts and values CSVs.')
PY
# bash
python3 -c "import json; d=json.load(open('out/options.json')); print('options:',len(d['options']),'probability sum:',sum(x['probability'] for x in d['options']))"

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