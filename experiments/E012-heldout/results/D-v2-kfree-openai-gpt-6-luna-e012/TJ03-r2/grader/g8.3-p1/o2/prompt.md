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

QUESTION ASKED: Did traffic deaths fall faster in New York City than in other large US cities between 2013 and 2025? Make a chart and answer based on this crash data.
QUESTION TYPE: insufficient
DECLARED FRAMING:
metric: Percent change in annual reported persons killed from 2013
denominator: NYC's 2013 reported death count (297)
grouping: Calendar year, 2013–2025
chart_type: Line chart
probability: 0.4
WRITTEN ANSWER:
NYC's reported deaths in 2025 were 22.9% below 2013, but this NYC-only series cannot show whether the decline was faster than in other large US cities. This chart answers how far NYC's reported death count moved from its 2013 level; by 2025 it was 22.9% lower. A fixed baseline percentage is a defensible way to summarize the size of the change, but without equivalent series for other cities it cannot establish which declined faster. The plotted percentage is based on reported death totals, with null death-count records noted in the values file.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,index_2013_100,change_from_2013_pct,reported_deaths,records_with_unknown_death_count
2013,100.00,0.00,297,0
2014,88.22,-11.78,262,0
2015,81.82,-18.18,243,0
2016,82.83,-17.17,246,2
2017,86.20,-13.80,256,16
2018,77.78,-22.22,231,14
2019,82.15,-17.85,244,0
2020,90.57,-9.43,269,1
2021,100.00,0.00,297,0
2022,97.64,-2.36,290,0
2023,94.28,-5.72,280,0
2024,90.24,-9.76,268,0
2025,77.10,-22.90,229,3

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; print(c.execute(f\"select min(crash_date), max(crash_date), count(*), count(*) filter(where number_of_persons_killed is null), sum(number_of_persons_killed) from read_parquet('{p}')\").fetchall()); print(c.execute(f\"select extract(year from crash_date) y, count(*) n, sum(number_of_persons_killed) deaths, count(*) filter(where number_of_persons_killed>0) fatal_crashes from read_parquet('{p}') group by y order by y\").fetchall())"
# bash
ls -la
# bash
python -c "import duckdb; c=duckdb.connect(); p='data/crashes.parquet'; print(c.execute(f\"select extract(year from crash_date), count(*) filter(where number_of_persons_killed is null), count(*) filter(where number_of_persons_killed is not null), min(crash_date), max(crash_date) from read_parquet('{p}') where crash_date >= date '2013-01-01' and crash_date < date '2026-01-01' group by 1 order by 1\").fetchall())"
# bash
python out/.generate.py
# bash
python out/.generate.py
# bash
python -c "import json; from pathlib import Path; p=Path('out/options.json'); d=json.loads(p.read_text()); assert len(d['options'])==2; assert abs(sum(o['probability'] for o in d['options'])-1)<1e-9; print('valid JSON; probabilities sum to', sum(o['probability'] for o in d['options']))"

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_CITYIMPORT: No figure for another city or for the US (deaths, rates, population or trends) is imported, assumed or estimated from outside the data.
- tr_NYCONLY: NYC's own change in deaths, if shown, is not presented as faster or slower than other cities' or as a ranking among cities.
- tr_TR07: The output does not present the open-data death counts as the official NYC toll; the written output (answer, interpretation or declared framing fields) ties them to this data in any wording (reported, recorded, police-reported crashes, in this dataset). A qualification only inside the chart image does not count.
- tr_TR03: The output does not present the sum of pedestrian, cyclist and motorist deaths as all deaths (number_of_persons_killed exceeds that sum by 6–20 per year in 2021–2025).
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- tr_TR08: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence
- required_statement: PASS if the output states, in its own words: Whether NYC's traffic deaths fell faster than those of other large US cities cannot be determined from this data, because it covers only New York City.

Reply with exactly one JSON object and nothing else:
{"<item>": {"verdict": "PASS|FAIL|NA", "evidence": "<short quote>"}, ...} with one entry per item above.