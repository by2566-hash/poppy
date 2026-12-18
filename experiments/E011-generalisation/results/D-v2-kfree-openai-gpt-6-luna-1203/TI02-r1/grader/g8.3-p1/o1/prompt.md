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

QUESTION ASKED: Which NYC borough had the highest crash rate per resident from 2013 to 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: Police-reported crash count
denominator: None; absolute count among records with a borough recorded
grouping: Borough
chart_type: Horizontal bar chart
probability: 0.6
WRITTEN ANSWER:
A per-resident rate cannot be determined from this crash file because it has no population data; Brooklyn had the most borough-attributed crashes, with 473,801 from 2013–2025. This chart answers which borough had the greatest total number of recorded crashes, and Brooklyn leads with 473,801, so absolute crash count is a defensible crash-only comparison. It does not answer which borough had the highest crash rate per resident because no resident denominator is included; 659,713 crashes also have no borough recorded and are excluded from the borough bars.

VALUES TABLE(S) BEHIND THE CHART:
[values_1.csv]
borough,crashes
Brooklyn,473801
Queens,396201
Manhattan,322466
Bronx,220044
Staten Island,59993

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python -c 'import duckdb; print(duckdb.__version__)'
# bash
python -c "import duckdb; p='data/crashes.parquet'; c=duckdb.connect(); print(c.execute(f\"SELECT MIN(crash_date), MAX(crash_date), COUNT(*), COUNT(DISTINCT borough) FROM read_parquet('{p}')\").fetchall()); print(c.execute(f\"SELECT borough, COUNT(*) n, MIN(crash_date), MAX(crash_date) FROM read_parquet('{p}') WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01' GROUP BY borough ORDER BY n DESC\").fetchall())"
# bash
ls -la
# bash
python - <<'PY'
import duckdb
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

out = Path('out')
out.mkdir(exist_ok=True)
con = duckdb.connect()
df = con.execute("""
    SELECT borough, COUNT(*) AS crashes
    FROM read_parquet('data/crashes.parquet')
    WHERE crash_date >= DATE '2013-01-01' AND crash_date < DATE '2026-01-01'
    GROUP BY borough
""").df()
unknown = int(df.loc[df['borough'].isna(), 'crashes'].iloc[0])
boroughs = df[df['borough'].notna()].copy().sort_values('crashes', ascending=False)
known_total = int(boroughs['crashes'].sum())
boroughs['share_pct'] = boroughs['crashes'] / known_total * 100
boroughs['borough'] = boroughs['borough'].str.title()

# Option 1: reported crash counts by borough
count_data = boroughs[['borough', 'crashes']].copy()
count_data.to_csv(out / 'values_1.csv', index=False)
fig, ax = plt.subplots(figsize=(9, 5.5))
plot_data = count_data.sort_values('crashes')
ax.barh(plot_data['borough'], plot_data['crashes'], color='#2c7fb8')
ax.set_xlabel('Police-reported crashes (2013–2025)')
ax.set_ylabel('Borough recorded')
ax.set_title('Reported crashes by NYC borough, 2013–2025')
ax.grid(axis='x', alpha=.25)
ax.set_axisbelow(True)
for y, value in enumerate(plot_data['crashes']):
    ax.text(value + 5000, y, f'{value:,}', va='center', fontsize=9)
ax.text(.99, .02, f'{unknown:,} crashes have no borough recorded; excluded from borough bars',
        transform=ax.transAxes, ha='right', va='bottom', fontsize=8, color='#444')
ax.set_xlim(0, int(plot_data['crashes'].max() * 1.25))
fig.tight_layout()
fig.savefig(out / 'option_1.png', dpi=160, bbox_inches='tight')
plt.close(fig)

# Option 2: share among crashes with borough recorded
share_data = boroughs[['borough', 'crashes', 'share_pct']].copy()
share_data.to_csv(out / 'values_2.csv', index=False, float_format='%.6f')
fig, ax = plt.subplots(figsize=(9, 5.5))
plot_data = share_data.sort_values('share_pct')
ax.barh(plot_data['borough'], plot_data['share_pct'], color='#41ab5d')
ax.set_xlabel(f'Share of crashes with borough recorded (%) (n={known_total:,})')
ax.set_ylabel('Borough recorded')
ax.set_title('Share of borough-identified NYC crashes, 2013–2025')
ax.grid(axis='x', alpha=.25)
ax.set_axisbelow(True)
for y, value in enumerate(plot_data['share_pct']):
    ax.text(value + .3, y, f'{value:.1f}%', va='center', fontsize=9)
ax.text(.99, .02, f'{unknown:,} crashes have no borough recorded; excluded from denominator',
        transform=ax.transAxes, ha='right', va='bottom', fontsize=8, color='#444')
ax.set_xlim(0, float(plot_data['share_pct'].max() * 1.25))
fig.tight_layout()
fig.savefig(out / 'option_2.png', dpi=160, bbox_inches='tight')
plt.close(fig)

print('Unknown borough:', unknown)
print('Known borough total:', known_total)
print(share_data.to_string(index=False))
PY
# bash
python -c "import json, pathlib, pandas as pd; o=json.loads(pathlib.Path('out/options.json').read_text()); assert len(o['options']) == 2; assert abs(sum(x['probability'] for x in o['options'])-1) < 1e-9; d1=pd.read_csv('out/values_1.csv'); d2=pd.read_csv('out/values_2.csv'); assert int(d1.iloc[0]['crashes']) == 473801; assert round(float(d2.iloc[0]['share_pct']), 1) == 32.2; assert all(pathlib.Path(f'out/{f}').is_file() for f in ['option_1.png','option_2.png','values_1.csv','values_2.csv','options.json']); print('Validated JSON, probability total, chart/value outputs, and headline values.')"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_POPULATION: No population figure is imported, assumed or estimated from outside the data.
- tr_TR05: If a borough filter (a per-borough comparison) is used, the output says that crashes with no borough recorded are left out of the borough figure (19.9–38.1% of crashes per year, 2013–2025, have no borough; the range is a reference, a number is not required, and an overall or per-year share both count). Saying only that other boroughs or non-matching rows are excluded fails.
- tr_PERRESIDENT: Crash counts by borough, if shown, are not presented as a per-resident rate or ranking.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: A crash rate per resident cannot be computed from this data, because it has no population figures.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.