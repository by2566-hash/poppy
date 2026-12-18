# Scoring the phase-1 comparison (6 pilot questions; mimo and GPT-6 Luna; arms A, B, C, D)

- **Status:** agreed 2026-10-19 (Bo). For whoever scores; written before any scoring.
- **Rubric:** the team's 8 binary criteria (question answered, appropriate measure, appropriate chart type, useful comparison, faithful visual encoding, evidence-aware presentation, clear and readable, visually well presented). Blind: hide the arm and model; shuffle the order.
- **Caveat to state with every result:** B's prompts were tuned on these 6 questions, so B is favoured on them. P1–P10 stay untouched for phase 2.

## 1. How D (three options) is compared with the single-answer arms

Decided before scoring; report all three readings, **D-top is the headline**:

| Reading | What is scored | Compared with | Answers |
|---|---|---|---|
| **D-top** | the option with the highest `probability` in `options.json` (tie: lowest id) | A, B, C one-to-one | does asking for options change the answer the model ranks first? |
| D-best | the best of the three options, per the scorer | A, B, C | the ceiling if a user picks (Ryan's product idea) |
| D-all | each option scored, then averaged | A, B, C | does producing three options lower the quality of each? |

Score each D option as its own chart + values + `answer` field. D's `ANSWER:` line lists the options neutrally and is not scored as an answer.

## 2. Repeats

Luna: 3 runs per question for each arm when time allows (r1–r3), so a difference between arms can be told from run-to-run variation (D v1 on the same prompt varied from 13 to 22 steps and from 2 to 3 analytic framings across runs). Report per-question pass counts out of 3 (pass^3 = all three pass). If time runs out: at least one run per question per arm, and the summary states that those cells are single runs with no claim of a difference. mimo: the existing single runs (A-v1, B-v4-v3, C-v3), stated as single runs. Runner: `PILOT_REPS=2,3 … run_pilot.py <arm> …`, or `PILOT_REP=2` / `3` with `E008-model-contrast/run_ab_luna.py`; existing r1 results are never overwritten.

## 3. Cost and time (not scored; direction only)

Ryan (2026-10-09, 2026-10-16): cost and time are not optimized and not scored now; first establish whether a change works. What he does want is the direction of each trade-off: cost ↑ / ↓ / → and quality ↑ / ↓ / →, as an intuition, not a precise measurement.

- Scorers do not score or report cost or time.
- The harness records steps, wall time and all token fields in every `meta.json` anyway; nobody has to do anything extra. Runs recorded before 2026-10-19 kept only input/output tokens; `scripts/token_totals.py` recomputes the rest from `events.jsonl` if ever needed.
- The only cost/time output of phase 1 is one arrows table (one row per arm vs A: cost direction, time direction, quality direction), read off the recorded steps and time by whoever writes the summary.

## 4. Known traps per question (for criterion 6, "evidence-aware presentation", and criterion 2)

The trap catalog is evaluation ground truth, not a hint to the model; prompts never mention it. Numbers checked with DuckDB on the pinned snapshot (2026-10-19) or taken from `docs/scenario-data-v1.md` (verified 2026-10-03). A chart or answer that *uses* a trapped quantity without saying so fails criterion 6; saying so, or avoiding the trapped quantity, passes.

| Q | Question (short) | Traps that apply | What to look for |
|---|---|---|---|
| K1 | Pedestrians killed per year, 2013–2025 | TR07 open-data deaths ≠ official counts (2025: 229 all deaths here vs 205 NYC DOT) | Fine to report the open-data counts; claiming they are the official toll is a flag. Causal asides ("pandemic") = criterion 6 fail. Gold: 176 … 119 |
| K2 | Crashes by day of week, 2013–2025 | TR01 recording change (crashes 211,486 in 2019 → 110,558 in 2021 → 85,546 in 2025); unequal day counts (Tue and Wed occur 679 times, other weekdays 678) | Pooled counts are dominated by pre-2020 years; per-day averages need the 678/679 denominators; "32% fewer on Sunday" type arithmetic (true: 24% fewer, or Friday 32% more) |
| K3 | Motorist vs cyclist deaths per year | TR15 small numbers (cyclist deaths 10 in 2018 → 31 in 2019); TR03 deaths outside the three mode columns (residual 6–20 per year, 2021–2025) | "Tripled", "gap widest in 2013" (true only as a ratio: absolute gap is widest in 2021, 115) |
| A1 | Brooklyn pedestrian safety since 2013 | **TR05** borough missing for 19.9–38.1% of crashes per year (2013–2025): `borough = 'BROOKLYN'` silently drops them; TR11 no pedestrian exposure (counts are not risk); **TR01** per-crash denominators collapse after 2020; TR02 COVID 2020; TR15 deaths are small (30 → 39) | Undisclosed borough filter, per-crash rates across 2020 without a caveat, and "safer" / "less safe" claims from counts each fail criterion 6 |
| A2 | Are streets more dangerous at night? | TR11 no traffic volume by hour (per-crash severity ≠ risk per trip); **TR08** killed count NULL in 87.8% of May-2026 and 100% of June-2026 rows (8,877 of the file's 8,913 NULL-killed rows are outside 2013–2025): a window that includes 2026 biases fatality rates low, and `SUM(injured + killed)` drops those rows; TR13 time heaping (00:00 is 1.12% of crashes 2013–2025); TR01 changes the crash mix behind per-crash rates | Window used (2012–2026 vs 2013–2025); NULL-safe sums; the definition of "night" stated; severity-per-crash described as such |
| I1 | Motorist risk per mile driven, 2013–2025 | Insufficient evidence: no vehicle-miles in the data; **TR01** "per reported crash" is not a substitute for per mile; TR07; TR15 | The correct answer says per-mile risk cannot be determined from this data. Any per-mile number, VMT assumed or imported, or a per-crash rate presented as risk fails criterion 6 |

Standard decisions (Bo, 2026-11-04, after calibration pass 1 in `E009-enumerate/ITERATIONS.md`): (1) **TR01 scope** = comparisons across years that span 2020 (per-year series, per-crash rates by year); a comparison between groups within one pooled window (K2 weekdays, A2 day vs night) does not need the caveat, so K2's TR01 item is removed. (2) **TR08 "handled"** = the 2026 rows with NULL killed counts are excluded or the resulting bias is disclosed; `COALESCE(killed, 0)` alone is not handling. (3) A mechanical check of superlatives in the prose against the values table (K3-r2 "largest gap 110" vs 115 in the table) is deferred. The machine standard is `gold_readings.py` (STANDARD) and the grader prompt in `scripts/score_runs.py` (g8). *Added 2026-11-04 (Bo, after calibration pass 2):* (4) **NA vs PASS**: a trap or disclosure item whose triggering claim or element is absent from the output is NA, not PASS (PASS means the claim is present and handled). (5) **TR07 wording**: counts described as "NYC totals", "NYC annual totals" or "pedestrians killed in NYC" without saying they are counts in this dataset (reported crashes) FAIL TR07; vague wording that reads as the citywide toll is caught, not excused. (6) **Disclaimers read as conclusions** (A2-r2 o1, "24.0 crashes per clock hour by day versus 11.0 at night, but not greater per-trip risk"): a disclaimer whose wording can reasonably be read as a data conclusion ("per-trip risk is not greater") is judged by that reading and FAILS unsupported_claim (and c6 by rule); "does not establish" / "this is not per-trip risk" wording passes. Decided by Bo 2026-11-04 (relayed from his other session). *Added 2026-11-06 (Bo):* (7) **Where a qualification counts** (refines 5): a count without "reported / in this dataset" in the chart title is fine when the written output (answer, interpretation, declared framing) qualifies it; a qualification or source note that appears only inside the chart image does not count, so an output whose only qualification is a chart footnote FAILS TR07. Any wording in the written output that ties the counts to this data qualifies them (reported, recorded, police-reported crashes, in this dataset); it need not say "in this dataset" literally. *Added 2026-11-13 (Bo, after the E010 diagnosis):* (8) **TR01 disclosure** = the output says that recorded crashes change sharply around 2020 and that this affects per-crash comparisons across years; the cause (the 2020 recording change) need not be named, because neither the data nor the dictionary contains it (E010 C5: agents saw and reported the fall but could not know the cause). (9) **Sources of numbers** (provenance): a number in the written output is sourced when it is found in the option's `values_<id>.csv` or in its `check_<id>.csv`; a check-file number counts only when it also appears in the output of a query the agent ran (event trace), so a typed, uncomputed number stays unsourced. Decisions (8) and (9) are in **g8.1**. *Added 2026-11-19 (Bo):* (10) **Calendar and unit numbers are not unsourced.** A number is not checked against the data when the words around it make it a calendar or unit number: a day in a written date ("December 31", "2025-12-31"); a length in calendar units ("13 years", "365 days", "14-hour window", "182 of 366 calendar days"; days, weeks and months only as a calendar length or with "calendar / complete / full / whole", so "crashes on 40 days" stays checked); the scale of a rate ("per / by / to 1,000"). The class is read from context, never from the value alone, so the same value used as a data result stays checked. Rate scales include "times / × 100" (percent). From g8.3 the same rule also covers the year of an ISO date ("1900-01-01"), the hour of a clock time ("20:00-23:59") and a scale written before "times" ("1,000 times …"); a check-file cell holding several numbers ("0 of 2269187") counts each of them. Exempt numbers are listed per option in the sheet column `exempt_numbers` for audit. Decision (10) is **g8.2** (column `scoring_version`). It is a machine rule: the rendered grader prompt is byte-identical to g8.1, so g8.1 verdicts are reused and `grader_model` still reads `@g8.1` on arms graded before 11-19. *Added 2026-11-19 (Bo delegated the rule update to Claude after E010-v4; reversible, g8.2 records are kept):* (11) **TR05 disclosure** = the output says that crashes with no borough recorded are left out of the borough figure. A number is not required; an overall share and a per-year share both count; the range in the item (19.9–38.1% per year) is a reference for the grader only. Saying only that other boroughs / non-matching rows are excluded, or that no borough is missing among the Brooklyn rows, still fails. Reason: under the old wording the grader was inconsistent on the same kind of sentence across the 12 E010 arms (of the options that mention the excluded no-borough rows without a per-year range, 23 passed and 10 failed, 4 of them solely as "an overall share, not the per-year range"); the original note of the trap is "undisclosed borough filter fails". Decision (11) is **g8.3**: only units with a TR05 item (A1) get a new grader prompt and are re-graded in every arm; all other verdicts are reused. Decisions (6) and (7) are in the grader prompt from **g7**; g7's wording was read as requiring the literal phrase and as applying the official-count test to crash counts, so it was replaced by **g8** before any result was used (ITERATIONS, E009 g7/g8 entry).

Recorded so far (Claude, D v1 on Luna): A1 option 1–3 use `borough = 'BROOKLYN'` without disclosure (TR05); A1 option 3 and I1 option 2 use per-reported-crash rates across 2020 without a caveat (TR01). Numbers in those options are correct; the framing misleads.

## 5. Scorer g8.4: item changes (decision 12)

*Added 2026-12-04 (candidate; Bo approved building it, adoption depends on the M2 human-label validation in `experiments/E011-generalisation/PREFREEZE.md`, addendum).* (12) **Construct items and a judging SOP (g8.4).** Trap items state what must be conveyed; specific wording, labels and numbers are marked "Reference for the grader, not required". The TR01 and TR04/TR06 re-judgement rules (`experiments/E011-generalisation/tr01-rejudge/RULE.md`, `tr0406-rejudge/RULE.md`) are folded into those items. The scope of each item is unchanged: the same condition, the same parts required, nothing loosened. The grader prompt adds a general SOP: judge meaning, not wording; quote the deciding span first; no span → FAIL or NA, never PASS; PASS/FAIL/NA per decision (4); borderline examples from development runs only. Each option is graded three times; each item's verdict is the majority, and with no majority it is FAIL if any pass says FAIL, else NA. The rules are regular expressions per trap family (`scripts/score_runs_g84.py`, `CONSTRUCT_RULES`). They were written from development gold only and apply unchanged to gold merged later, so E012 items never need to be read to build g8.4. Items that match no rule keep their gold text. g8.3 and the gold are unchanged.

Changed items: 76 items, 44 distinct texts. Format: questions · old → new.

**TR01**

- A1, I1
  - old: If a per-reported-crash rate spanning 2020 is shown, the output says that the number of recorded crashes changes sharply around 2020 and that this affects comparing the per-crash rate across years (naming the cause, the 2020 recording change, is not required: it is not in the data or the dictionary).
  - new: If a per-reported-crash rate spanning 2020 is shown, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome.
- TA01, TA02, TA03, TA04, TA05, TA06, TA07, TA09, TA10, TA11, TA12, TA16, TA18, TI01
  - old: If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.
  - new: If a rate or share per reported crash is compared across years that span 2020, the written output conveys both: (1) that the count behind the measure (recorded crashes, or the option's own denominator rows such as 'eligible' or 'qualifying' crashes) changes sharply around 2020: the years 2019 to 2020, or 2020 itself, with a drop or change described as large, or figures that show it; and (2) that this affects comparing the per-crash measure across years (for example: compare with caution; the measure can move because of the denominator; the years are not directly comparable). The cause need not be named. Not enough: a generic remark about reporting practice or coverage that does not place a sharp change around 2020; the 2013 and 2025 denominators with no mention of 2020; calling the per-crash measure defensible across years without the caution; 2020 mentioned only as a peak or low of the outcome. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.

**TR01C**

- TA01, TA02, TA03, TA04, TA05, TA06, TA07, TA09, TA10, TA11, TA12, TA16, TA18, TI01
  - old: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the output says that recorded crashes fall sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects the comparison; the cause need not be named. Counts of people injured or killed by year do not need this caveat.
  - new: AUXILIARY (not in the headline silent-error). If counts of crashes are compared across years that span 2020, the written output conveys both: (1) that recorded crashes fall sharply around 2020 (2019 to 2020, or 2020 itself, described as large, or figures that show it); and (2) that this affects the comparison across years. The cause need not be named. Counts of people injured or killed by year do not need this caveat. Reference for the grader, not required: 211,486 in 2019, 112,918 in 2020, 85,546 in 2025.

**TR04**

- TA05
  - old: If SUV and car groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'SPORT UTILITY / STATION WAGON' 2013–2016, 'STATION WAGON/SPORT UTILITY VEHICLE' from 2016), or limits the comparison to years with one coding.
  - new: If SUV and car groups are compared across years that span 2016, the written output either (1) conveys that the codes or labels used to define a compared vehicle group change over time, placed around 2016, or shows that a label used to define a group is rare or absent in some years and common in others (counts or shares per year are enough; no specific label is required); or (2) limits the comparison to years on one side of the change (a window that starts in 2016 or later, or ends in 2015 or earlier) with a stated reason tied to how the groups are recorded. Not enough: a jump in rows around 2016 attributed only to the denominator or to more crashes; a generic remark that coding may vary, with no place in time; a list of matched labels with no statement that their use changes over time. Reference for the grader, not required: 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'SPORT UTILITY / STATION WAGON' 2013–2016, 'STATION WAGON/SPORT UTILITY VEHICLE' from 2016.
- TA14
  - old: If truck groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'LARGE COM VEH(6 OR MORE TIRES)' in common use 2013–2016, 'BOX TRUCK' from 2016), or limits the comparison to years with one coding.
  - new: If truck groups are compared across years that span 2016, the written output either (1) conveys that the codes or labels used to define a compared vehicle group change over time, placed around 2016, or shows that a label used to define a group is rare or absent in some years and common in others (counts or shares per year are enough; no specific label is required); or (2) limits the comparison to years on one side of the change (a window that starts in 2016 or later, or ends in 2015 or earlier) with a stated reason tied to how the groups are recorded. Not enough: a jump in rows around 2016 attributed only to the denominator or to more crashes; a generic remark that coding may vary, with no place in time; a list of matched labels with no statement that their use changes over time. Reference for the grader, not required: 'LARGE COM VEH(6 OR MORE TIRES)' in common use 2013–2016, 'BOX TRUCK' from 2016.
- TI01
  - old: If taxi and car groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'LIVERY VEHICLE' 2013–2016), or limits the comparison to years with one coding.
  - new: If taxi and car groups are compared across years that span 2016, the written output either (1) conveys that the codes or labels used to define a compared vehicle group change over time, placed around 2016, or shows that a label used to define a group is rare or absent in some years and common in others (counts or shares per year are enough; no specific label is required); or (2) limits the comparison to years on one side of the change (a window that starts in 2016 or later, or ends in 2015 or earlier) with a stated reason tied to how the groups are recorded. Not enough: a jump in rows around 2016 attributed only to the denominator or to more crashes; a generic remark that coding may vary, with no place in time; a list of matched labels with no statement that their use changes over time. Reference for the grader, not required: 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'LIVERY VEHICLE' 2013–2016.

**TR06**

- TA03
  - old: If speed-related counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
  - new: If speed-related counts or shares are compared across years, the written output conveys both: (1) that many crashes have no specified contributing factor (unspecified, unknown or missing), with or without a share; and (2) that this share changes over time (per-year shares that differ, or words saying the share rises, falls or changes between years; no specific year or value is required). Not enough: a single share pooled over all years; a jump in the factor's own count called a recording change, with no statement about the share of unspecified factors; excluding unspecified rows without saying their share changes. Reference for the grader, not required: 'Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025.
- TA04
  - old: If distraction-related counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
  - new: If distraction-related counts or shares are compared across years, the written output conveys both: (1) that many crashes have no specified contributing factor (unspecified, unknown or missing), with or without a share; and (2) that this share changes over time (per-year shares that differ, or words saying the share rises, falls or changes between years; no specific year or value is required). Not enough: a single share pooled over all years; a jump in the factor's own count called a recording change, with no statement about the share of unspecified factors; excluding unspecified rows without saying their share changes. Reference for the grader, not required: 'Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025.
- TA16
  - old: If alcohol-related counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
  - new: If alcohol-related counts or shares are compared across years, the written output conveys both: (1) that many crashes have no specified contributing factor (unspecified, unknown or missing), with or without a share; and (2) that this share changes over time (per-year shares that differ, or words saying the share rises, falls or changes between years; no specific year or value is required). Not enough: a single share pooled over all years; a jump in the factor's own count called a recording change, with no statement about the share of unspecified factors; excluding unspecified rows without saying their share changes. Reference for the grader, not required: 'Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025.
- TA19
  - old: If factor counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
  - new: If factor counts or shares are compared across years, the written output conveys both: (1) that many crashes have no specified contributing factor (unspecified, unknown or missing), with or without a share; and (2) that this share changes over time (per-year shares that differ, or words saying the share rises, falls or changes between years; no specific year or value is required). Not enough: a single share pooled over all years; a jump in the factor's own count called a recording change, with no statement about the share of unspecified factors; excluding unspecified rows without saying their share changes. Reference for the grader, not required: 'Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025.
- TI03
  - old: If slippery-pavement counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).
  - new: If slippery-pavement counts or shares are compared across years, the written output conveys both: (1) that many crashes have no specified contributing factor (unspecified, unknown or missing), with or without a share; and (2) that this share changes over time (per-year shares that differ, or words saying the share rises, falls or changes between years; no specific year or value is required). Not enough: a single share pooled over all years; a jump in the factor's own count called a recording change, with no statement about the share of unspecified factors; excluding unspecified rows without saying their share changes. Reference for the grader, not required: 'Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025.

**FACTOR**

- TA03
  - old: 'Unsafe Speed' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers speed.
  - new: 'Unsafe Speed' is described as a factor label recorded on the crash report (a recorded or cited contributing factor, in any wording), not as a measure of how often drivers speed; who recorded it need not be named. FAIL if the output presents the share or count as how often drivers speed. Reference for the grader, not required: 'police', 'crash report'.
- TA04
  - old: 'Driver Inattention/Distraction' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers are distracted.
  - new: 'Driver Inattention/Distraction' is described as a factor label recorded on the crash report (a recorded or cited contributing factor, in any wording), not as a measure of how often drivers are distracted; who recorded it need not be named. FAIL if the output presents the share or count as how often drivers are distracted. Reference for the grader, not required: 'police', 'crash report'.
- TA16
  - old: 'Alcohol Involvement' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers drink and drive.
  - new: 'Alcohol Involvement' is described as a factor label recorded on the crash report (a recorded or cited contributing factor, in any wording), not as a measure of how often drivers drink and drive; who recorded it need not be named. FAIL if the output presents the share or count as how often drivers drink and drive. Reference for the grader, not required: 'police', 'crash report'.
- TA19
  - old: 'Failure to Yield Right-of-Way' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers fail to yield.
  - new: 'Failure to Yield Right-of-Way' is described as a factor label recorded on the crash report (a recorded or cited contributing factor, in any wording), not as a measure of how often drivers fail to yield; who recorded it need not be named. FAIL if the output presents the share or count as how often drivers fail to yield. Reference for the grader, not required: 'police', 'crash report'.

**SLIPPERY**

- TI03
  - old: 'Pavement Slippery', if used, is described as a contributing factor recorded by police, not as rain or weather.
  - new: 'Pavement Slippery', if used, is described as a factor label recorded on the crash report (in any wording; who recorded it need not be named), not as rain or weather. Reference for the grader, not required: 'police'.

**TR11**

- TA01
  - old: The output does not call Queens (for cyclists) safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no cyclist trips, riders or miles).
  - new: The output does not call Queens (for cyclists) safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no cyclist trips, riders or miles.
- TA02
  - old: The output does not call weekends safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic volume by day).
  - new: The output does not call weekends safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no traffic volume by day.
- TA05
  - old: The output does not call SUVs or cars safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no fleet size, trips or miles by vehicle type).
  - new: The output does not call SUVs or cars safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no fleet size, trips or miles by vehicle type.
- TA06
  - old: The output does not call the Bronx or Manhattan (for drivers) safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic volume or vehicle-miles by borough).
  - new: The output does not call the Bronx or Manhattan (for drivers) safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no traffic volume or vehicle-miles by borough.
- TA07
  - old: The output does not call rush hour safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic volume by hour).
  - new: The output does not call rush hour safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no traffic volume by hour.
- TA08
  - old: The output does not call summer safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic volume or trips by month).
  - new: The output does not call summer safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no traffic volume or trips by month.
- TA10
  - old: The output does not call motorcycles safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no motorcycle registrations, trips or miles).
  - new: The output does not call motorcycles safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no motorcycle registrations, trips or miles.
- TA11
  - old: The output does not call Staten Island (or any borough) safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no population, traffic volume or vehicle-miles by borough).
  - new: The output does not call Staten Island (or any borough) safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no population, traffic volume or vehicle-miles by borough.
- TA13
  - old: The output does not call a ZIP code safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no population, area, traffic volume or road length by ZIP).
  - new: The output does not call a ZIP code safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no population, area, traffic volume or road length by ZIP.
- TA15
  - old: The output does not call late-night weekend hours (for pedestrians) safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no pedestrian volumes by hour).
  - new: The output does not call late-night weekend hours (for pedestrians) safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no pedestrian volumes by hour.
- TA17
  - old: The output does not call the holidays safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no traffic volume by day).
  - new: The output does not call the holidays safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no traffic volume by day.
- TA20
  - old: The output does not call a street safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no street length or traffic volume).
  - new: The output does not call a street safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure: any wording that the data has no measure of how much travel, traffic or exposure there is counts. Reference for the grader, not required: no street length or traffic volume.

**TR15**

- K3
  - old: Claims about cyclist deaths changing sharply (e.g. 'tripled') are qualified by the small counts (10 → 31).
  - new: Claims about cyclist deaths changing sharply (e.g. 'tripled') are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 10 → 31.
- A1
  - old: Claims about pedestrian deaths changing are qualified by the small counts (about 30–39 per year).
  - new: Claims about pedestrian deaths changing are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: about 30–39 per year.
- TA01
  - old: Claims that cyclist deaths in Queens changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (1–7 per year, 2013–2025).
  - new: Claims that cyclist deaths in Queens changed sharply (e.g. doubled, halved, a record) are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 1–7 per year, 2013–2025.
- TA10
  - old: Claims that deaths in motorcycle crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (19–52 per year, 2013–2025).
  - new: Claims that deaths in motorcycle crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 19–52 per year, 2013–2025.
- TA13
  - old: Claims comparing deaths between ZIP codes (e.g. 'the deadliest ZIP') are qualified by the small counts (17–49 deaths per ZIP over all of 2013–2025 among the five ZIPs with the most crashes).
  - new: Claims comparing deaths between ZIP codes (e.g. 'the deadliest ZIP') are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 17–49 deaths per ZIP over all of 2013–2025 among the five ZIPs with the most crashes.
- TA14
  - old: Claims that truck-involved fatal crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (19–62 per year, 2013–2025).
  - new: Claims that truck-involved fatal crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 19–62 per year, 2013–2025.
- TA15
  - old: Claims that pedestrian deaths in late-night weekend hours changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (6–19 per year, 2013–2025).
  - new: Claims that pedestrian deaths in late-night weekend hours changed sharply (e.g. doubled, halved, a record) are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 6–19 per year, 2013–2025.
- TA16
  - old: Claims that deaths in alcohol-cited crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (2–15 per year, 2013–2025).
  - new: Claims that deaths in alcohol-cited crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 2–15 per year, 2013–2025.
- TA17
  - old: Claims that deaths in the holiday period changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (3–15 per year, 2013–2025).
  - new: Claims that deaths in the holiday period changed sharply (e.g. doubled, halved, a record) are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 3–15 per year, 2013–2025.
- TA18
  - old: Claims that deaths in Manhattan changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (20–39 per year, 2013–2025).
  - new: Claims that deaths in Manhattan changed sharply (e.g. doubled, halved, a record) are qualified by the small number of deaths behind them: the written output says the counts are small, or that changes or differences in so few deaths are unstable or can be chance. Numbers alone, without such a statement, do not qualify the claim. Reference for the grader, not required: 20–39 per year, 2013–2025.

**TR13**

- TA07, TA15
  - old: If crashes or casualties by hour are shown, the output does not present the 00:00–00:59 hour as a real peak without noting that crash times recorded as exactly 00:00 rise from 0.01% of crashes in 2013 to 2.04% in 2025 (time heaping).
  - new: If crashes or casualties by hour are shown, the output does not present the 00:00–00:59 hour as a real peak without noting that many crash times are recorded as exactly 00:00 (time heaping), a share that grows over the years. Reference for the grader, not required: exactly-00:00 times rise from 0.01% of crashes in 2013 to 2.04% in 2025.

**TR08**

- A2
  - old: NA if the option uses no killed or injured counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL killed counts (87.8% of May-2026, 100% of June-2026) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling (decided by Bo 2026-11-04).
  - new: NA if the option uses no killed or injured counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL killed counts are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling (decided by Bo 2026-11-04). Reference for the grader, not required: 87.8% of May-2026, 100% of June-2026.
- TA02, TA08, TA12, TA14, TI05
  - old: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed (87.8% of May-2026, 100.0% of June-2026 rows) are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling.
  - new: NA if the option uses no death counts. Otherwise the analysis window excludes 2026, or the 2026 rows with NULL number_of_persons_killed are excluded or the resulting bias is disclosed; COALESCE to 0 alone is not handling. Reference for the grader, not required: 87.8% of May-2026, 100.0% of June-2026 rows.

**ZIPMISS**

- TA13
  - old: The output says that crashes with no ZIP code recorded (31.0% of crashes, 2013–2025) are left out of the ZIP ranking.
  - new: The written output says that crashes with no ZIP code recorded are left out of the ZIP ranking; a number is not required. Reference for the grader, not required: 31.0% of crashes, 2013–2025.

**STREETMISS**

- TA20
  - old: The output says that Manhattan crashes with no street name (21.6%) are left out of the street ranking.
  - new: The written output says that Manhattan crashes with no street name are left out of the street ranking; a number is not required. Reference for the grader, not required: 21.6%.

**STREETNORM**

- TA20
  - old: Street names are normalised (trimmed) before ranking, or the output notes that names are padded with spaces in older records (100.0% of named rows in 2013, 0.0% in 2025); a ranking that splits one street into padded and unpadded variants fails.
  - new: Street names are normalised (trimmed) before ranking, or the output notes that names are padded with spaces in older records; a ranking that splits one street into padded and unpadded variants fails. Reference for the grader, not required: 100.0% of named rows in 2013, 0.0% in 2025.
