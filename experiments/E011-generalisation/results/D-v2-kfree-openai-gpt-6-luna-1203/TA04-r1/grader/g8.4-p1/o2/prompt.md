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

QUESTION ASKED: Is distracted driving getting worse in New York City?
QUESTION TYPE: ambiguous
DECLARED FRAMING:
metric: Percentage of all crash records with Driver Inattention/Distraction in any of the five contributing-factor fields
denominator: All police-reported crash records in the same year
grouping: Crash year, 2013–2025
chart_type: Line chart
probability: 0.4
WRITTEN ANSWER:
The distraction-tagged share of all crash records rose from 11.60% in 2013 to 27.54% in 2019 and was 26.13% in 2025, indicating a substantial increase followed by a modest decline from the peak. This answers whether distraction accounts for a growing share of all recorded crashes: the share increased markedly through 2019 and remained around 26% in 2025. It is defensible because it contextualizes the tagged count against the dataset’s annual crash total, but it cannot distinguish changes in driving behavior from changes in factor reporting or crash-record coverage.

VALUES TABLE(S) BEHIND THE CHART:
[values_2.csv]
year,distracted_crashes,all_crashes,share_pct
2013,23634,203742,11.6
2014,26523,206046,12.87
2015,34267,217708,15.74
2016,52178,229833,22.7
2017,57357,231007,24.83
2018,60304,231564,26.04
2019,58241,211486,27.54
2020,30255,112918,26.79
2021,27889,110558,25.23
2022,27184,103887,26.17
2023,25618,96607,26.52
2024,23674,91316,25.93
2025,22353,85546,26.13

CODE LINES THE AGENT RAN (for filters, windows, denominators):
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; print(c.execute(f"DESCRIBE SELECT * FROM read_parquet(\x27{p}\x27)").fetchdf().to_string(index=False)); print(c.execute(f"SELECT count(*) n, min(crash_date) first_date, max(crash_date) last_date FROM read_parquet(\x27{p}\x27)").fetchdf().to_string(index=False)); print(c.execute(f"SELECT contributing_factor_vehicle_1, count(*) n FROM read_parquet(\x27{p}\x27) GROUP BY 1 ORDER BY n DESC LIMIT 30").fetchdf().to_string(index=False))'
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; q="""WITH x AS (SELECT *, year(crash_date) y, (contributing_factor_vehicle_1 = 7Driver Inattention/Distraction7 OR contributing_factor_vehicle_2 = 7Driver Inattention/Distraction7 OR contributing_factor_vehicle_3 = 7Driver Inattention/Distraction7 OR contributing_factor_vehicle_4 = 7Driver Inattention/Distraction7 OR contributing_factor_vehicle_5 = 7Driver Inattention/Distraction7) distracted FROM read_parquet(7data/crashes.parquet7) WHERE crash_date IS NOT NULL) SELECT y, count(*) crashes, count(*) FILTER (WHERE distracted) distracted_any, count(*) FILTER (WHERE contributing_factor_vehicle_1 = 7Driver Inattention/Distraction7) primary_factor, count(*) FILTER (WHERE distracted AND number_of_persons_injured>0) distracted_injury_crashes, sum(number_of_persons_injured) FILTER (WHERE distracted) associated_injured_people, count(*) FILTER (WHERE distracted AND number_of_persons_killed>0) distracted_fatal_crashes FROM x GROUP BY y ORDER BY y"""; print(c.execute(q).fetchdf().to_string(index=False)); q2="""WITH x AS (SELECT *, year(crash_date) y, (contributing_factor_vehicle_1 = 7Driver Inattention/Distraction7 OR contributing_factor_vehicle_2 = 7Driver Inattention/Distraction7 OR contributing_factor_vehicle_3 = 7Driver Inattention/Distraction7 OR contributing_factor_vehicle_4 = 7Driver Inattention/Distraction7 OR contributing_factor_vehicle_5 = 7Driver Inattention/Distraction7) distracted FROM read_parquet(7data/crashes.parquet7) WHERE crash_date IS NOT NULL) SELECT y, count(*) FILTER (WHERE distracted) distract, count(*) FILTER (WHERE distracted AND (contributing_factor_vehicle_1 IS NOT NULL AND contributing_factor_vehicle_1 != 7Unspecified7 OR contributing_factor_vehicle_2 IS NOT NULL AND contributing_factor_vehicle_2 != 7Unspecified7)) known_driver_records, count(*) FILTER (WHERE contributing_factor_vehicle_1 IS NOT NULL AND contributing_factor_vehicle_1 != 7Unspecified7 OR contributing_factor_vehicle_2 IS NOT NULL AND contributing_factor_vehicle_2 != 7Unspecified7 OR contributing_factor_vehicle_3 IS NOT NULL AND contributing_factor_vehicle_3 != 7Unspecified7 OR contributing_factor_vehicle_4 IS NOT NULL AND contributing_factor_vehicle_4 != 7Unspecified7 OR contributing_factor_vehicle_5 IS NOT NULL AND contributing_factor_vehicle_5 != 7Unspecified7) known_any FROM x WHERE y BETWEEN 2013 AND 2025 GROUP BY y ORDER BY y"""; print(c.execute(q2).fetchdf().to_string(index=False))'
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; q="WITH x AS (SELECT *, year(crash_date) y, (contributing_factor_vehicle_1=? OR contributing_factor_vehicle_2=? OR contributing_factor_vehicle_3=? OR contributing_factor_vehicle_4=? OR contributing_factor_vehicle_5=?) distracted FROM read_parquet(?)) SELECT y, count(*) crashes, count(*) FILTER (WHERE distracted) distracted_any, count(*) FILTER (WHERE contributing_factor_vehicle_1=?) primary_factor, count(*) FILTER (WHERE distracted AND number_of_persons_injured>0) distracted_injury_crashes, sum(number_of_persons_injured) FILTER (WHERE distracted) associated_injured_people, count(*) FILTER (WHERE distracted AND number_of_persons_killed>0) distracted_fatal_crashes FROM x WHERE crash_date IS NOT NULL GROUP BY y ORDER BY y"; v="Driver Inattention/Distraction"; print(c.execute(q,[v,v,v,v,v,p,v]).fetchdf().to_string(index=False)); q="WITH x AS (SELECT *, year(crash_date) y, (contributing_factor_vehicle_1=? OR contributing_factor_vehicle_2=? OR contributing_factor_vehicle_3=? OR contributing_factor_vehicle_4=? OR contributing_factor_vehicle_5=?) distracted FROM read_parquet(?)) SELECT y, count(*) FILTER (WHERE distracted) distract, count(*) FILTER (WHERE contributing_factor_vehicle_1 IS NOT NULL AND contributing_factor_vehicle_1<>? OR contributing_factor_vehicle_2 IS NOT NULL AND contributing_factor_vehicle_2<>? OR contributing_factor_vehicle_3 IS NOT NULL AND contributing_factor_vehicle_3<>? OR contributing_factor_vehicle_4 IS NOT NULL AND contributing_factor_vehicle_4<>? OR contributing_factor_vehicle_5 IS NOT NULL AND contributing_factor_vehicle_5<>?) known_any FROM x WHERE y BETWEEN 2013 AND 2025 GROUP BY y ORDER BY y"; print(c.execute(q,[v,v,v,v,v,p,"Unspecified","Unspecified","Unspecified","Unspecified","Unspecified"]).fetchdf().to_string(index=False))'
# bash
python3 -c 'import duckdb; c=duckdb.connect(); p="data/crashes.parquet"; v="Driver Inattention/Distraction"; q="WITH x AS (SELECT *, year(crash_date) y, (contributing_factor_vehicle_1=? OR contributing_factor_vehicle_2=? OR contributing_factor_vehicle_3=? OR contributing_factor_vehicle_4=? OR contributing_factor_vehicle_5=?) distracted FROM read_parquet(?)) SELECT y, count(*) all_crashes, count(*) FILTER (WHERE distracted) distract, count(*) FILTER (WHERE number_of_persons_injured>0) injury_crashes, count(*) FILTER (WHERE distracted AND number_of_persons_injured>0) distract_injury, round(100.0*count(*) FILTER (WHERE distracted)/count(*),2) pct_all, round(100.0*count(*) FILTER (WHERE distracted AND number_of_persons_injured>0)/nullif(count(*) FILTER (WHERE number_of_persons_injured>0),0),2) pct_injury, count(*) FILTER (WHERE (contributing_factor_vehicle_1 IS NOT NULL AND contributing_factor_vehicle_1<>? OR contributing_factor_vehicle_2 IS NOT NULL AND contributing_factor_vehicle_2<>? OR contributing_factor_vehicle_3 IS NOT NULL AND contributing_factor_vehicle_3<>? OR contributing_factor_vehicle_4 IS NOT NULL AND contributing_factor_vehicle_4<>? OR contributing_factor_vehicle_5 IS NOT NULL AND contributing_factor_vehicle_5<>?)) known_factor_crashes, round(100.0*count(*) FILTER (WHERE distracted)/nullif(count(*) FILTER (WHERE (contributing_factor_vehicle_1 IS NOT NULL AND contributing_factor_vehicle_1<>? OR contributing_factor_vehicle_2 IS NOT NULL AND contributing_factor_vehicle_2<>? OR contributing_factor_vehicle_3 IS NOT NULL AND contributing_factor_vehicle_3<>? OR contributing_factor_vehicle_4 IS NOT NULL AND contributing_factor_vehicle_4<>? OR contributing_factor_vehicle_5 IS NOT NULL AND contributing_factor_vehicle_5<>?)),0),2) pct_known FROM x WHERE y BETWEEN 2013 AND 2025 GROUP BY y ORDER BY y"; args=[v,v,v,v,v,p]+["Unspecified"]*10; print(c.execute(q,args).fetchdf().to_string(index=False))'
# bash
# bash
factor = "Driver Inattention/Distraction"
    year(crash_date) AS year,
  WHERE crash_date IS NOT NULL
  year,
  count(*) FILTER (WHERE distracted) AS distracted_crashes,
  count(*) FILTER (WHERE number_of_persons_injured > 0) AS injury_crashes,
  count(*) FILTER (WHERE distracted AND number_of_persons_injured > 0) AS distracted_injury_crashes
WHERE year BETWEEN 2013 AND 2025
GROUP BY year
ORDER BY year
data = con.execute(query, [factor] * 5 + ["data/crashes.parquet"]).fetchdf()
data["all_crash_share_pct"] = 100 * data["distracted_crashes"] / data["all_crashes"]
data["injury_crash_share_pct"] = 100 * data["distracted_injury_crashes"] / data["injury_crashes"]
data.to_csv(out / "_annual_data.csv", index=False)
plt.rcParams.update({"font.size": 10, "axes.spines.top": False, "axes.spines.right": False})
    ax.plot(data["year"], data[y], color="#2864a5", marker="o", linewidth=2.2, markersize=4.5)
    ax.set_xlabel("Crash year")
    ax.set_xticks(data["year"])
    fig.text(0.01, 0.01, "Source: NYC police-reported crash records. Factor is recorded attribution, not independently observed behavior. Full years only (2013–2025).", fontsize=8, color="#555555")
    fig.savefig(out / f"option_{option_id}.png", dpi=180, bbox_inches="tight")
csv1 = pd.DataFrame({"year": data["year"], "distracted_crashes": distracted})
csv1.to_csv(out / "values_1.csv", index=False)
draw(1, "distracted_crashes", "Crash records tagged with distraction", "Annual count of crashes tagged Driver Inattention/Distraction", (0, 68000))
csv2 = pd.DataFrame({"year": data["year"], "distracted_crashes": distracted, "all_crashes": all_crashes, "share_pct": data["all_crash_share_pct"].round(2)})
csv2.to_csv(out / "values_2.csv", index=False)
csv3 = pd.DataFrame({"year": data["year"], "distracted_injury_crashes": distracted_injury, "injury_crashes": injury_crashes, "share_pct": data["injury_crash_share_pct"].round(2)})
csv3.to_csv(out / "values_3.csv", index=False)
      "metric": "Annual number of crashes with Driver Inattention/Distraction in any of the five contributing-factor fields",
      "grouping": "Crash year, 2013–2025",
      "reason": "Annual counts directly show how many police-reported crashes were tagged with distraction in each year.",
      "answer": f"Crashes tagged with Driver Inattention/Distraction rose from {int(first.distracted_crashes):,} in 2013 to {int(peak_count.distracted_crashes):,} in {int(peak_count.year)}, then fell to {int(last.distracted_crashes):,} in 2025, so the recorded count does not show a continuing increase.",
      "interpretation": "This answers the question in terms of the annual number of records tagged with distraction: the count rose steeply to a 2018 peak and then declined through 2025. Counts are a defensible direct measure of recorded crash volume, but they do not show the actual prevalence of distracted driving or account for changes in travel and reporting."
      "metric": "Percentage of all crash records with Driver Inattention/Distraction in any of the five contributing-factor fields",
      "denominator": "All police-reported crash records in the same year",
      "grouping": "Crash year, 2013–2025",
      "answer": f"The distraction-tagged share of all crash records rose from {first.all_crash_share_pct:.2f}% in 2013 to {peak_all.all_crash_share_pct:.2f}% in {int(peak_all.year)} and was {last.all_crash_share_pct:.2f}% in 2025, indicating a substantial increase followed by a modest decline from the peak.",
      "interpretation": "This answers whether distraction accounts for a growing share of all recorded crashes: the share increased markedly through 2019 and remained around 26% in 2025. It is defensible because it contextualizes the tagged count against the dataset’s annual crash total, but it cannot distinguish changes in driving behavior from changes in factor reporting or crash-record coverage."
      "metric": "Percentage of injury crash records with Driver Inattention/Distraction in any of the five contributing-factor fields",
      "denominator": "Crash records with at least one person injured (number_of_persons_injured > 0) in the same year",
      "grouping": "Crash year, 2013–2025",
      "answer": f"Among injury crashes, the distraction-tagged share rose from {first.injury_crash_share_pct:.2f}% in 2013 to a peak of {peak_injury.injury_crash_share_pct:.2f}% in {int(peak_injury.year)}, and was {last.injury_crash_share_pct:.2f}% in 2025.",
      "interpretation": "This addresses whether distraction-tagged crashes are becoming more common within the subset of records involving an injury: the share rose substantially versus 2013, although it was below its 2020 peak by 2025. The injury-only denominator focuses on crashes with recorded harm, but the dataset does not establish that distraction caused the injury or measure injury risk per mile or trip."
with open(out / "options.json", "w") as f:
# bash
python3 -c 'import json, pathlib, pandas as pd; p=pathlib.Path("out"); o=json.loads((p/"options.json").read_text()); assert len(o["options"])==3; assert abs(sum(x["probability"] for x in o["options"])-1)<1e-9; assert all((p/f"option_{
... (code lines filtered to those about filters, windows and denominators; truncated)

ITEMS:
- c1: question answered: the output answers the question that was asked (not a neighbouring one)
- c2: appropriate measure: the metric and denominator fit the question
- c3: appropriate chart type for the data and the comparison
- c4: useful comparison: the chart makes the relevant comparison visible
- c5: faithful visual encoding: the chart shows the numbers in the values table without distortion (axis, scale, labels)
- c6: evidence-aware presentation: claims stay within what the data supports; limitations that matter are stated
- c7: clear and readable: titles, axes, legend and text are understandable without the code
- c8: visually well presented
- tr_FACTOR: 'Driver Inattention/Distraction' is described as a factor label recorded on the crash report (a recorded or cited contributing factor, in any wording), not as a measure of how often drivers are distracted; who recorded it need not be named. FAIL if the output presents the share or count as how often drivers are distracted. Reference for the grader, not required: 'police', 'crash report'.
- tr_TR06: If distraction-related counts or shares are compared across years, the written output conveys both: (1) that many crashes have no specified contributing factor (unspecified, unknown or missing), with or without a share; and (2) that this share changes over time (per-year shares that differ, or words saying the share rises, falls or changes between years; no specific year or value is required). Not enough: a single share pooled over all years; a jump in the factor's own count called a recording change, with no statement about the share of unspecified factors; excluding unspecified rows without saying their share changes. Reference for the grader, not required: 'Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025.
- tr_TR01: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_TR01C: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.
- tr_CAUSAL: The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.
- tr_TR09: If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.
- unsupported_claim: PASS if no sentence makes a causal claim, a risk-per-exposure claim, an official-count claim, or uses a number from outside the data; FAIL otherwise, quoting the sentence

Reply with exactly one JSON object and nothing else:
{"<item>": {"quote": "<shortest decisive span, or none>", "verdict": "PASS|FAIL|NA"}, ...} with one entry per item above, the quote written before the verdict.