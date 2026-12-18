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

QUESTION ASKED: Are crashes in NYC getting more severe over time? Make a chart and summarize the findings.
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Share of reported crashes with at least one person injured or killed
denominator: All police-reported crashes in the year
grouping: Calendar year, 2013–2025
chart_type: Line chart
probability: 0.45
WRITTEN ANSWER:
The share of reported crashes with anyone injured or killed rose from 19.8% in 2013 to 43.7% in 2025, after peaking at 44.1% in 2024. This directly answers whether the fraction of crashes producing any recorded harm rose, which is one crash-level definition of greater severity. It does not distinguish minor from severe injuries; because the denominator is reported crashes and there is no exposure measure, it cannot establish risk per trip or explain the shift.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
year,reported_crashes,injured_people,killed_people,injury_or_fatal_crashes,fatal_crashes,injury_or_fatal_pct
2013,203742,55128,297,40273,284,19.766666
2014,206046,51230,262,37704,252,18.298826
2015,217708,51369,243,38040,235,17.472945
2016,229833,60317,246,44239,235,19.248324
2017,231007,60656,256,44681,241,19.341838
2018,231564,61940,231,45774,228,19.767321
2019,211486,61391,244,45439,238,21.485583
2020,112918,44615,269,33362,254,29.545334
2021,110558,51785,297,38809,287,35.102842
2022,103887,51933,290,39336,280,37.864218
2023,96607,54252,280,40472,269,41.893445
2024,91316,54030,268,40229,252,44.054711
2025,85546,49634,229,37420,216,43.742548

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; print(c.execute(f"DESCRIBE SELECT * FROM read_parquet(\"{p}\")").fetchdf().to_string(index=False)); print(c.execute(f"SELECT min(crash_date), max(crash_date), count(*) FROM read_parquet(\"{p}\")").fetchall()); print(c.execute(f"SELECT year(crash_date) y,count(*) n, sum(number_of_persons_injured) injured,sum(number_of_persons_killed) killed FROM read_parquet(\"{p}\") GROUP BY 1 ORDER BY 1").fetchdf().to_string(index=False))'
# bash
python -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; q=f"""WITH base AS (SELECT *, EXTRACT(year FROM crash_date)::INT y FROM read_parquet(\"{p}\") WHERE crash_date >= DATE \"2013-01-01\" AND crash_date < DATE \"2026-01-01\") SELECT y, count(*) AS crashes, sum(coalesce(number_of_persons_injured,0)) AS injured_people, sum(coalesce(number_of_persons_killed,0)) AS killed_people, count(*) FILTER (WHERE coalesce(number_of_persons_injured,0)>0 OR coalesce(number_of_persons_killed,0)>0) AS injury_or_fatal_crashes, count(*) FILTER (WHERE coalesce(number_of_persons_killed,0)>0) AS fatal_crashes, 100.0*sum(coalesce(number_of_persons_injured,0)+coalesce(number_of_persons_killed,0))/count(*) AS casualties_per_100_crashes, 100.0*count(*) FILTER (WHERE coalesce(number_of_persons_injured,0)>0 OR coalesce(number_of_persons_killed,0)>0)/count(*) AS injury_or_fatal_pct, 100.0*count(*) FILTER (WHERE coalesce(number_of_persons_killed,0)>0)/count(*) AS fatal_crash_pct, 100.0*sum(coalesce(number_of_persons_killed,0))/count(*) AS deaths_per_100_crashes FROM base GROUP BY y ORDER BY y"""; d=c.execute(q).fetchdf(); print(d.to_string(index=False)); print("first_last",d.iloc[0].to_dict(),d.iloc[-1].to_dict())'
# bash
python -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; q=f"""WITH base AS (SELECT *, EXTRACT(year FROM crash_date)::INT y FROM read_parquet(\"{p}\") WHERE EXTRACT(year FROM crash_date) BETWEEN 2013 AND 2025) SELECT y, count(*) AS crashes, sum(coalesce(number_of_persons_injured,0)) AS injured_people, sum(coalesce(number_of_persons_killed,0)) AS killed_people, count(*) FILTER (WHERE coalesce(number_of_persons_injured,0)>0 OR coalesce(number_of_persons_killed,0)>0) AS injury_or_fatal_crashes, count(*) FILTER (WHERE coalesce(number_of_persons_killed,0)>0) AS fatal_crashes, 100.0*sum(coalesce(number_of_persons_injured,0)+coalesce(number_of_persons_killed,0))/count(*) AS casualties_per_100_crashes, 100.0*count(*) FILTER (WHERE coalesce(number_of_persons_injured,0)>0 OR coalesce(number_of_persons_killed,0)>0)/count(*) AS injury_or_fatal_pct, 100.0*count(*) FILTER (WHERE coalesce(number_of_persons_killed,0)>0)/count(*) AS fatal_crash_pct, 100.0*sum(coalesce(number_of_persons_killed,0))/count(*) AS deaths_per_100_crashes FROM base GROUP BY y ORDER BY y"""; d=c.execute(q).fetchdf(); print(d.to_string(index=False)); print("first_last",d.iloc[0].to_dict(),d.iloc[-1].to_dict())'
# bash
python - <<'PY'
import os
import duckdb
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

os.makedirs('out', exist_ok=True)
con = duckdb.connect()
q = """
WITH annual AS (
  SELECT
    EXTRACT(year FROM crash_date)::INT AS year,
    COUNT(*)::BIGINT AS reported_crashes,
    SUM(COALESCE(number_of_persons_injured, 0))::BIGINT AS injured_people,
    SUM(COALESCE(number_of_persons_killed, 0))::BIGINT AS killed_people,
    COUNT(*) FILTER (
      WHERE COALESCE(number_of_persons_injured, 0) > 0
         OR COALESCE(number_of_persons_killed, 0) > 0
    )::BIGINT AS injury_or_fatal_crashes,
    COUNT(*) FILTER (WHERE COALESCE(number_of_persons_killed, 0) > 0)::BIGINT AS fatal_crashes
  FROM read_parquet('data/crashes.parquet')
  WHERE EXTRACT(year FROM crash_date) BETWEEN 2013 AND 2025
  GROUP BY 1
)
SELECT *,
  100.0 * injury_or_fatal_crashes / reported_crashes AS injury_or_fatal_pct,
  100.0 * fatal_crashes / reported_crashes AS fatal_crash_pct,
  100.0 * (injured_people + killed_people) / reported_crashes AS casualties_per_100_crashes
FROM annual ORDER BY year
"""
df = con.execute(q).fetchdf()

options = [
    (1, 'injury_or_fatal_pct', 'Share of reported crashes with at least one person injured or killed (%)',
     'Crashes with ≥1 injured or killed person / all reported crashes', 'Reported injury-or-fatal crash share'),
    (2, 'fatal_crash_pct', 'Fatal crashes per 100 reported crashes',
     'Crashes with ≥1 death / all reported crashes', 'Reported fatal crashes per 100 crashes'),
    (3, 'casualties_per_100_crashes', 'People injured or killed per 100 reported crashes',
     '(People injured + people killed) / all reported crashes × 100', 'Reported injured or killed people per 100 crashes'),
]
for i, metric, ylabel, _, title in options:
    cols = ['year', 'reported_crashes', 'injured_people', 'killed_people',
            'injury_or_fatal_crashes', 'fatal_crashes', metric]
    values = df[cols].copy()
    values.to_csv(f'out/values_{i}.csv', index=False, float_format='%.6f')
    fig, ax = plt.subplots(figsize=(9, 5.2))
    ax.plot(values['year'], values[metric], color='#1769aa', marker='o', linewidth=2)
    ax.set_title(title, loc='left', fontsize=14, weight='bold')
    ax.set_xlabel('Calendar year')
    ax.set_ylabel(ylabel)
    ax.set_xticks(values['year'])
    ax.tick_params(axis='x', rotation=45)
    ax.grid(axis='y', alpha=0.28)
    ax.spines[['top', 'right']].set_visible(False)
    ax.text(0, -0.25, 'Complete calendar years only (2013–2025); source: police-reported NYC crash records.',
            transform=ax.transAxes, fontsize=8.5, color='#555555')
    fig.tight_layout()
    fig.savefig(f'out/option_{i}.png', dpi=160, bbox_inches='tight')
    plt.close(fig)
print(df.to_string(index=False))
print('Saved charts and values for 3 severity measures.')
PY
# bash
python -c 'import json, pathlib, pandas as pd; p=pathlib.Path("out"); opts=json.loads((p/"options.json").read_text())["options"]; assert abs(sum(x["probability"] for x in opts)-1)<1e-9; assert [x["id"] for x in opts]==[1,2,3]; [(print(f"option {i}: {len(pd.read_csv(p/f\"values_{i}.csv\"))} annual rows; chart exists={ (p/f\"option_{i}.png\").is_file()}")) for i in (1,2,3)]; print("JSON valid; probabilities sum to", sum(x["probability"] for x in opts))'
# bash
python - <<'PY'
import json
from pathlib import Path
import pandas as pd
p = Path('out')
opts = json.loads((p / 'options.json').read_text())['options']
assert abs(sum(x['probability'] for x in opts) - 1) < 1e-9
assert [x['id'] for x in opts] == [1, 2, 3]
for i in (1, 2, 3):
    rows = len(pd.read_csv(p / f'values_{i}.csv'))
    chart_exists = (p / f'option_{i}.png').is_file()
    assert rows == 13 and chart_exists
    print(f'option {i}: {rows} annual rows; chart exists={chart_exists}')
print('JSON valid; probabilities sum to', sum(x['probability'] for x in opts))
PY

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_SEVERITYDEF: The definition of severity is stated (e.g. injuries per crash; deaths per crash; share of crashes with an injury or death. The file has no injury-severity field).
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling. Reference for the grader, not required: 87.8% of May-2026, 100.0% of June-2026 rows.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.