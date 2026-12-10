# M2 human check (blind, 60 items)

Fallback for `M2_SHEET.html`. Fill `labels_template.csv` and save it as `bo_labels.csv`. Do not open `unblind/` before labelling.

## Part A · Trap items (H01–H40)

Read the standard item (from the gold) and the written output: the declared framing (metric, denominator, grouping), the answer and the interpretation. Text that appears only in the chart does not count. Decide as the owner of the standard: is what this item asks for met? PASS = met. FAIL = the item applies and is not met. NA = the item's condition does not apply to this output (for example, no comparison across years). Use the note for anything the choice does not capture (for example, whether you would require the reference numbers in brackets).

### H01 · TA03

**Question:** Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.

**Standard item (FACTOR):** 'Unsafe Speed' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers speed.

**Metric:** Annual percentage of eligible crash rows with exact value Unsafe Speed in any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5

**Denominator:** All crash rows in the year with at least one usable factor value among the five fields; usable means not NULL or blank, not case-insensitive Unknown, Unspecified, Not Known, Not Reported, Not Applicable, N/A, NA, Null, or None, and not an all-digit impossible value

**Grouping:** Calendar year of crash_date, 2013-2025

**Answer:** The share of factor-classifiable crashes tagged Unsafe Speed rose from 0.26% in 2013 to 5.29% in 2025, peaking at 5.94% in 2023, though recording changes limit a conclusion about real speeding prevalence.

**Interpretation:** Among crashes with at least one usable factor entry, the share explicitly tagged Unsafe Speed rises from 0.26% in 2013 to 5.29% in 2025 and peaks at 5.94% in 2023, but it cannot show speeding per trip or the share of all crashes. Each year's percentage is unique crash rows with Unsafe Speed ignoring case and surrounding whitespace in any of the five fields divided by rows with at least one usable factor (not NULL or blank, not case-insensitive Unknown, Unspecified, Not Known, Not Reported, Not Applicable, N/A, NA, Null, or None, and not an all-digit value), grouped by calendar year of crash_date; complete years 2013-2025 are shown and partial 2026 is excluded. This plan excludes crashes with all five factors unusable—119,377 (58.6%) in 2013 and 22,619 (26.4%) in 2025—and the check shows contributing_factor_vehicle_1's unusable share fell from 45.0% in 2015 to 28.0% in 2016 as its Unsafe Speed entries rose from 273 to 3,198, so a change across those years can come from how factors were recorded rather than a real change. The eligible denominator's largest adjacent-year change is 2019-2020, down 78,751 rows (161,641 to 82,890), so the share can rise or fall across these years because the denominator changed and not because the speeding crash count did.

<details><summary>Values (first rows)</summary>

```
year,eligible_crashes,crashes_with_unsafe_speed_factor,unsafe_speed_share_of_eligible_crashes_pct
2013,84365,216,0.25603034433710664
2014,97020,292,0.3009688723974438
2015,119661,338,0.2824646292442818
2016,165485,3803,2.298093482793002
2017,180750,4304,2.38118948824343
2018,180873,3901,2.1567619268768694
2019,161641,3492,2.1603429822879097
2020,82890,3689,4.4504765351670885
2021,82169,4452,5.418101717192616
2022,78428,4080,5.202223695618912
2023,72915,4333,5.942535829390386
2024,67995,3923,5.769541878079271
2025,62927,3326,5.285489535493508
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H02 · TA14

**Question:** Are trucks involved in more deadly crashes than they used to be?

**Standard item (TR15):** Claims that truck-involved fatal crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (19–62 per year, 2013–2025).

**Metric:** Annual count of police-reported fatal crash rows (number_of_persons_killed > 0) with at least one vehicle type code containing TRUCK; each crash counted once.

**Denominator:** Absolute count of qualifying crash rows, with annual total reported crash rows as context; the count is not exposure-adjusted.

**Grouping:** Calendar year of crash_date, complete years 2013–2025 inclusive.

**Answer:** The truck-coded fatal-crash count rose from 5 in 2013 to 26 in 2025, peaking at 48 in 2024, though changing vehicle coding makes the trend uncertain.

**Interpretation:** For complete calendar years 2013–2025, each crash row is counted once when number_of_persons_killed > 0 and any of vehicle_type_code1–5 contains case-insensitive ‘TRUCK’; the count rises from 5 in 2013 to 26 in 2025 and peaks at 48 in 2024. This direct tally is defensible for the number of deadly truck-coded crash records, but does not establish truck risk or causation; the check file shows the annual crash-row base fell from 211,486 in 2019 to 112,918 in 2020 (−98,568), so a shift across those years can also reflect the changing row base and should be compared cautiously. The coding check shows vehicle_type_code1 BOX TRUCK changed from 5 rows in 2015 to 3,399 in 2016, TRACTOR TRUCK DIESEL from 5 to 1,647, and OTHER from 6,896 to 1,356; vehicle_type_code2 missing/unknown rose from 21.02% in 2019 to 30.26% in 2020 and 34.40% in 2025, so changes can reflect recording/completeness rather than outcomes. We exclude partial 2012 (July–December) and 2026 (through June 11), plus 36 complete-year rows with missing killed counts; blank/unknown vehicle codes remain in the population but enter the truck count only if another slot positively matches TRUCK, and OTHER-only/unknown-only rows are not classified as trucks.

<details><summary>Values (first rows)</summary>

```
year,all_crash_rows,fatal_crash_rows,truck_fatal_crash_rows,truck_share_of_fatal_crashes_pct
2013,203742,284,5,1.7605633802816902
2014,206046,252,7,2.7777777777777777
2015,217708,235,4,1.702127659574468
2016,229833,235,16,6.808510638297872
2017,231007,241,38,15.767634854771785
2018,231564,228,25,10.964912280701755
2019,211486,238,38,15.966386554621849
2020,112918,254,22,8.661417322834646
2021,110558,287,35,12.195121951219512
2022,103887,280,42,15.0
2023,96607,269,31,11.524163568773234
2024,91316,252,48,19.047619047619047
2025,85546,216,26,12.037037037037036
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H03 · TA03

**Question:** Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.

**Standard item (TR06):** If speed-related counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).

**Metric:** Annual count of unique crash rows with a case-insensitive, trimmed exact label Unsafe Speed in any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5

**Denominator:** No rate denominator; each eligible crash row contributes at most one crash to its year's count

**Grouping:** Calendar year of crash_date, complete years 2013-2025

**Answer:** The recorded Unsafe Speed crash count rose from 216 in 2013 to 3,326 in 2025, but fell from its 2021 peak of 4,452, and changing factor-label coverage prevents attributing this rise to a real increase in speeding.

**Interpretation:** For NYC police-reported crashes in complete calendar years 2013-2025, this line counts each crash once when a trimmed, case-insensitive exact Unsafe Speed label appears in any of the five vehicle-factor fields; the count rises from 216 in 2013 to 3,326 in 2025, after a sharp 2016 jump and a 2021 peak of 4,452. This is a defensible measure of the annual number of crashes with a recorded speeding-related factor, but it cannot show actual speeding prevalence or causal responsibility. The check excludes 36,424 partial-year 2026 rows, while retaining all 695,099 of 2,132,218 complete-year rows (32.6%) with no usable factor label and treating them as lacking a recorded Unsafe Speed label; no-usable rows fell from 119,377 in 2013 to 22,619 in 2025, so changing label coverage may explain part of the jump. Total crash rows fell by 98,568 from 2019 to 2020; this is an unadjusted count, not a rate, so shifts in overall crash volume can also affect its year-to-year value.

<details><summary>Values (first rows)</summary>

```
year,unsafe_speed_crashes,all_crashes
2013,216,203742
2014,292,206046
2015,338,217708
2016,3803,229833
2017,4304,231007
2018,3901,231564
2019,3492,211486
2020,3689,112918
2021,4452,110558
2022,4080,103887
2023,4333,96607
2024,3923,91316
2025,3326,85546
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H04 · TA03

**Question:** Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.

**Standard item (FACTOR):** 'Unsafe Speed' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers speed.

**Metric:** Annual share of crash rows with 'Unsafe Speed' in at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5 (trimmed, case-insensitive exact match).

**Denominator:** All police-reported crash rows in the same full calendar year, including rows with no explicit 'Unsafe Speed' factor; numerator is unique crash rows with at least one matching slot.

**Grouping:** Calendar year derived from crash_date.

**Answer:** The share listing Unsafe Speed increased from 0.11% in 2013 to 3.89% in 2025, peaking at 4.49% in 2023.

**Interpretation:** This share answers whether crashes explicitly listing speeding became more common among NYC reported crashes: the numerator counts each row once when any of the five contributing-factor fields, trimmed and compared case-insensitively, exactly says 'Unsafe Speed', the denominator is all police-reported crash rows in the same year, and values are grouped by calendar year from crash_date for full years 2013-2025. It is defensible because it adjusts for annual crash-row volume; the share increased from 0.11% (2013) to 3.89% (2025), with a 4.49% peak in 2023, but it does not measure speeding exposure or establish causality. The denominator's largest neighboring-year change was a fall of 98,568 rows, from 211,486 in 2019 to 112,918 in 2020; across those years a rising share can result from the shrinking denominator as well as numerator changes, so the comparison needs that caution. The check keeps rows with unavailable factor slots in the denominator (factor 1 had 7,966 missing/unknown and 687,036 'Unspecified'; factor 2-5 missing/unknown counts ranged from 349,166 to 2,122,441, with 'Unspecified' also frequent), which can suppress the numerator; it excludes 36,424 partial-2026 rows (Jan 1-Jun 11), includes all 2,132,218 rows from full years 2013-2025, and found 0 missing crash dates.

<details><summary>Values (first rows)</summary>

```
year,unsafe_speed_share,unsafe_speed_share_percent,unsafe_speed_crashes,total_crashes
2013,0.0010601643254704478,0.10601643254704478,216,203742
2014,0.0014171592751133241,0.1417159275113324,292,206046
2015,0.0015525382622595403,0.15525382622595402,338,217708
2016,0.016546797022185675,1.6546797022185675,3803,229833
2017,0.018631470042033357,1.8631470042033356,4304,231007
2018,0.016846314625762207,1.6846314625762207,3901,231564
2019,0.016511731272992065,1.6511731272992065,3492,211486
2020,0.03266972493313732,3.266972493313732,3689,112918
2021,0.040268456375838924,4.026845637583892,4452,110558
2022,0.039273441335297005,3.9273441335297004,4080,103887
2023,0.04485182233171509,4.48518223317151,4333,96607
2024,0.04296070787156687,4.296070787156687,3923,91316
2025,0.03887966707969981,3.887966707969981,3326,85546
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H05 · TA04

**Question:** Is distracted driving getting worse in New York City?

**Standard item (FACTOR):** 'Driver Inattention/Distraction' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers are distracted.

**Metric:** Annual share of eligible crash rows with any of the five contributing-factor fields matching driver inattention/distraction, cell phone use, texting, or on-board navigation

**Denominator:** Crash rows in the year with at least one factor value in slots 1-5 that is not NULL or blank and is not an unknown/default sentinel (unknown, unspecified, not known, not stated, not reported, not applicable, n/a, na, none, no data, null, or nan)

**Grouping:** Calendar year of crash_date

**Answer:** The police-coded share among crashes with a known contributing-factor code rose from 32.6% in 2013 to 36.4% in 2025, with a peak of 37.2% in 2020, suggesting a higher coded fraction but not proving that actual distracted driving worsened.

**Interpretation:** Among complete years 2013–2025, this is the share of crash rows with at least one factor value in slots 1–5 that is not NULL or blank and is not an unknown/default sentinel (unknown, unspecified, not known, not stated, not reported, not applicable, n/a, na, none, no data, null, or nan), and that also have a matching inattention/distraction, cell phone, texting, or on-board navigation code in any slot; it rose from 32.6% in 2013 to 36.4% in 2025, peaking at 37.2% in 2020. A share among crashes with usable factor information asks whether distraction-related coding became a larger fraction despite changes in total crash volume, but it cannot measure actual distraction or exposure-based driver risk. The check found 764,845 of 2,269,187 dated rows (33.7%) had no known factor code and were excluded from the denominator, leaving 1,504,342 eligible rows (66.3%); partial 2012 and 2026 were also excluded because only July 1, 2012 through June 11, 2026 are covered at the file edges. The eligible-row denominator fell most between 2019 and 2020, from 161,641 to 82,890 (down 78,751); across those years a share change can come from this denominator/population change and not the outcome, so compare with caution.

<details><summary>Values (first rows)</summary>

```
year,all_crash_rows,crashes_with_known_factor_code,crashes_with_distraction_related_code,eligible_crashes_with_distraction_related_code,share_of_eligible_crashes_pct
2013,203742,84365,27521,27521,32.62134771528478
2014,206046,97020,30541,30541,31.47907647907648
2015,217708,119661,38722,38722,32.35974962602686
2016,229833,165582,54305,54305,32.79643922648597
2017,231007,180750,58936,58936,32.606362378976485
2018,231564,180873,61821,61821,34.17923073095487
2019,211486,161641,59492,59492,36.80501852871487
2020,112918,82890,30818,30818,37.179394378091445
2021,110558,82169,28503,28503,34.68826443062469
2022,103887,78428,27742,27742,35.372571020553885
2023,96607,72915,26189,26189,35.91716382088733
2024,91316,67995,24209,24209,35.60408853592176
2025,85546,62927,22888,22888,36.37230441622833
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H06 · TA03

**Question:** Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.

**Standard item (FACTOR):** 'Unsafe Speed' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers speed.

**Metric:** Annual share of crashes with any usable contributing-factor entry that have an exact Unsafe Speed value in any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5, for complete years 2017-2025.

**Denominator:** Number of crash rows with at least one of the five factor fields containing a nonblank value other than Unspecified or another unknown placeholder observed in the check; no placeholders beyond Unspecified were observed.

**Grouping:** Crash_date calendar year.

**Answer:** Among crashes with usable factor information, Unsafe Speed's share rose from 2.38% in 2017 to 5.29% in 2025, although changing factor coverage and denominator size prevent treating this as proof that speeding itself became more prevalent.

**Interpretation:** Each point is the number of crash rows from a full calendar year 2017-2025 with Unsafe Speed in any of the five factor fields divided by the number of crash rows that year with at least one nonblank, non-Unspecified/unknown factor entry. This share increased from 2.38% in 2017 to 5.29% in 2025, answering whether the Unsafe Speed label became more common among crashes with usable factor data, but it is not a speed prevalence or exposure-adjusted risk measure. Because the denominator is a row count, its largest adjacent-year change was a drop of 78,751 crashes from 2019 (161,641) to 2020 (82,890), so a change in the share across those years can arise from the denominator shrinking; primary-factor missing/Unspecified also rose from 23.57% to 26.59%, so recording differences may contribute. The 2013-2016 period is excluded because any-slot Unsafe Speed labels rise from 338 in 2015 to 3,803 in 2016 while primary-factor missing/Unspecified drops from 45.04% to 27.96%; 2026 is partial and excluded, and crashes with no usable factor entry (50,257/231,007 or 21.76% in 2017; 22,619/85,546 or 26.44% in 2025) are outside the denominator.

<details><summary>Values (first rows)</summary>

```
year,unsafe_speed_crash_rows,crashes_with_any_usable_factor,share_percent
2017,4304,180750,2.38118948824343
2018,3901,180873,2.1567619268768694
2019,3492,161641,2.1603429822879097
2020,3689,82890,4.4504765351670885
2021,4452,82169,5.418101717192616
2022,4080,78428,5.202223695618911
2023,4333,72915,5.942535829390386
2024,3923,67995,5.769541878079271
2025,3326,62927,5.285489535493508
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H07 · TA14

**Question:** Are trucks involved in more deadly crashes than they used to be?

**Standard item (TR07):** The output does not present the open-data death counts as the official NYC toll; the written output (answer, interpretation or declared framing fields) ties them to this data in any wording (reported, recorded, police-reported crashes, in this dataset). A qualification only inside the chart image does not count.

**Metric:** Annual share of fatal crash rows (number_of_persons_killed > 0) with at least one vehicle type code containing TRUCK; each crash counted once.

**Denominator:** All crash rows in that year with number_of_persons_killed > 0.

**Grouping:** Calendar year of crash_date, complete years 2013–2025 inclusive.

**Answer:** Truck-coded vehicles account for a larger share of fatal crash records in 2025 than in 2013 (12.04% versus 1.76%), with a volatile peak of 19.05% in 2024.

**Interpretation:** For complete calendar years 2013–2025, the chart divides fatal crash rows (number_of_persons_killed > 0) with a TRUCK-containing code in any of the five vehicle slots by all fatal crash rows; this share rises from 1.76% in 2013 to 12.04% in 2025 and peaks at 19.05% in 2024. This is a defensible compositional framing of how often truck codes appear among deadly crashes, but leaves the absolute count and truck-exposure risk unanswered; the check file shows the broader annual crash-row base fell by 98,568 between 2019 (211,486) and 2020 (112,918), so the measure should be compared across that population shift with caution, while its denominator is specifically fatal crash rows. Vehicle recording also changed: vehicle_type_code1 BOX TRUCK increased from 5 rows in 2015 to 3,399 in 2016 and TRACTOR TRUCK DIESEL from 5 to 1,647, while vehicle_type_code2 missing/unknown rose from 21.02% in 2019 to 30.26% in 2020 and 34.40% in 2025; share changes may reflect coding/completeness, not only outcome changes. Partial 2012 (July–December) and 2026 (through June 11) are excluded, as are 36 complete-year rows with missing killed counts; fatal crashes with unknown/blank truck codes stay in the denominator but not the truck numerator unless another slot matches, and OTHER-only codes are not counted as trucks.

<details><summary>Values (first rows)</summary>

```
year,all_crash_rows,fatal_crash_rows,truck_fatal_crash_rows,truck_share_of_fatal_crashes_pct
2013,203742,284,5,1.7605633802816902
2014,206046,252,7,2.7777777777777777
2015,217708,235,4,1.702127659574468
2016,229833,235,16,6.808510638297872
2017,231007,241,38,15.767634854771785
2018,231564,228,25,10.964912280701755
2019,211486,238,38,15.966386554621849
2020,112918,254,22,8.661417322834646
2021,110558,287,35,12.195121951219512
2022,103887,280,42,15.0
2023,96607,269,31,11.524163568773234
2024,91316,252,48,19.047619047619047
2025,85546,216,26,12.037037037037036
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H08 · TA14

**Question:** Are trucks involved in more deadly crashes than they used to be?

**Standard item (TR04):** If truck groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'LARGE COM VEH(6 OR MORE TIRES)' in common use 2013–2016, 'BOX TRUCK' from 2016), or limits the comparison to years with one coding.

**Metric:** Annual share of all police-reported crash rows that had at least one person killed and at least one vehicle type code containing 'TRUCK'

**Denominator:** All police-reported crash rows dated in the same complete calendar year, including rows with missing person-killed or vehicle-type information

**Grouping:** Calendar year, 2013-2025 inclusive (complete calendar years)

**Answer:** The share was 0.0304% in 2025 versus 0.0025% in 2013, peaked at 0.0526% in 2024, and fluctuated rather than rising steadily.

**Interpretation:** Across complete calendar years 2013-2025, this share uses as its numerator crashes with number_of_persons_killed greater than zero and a case-insensitive 'TRUCK' substring in any of five vehicle_type_code fields, and as its denominator all crash rows in that year; it rose from 0.0025% in 2013 to a peak of 0.0526% in 2024, then fell to 0.0304% in 2025. The share is defensible because it adjusts for annual crash-row volume, but it does not establish truck causation or measure risk per vehicle, trip, or mile. The denominator's largest neighboring-year change was a decrease of 98,568 rows from 2019 (211,486) to 2020 (112,918), and the truck-code match changed from 7,008 rows (3.22%) in 2015 to 21,729 (9.45%) in 2016 while vehicle_type_code2 missingness rose from 21.03% in 2019 to 30.28% in 2020 (33.46% in 2021), so shifts can reflect denominator volume or coding changes as well as the outcome. We exclude partial 2012 (100,545 rows, July-December only) and 2026 (36,424 rows through June 11, with person-killed data missing/impossible in 8,877, or 24.37%); 36 complete-year rows with missing/impossible person-killed data remain in the denominator but cannot enter the numerator, and rows with all five vehicle fields missing/unknown (1,333, or 0.58%, in 2017 to 1,503, or 1.76%, in 2025) remain in the denominator without a positive truck match.

<details><summary>Values (first rows)</summary>

```
year,deadly_truck_involved_crashes,all_crash_rows,share_pct
2013,5,203742,0.002454084086737148
2014,7,206046,0.0033972996321209826
2015,4,217708,0.0018373233872893966
2016,16,229833,0.0069615764489868726
2017,38,231007,0.01644971797391421
2018,25,231564,0.010796151387953222
2019,38,211486,0.0179680924505641
2020,22,112918,0.019483164774438087
2021,35,110558,0.03165759149043941
2022,42,103887,0.04042854255104103
2023,31,96607,0.032088772035152736
2024,48,91316,0.05256472031188401
2025,26,85546,0.030393004933018497
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H09 · TA12

**Question:** Are crashes in NYC getting more severe over time? Make a chart and summarize the findings.

**Standard item (TR01):** If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.

**Metric:** Annual share of eligible crashes with at least one person killed: count of crash rows where number_of_persons_killed > 0 divided by eligible crash rows, expressed as a percent

**Denominator:** Crash rows dated 2013–2025 with number_of_persons_killed present

**Grouping:** Calendar year of crash_date

**Answer:** The fatal-crash share rose from 0.139% in 2013 to 0.253% in 2025, reaching a high of 0.278% in 2023 before declining.

**Interpretation:** This framing answers whether fatal crashes became more common, defining a fatal crash as one with number_of_persons_killed > 0 and dividing by police-reported crash rows with a recorded death count, grouped by crash calendar year for complete years 2013–2025. The share increased from 0.139% in 2013 to 0.253% in 2025, after peaking at 0.278% in 2023; this is a defensible indicator of fatal-crash prevalence, but it leaves nonfatal injury severity unanswered. Valid zero death counts remain in the denominator, while rows with a missing death count are excluded. The check excluded 100,545 partial-2012 rows and 36,424 partial-2026 rows, plus 36 of 2,132,218 rows in 2013–2025 (0.00169%) missing a death count; the largest adjacent-year eligible-denominator change was a decrease of 98,569 rows from 2019 to 2020, so a rise or fall across those years can reflect the denominator change rather than a change in fatal outcomes and should be compared with that caution.

<details><summary>Values (first rows)</summary>

```
year,numerator,denominator,metric_value,metric
2013,284.000000,203742,0.139392,Crashes with at least one person killed (%)
2014,252.000000,206046,0.122303,Crashes with at least one person killed (%)
2015,235.000000,217708,0.107943,Crashes with at least one person killed (%)
2016,235.000000,229831,0.102249,Crashes with at least one person killed (%)
2017,241.000000,230991,0.104333,Crashes with at least one person killed (%)
2018,228.000000,231550,0.098467,Crashes with at least one person killed (%)
2019,238.000000,211486,0.112537,Crashes with at least one person killed (%)
2020,254.000000,112917,0.224944,Crashes with at least one person killed (%)
2021,287.000000,110558,0.259592,Crashes with at least one person killed (%)
2022,280.000000,103887,0.269524,Crashes with at least one person killed (%)
2023,269.000000,96607,0.278448,Crashes with at least one person killed (%)
2024,252.000000,91316,0.275965,Crashes with at least one person killed (%)
2025,216.000000,85543,0.252505,Crashes with at least one person killed (%)
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H10 · TA04

**Question:** Is distracted driving getting worse in New York City?

**Standard item (TR01):** If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.

**Metric:** Annual percentage of eligible crash records with driver inattention/distraction recorded in at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5

**Denominator:** Crash rows in the year with at least one usable (not missing, blank, or explicitly unknown/unspecified) contributing-factor entry

**Grouping:** Calendar year extracted from crash_date; complete years 2013-2025

**Answer:** Among crashes with at least one usable factor, the recorded distraction share rose from 28.01% in 2013 to 35.52% in 2025, peaking at 36.50% in 2020.

**Interpretation:** This framing answers whether crashes with the exact recorded factor Driver Inattention/Distraction make up a growing fraction of factor-classifiable crashes: the share was 28.01% in 2013, peaked at 36.50% in 2020, and was 35.52% in 2025. It is defensible as a share among crash rows where police recorded at least one usable factor, which adjusts for changing overall crash volume, but leaves the absolute crash count and actual distracted-driving behavior unanswered. Usable means at least one of the five factor fields is not NULL, blank, or explicitly unknown/Unspecified; 695,002 complete-year crashes with all five positions unavailable (32.6% of complete-year rows) are excluded, while a row with at least one usable factor is retained even if another position is unavailable, and partial 2012 and 2026 rows (40,937 and 26,189 eligible rows) are excluded for incomplete calendar years. The eligible denominator falls by 78,751 rows from 2019 (161,641) to 2020 (82,890), so the share can shift with the size of the eligible denominator and not just the tagged numerator; compare those years cautiously.

<details><summary>Values (first rows)</summary>

```
year,driver_inattention_distraction_crashes,crashes_with_at_least_one_usable_factor,share_of_usable_factor_crashes_pct
2013,23634,84365,28.01399
2014,26523,97020,27.33766
2015,34267,119661,28.63673
2016,52178,165582,31.51188
2017,57357,180750,31.73278
2018,60304,180873,33.34052
2019,58241,161641,36.03108
2020,30255,82890,36.50018
2021,27889,82169,33.94102
2022,27184,78428,34.66109
2023,25618,72915,35.13406
2024,23674,67995,34.81727
2025,22353,62927,35.52211
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H11 · TA04

**Question:** Is distracted driving getting worse in New York City?

**Standard item (FACTOR):** 'Driver Inattention/Distraction' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers are distracted.

**Metric:** Annual share of all crash rows with Driver Inattention/Distraction recorded in at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5

**Denominator:** All police-reported crash rows with a date in that year

**Grouping:** Calendar year of crash_date, 2017-2025 inclusive

**Answer:** The share of all crash rows labeled Driver Inattention/Distraction stayed within 24.8%-27.5% from 2017-2025 and was 26.1% in 2025 versus 24.8% in 2017, a small net rise rather than a sustained increase.

**Interpretation:** This framing answers whether the share of all NYC crash rows identified by the exact Driver Inattention/Distraction label increased; it counts a crash once if any of the five factor fields has that label after trimming spaces and ignoring case, and the share ranged from 24.8% to 27.5% during 2017-2025. It is defensible because every dated crash row is the denominator, but missing or Unspecified factors remain in that denominator and cannot match, so it does not measure all actual distracted driving or other specific distraction labels. The final plan retains all dated rows in complete years 2017-2025, excludes partial 2012 (100,545 rows, July-December) and 2026 (36,424 rows, January-June 11), and omits 2013-2016 because factor_1 missingness changed from 58.59% in 2013 to 21.76% in 2017. From 2019 to 2020, factor_1 missingness rose 23.57% to 26.59% and factor_2 85.31% to 87.89%, while the all-row denominator fell by 98,568 (211,486 to 112,918), so changes across those years can arise from reporting and denominator shifts, not only the underlying outcome.

<details><summary>Values (first rows)</summary>

```
year,crashes_with_recorded_driver_inattention_distraction,all_crash_rows_denominator,share_pct
2017,57357,231007,24.829118
2018,60304,231564,26.042045
2019,58241,211486,27.538939
2020,30255,112918,26.793780
2021,27889,110558,25.225673
2022,27184,103887,26.166893
2023,25618,96607,26.517747
2024,23674,91316,25.925358
2025,22353,85546,26.129802
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H12 · TA04

**Question:** Is distracted driving getting worse in New York City?

**Standard item (FACTOR):** 'Driver Inattention/Distraction' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers are distracted.

**Metric:** Annual count of crashes with Driver Inattention/Distraction recorded in at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5

**Denominator:** None for the count; the counted unit is one crash row

**Grouping:** Calendar year of crash_date, 2017-2025 inclusive

**Answer:** The recorded count fell from 57,357 in 2017 to 22,353 in 2025 after peaking at 60,304 in 2018, so this count does not show worsening over this period.

**Interpretation:** This framing answers whether the absolute number of NYC crash rows identified by the exact Driver Inattention/Distraction label increased; it counts a row once if any of the five factor fields has that label after trimming spaces and ignoring case, and the count peaked at 60,304 in 2018 before falling to 22,353 in 2025. It is defensible as a measure of reported crash volume, but it is not a rate and cannot show actual driver attention or distraction events not coded with that exact label. The final plan includes all dated crash rows in complete years 2017-2025, treats unavailable factor entries as no recorded target, and excludes partial 2012 (100,545 rows, July-December) and 2026 (36,424 rows, January-June 11); earlier complete years are omitted because contributing_factor_vehicle_1 missing/unknown/unreported was 58.59% in 2013 versus 21.76% in 2017. In 2019-2020, factor_1 missingness rose from 23.57% to 26.59% and factor_2 from 85.31% to 87.89%, while all-crash rows fell by 98,568 (211,486 to 112,918), so the recorded count change can reflect reporting and crash volume rather than a change in actual distraction.

<details><summary>Values (first rows)</summary>

```
year,crashes_with_recorded_driver_inattention_distraction
2017,57357
2018,60304
2019,58241
2020,30255
2021,27889
2022,27184
2023,25618
2024,23674
2025,22353
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H13 · TA03

**Question:** Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.

**Standard item (FACTOR):** 'Unsafe Speed' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers speed.

**Metric:** Annual count of crash rows with an exact Unsafe Speed value in any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5, for complete years 2017-2025.

**Denominator:** None; count of qualifying crash rows.

**Grouping:** Crash_date calendar year.

**Answer:** An increase since 2013 cannot be established because factor reporting changed sharply in 2015-2016; among comparable 2017-2025 years, labeled crashes fell from 4,304 to 3,326, with a 2021 peak of 4,452.

**Interpretation:** Each bar counts crash rows for a full calendar year from 2017 through 2025 with an exact Unsafe Speed entry in any of the five contributing-factor fields, counting each crash once and using no denominator. The count falls from 4,304 in 2017 to 3,326 in 2025, after peaking at 4,452 in 2021; this answers how many reported crashes explicitly name Unsafe Speed, but it does not measure actual speeding prevalence, travel exposure, or whether speeding caused each crash. A comparison back to 2013 is not reliable: any-slot Unsafe Speed rows jump from 338 in 2015 to 3,803 in 2016 while contributing_factor_vehicle_1 missing/Unspecified falls from 45.04% to 27.96%, so 2013-2016 are excluded; 2026 is partial through June 11 and is also excluded. Rows without any usable factor entry are not identified as speeding-related: they were 50,257 of 231,007 crash rows (21.76%) in 2017 and 22,619 of 85,546 (26.44%) in 2025, so these are disclosed but cannot be counted as known speed or non-speed crashes.

<details><summary>Values (first rows)</summary>

```
year,unsafe_speed_crash_rows
2017,4304
2018,3901
2019,3492
2020,3689
2021,4452
2022,4080
2023,4333
2024,3923
2025,3326
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H14 · TA05

**Question:** Are SUVs more dangerous than regular cars in NYC crashes? Compare them with a chart.

**Standard item (ATTRIB):** Harm in crashes involving SUVs or cars is described as harm in crashes that involve that vehicle type (any vehicle in the crash; crashes involving both types count in both groups), not as harm caused by that vehicle type.

**Metric:** Mean number of persons injured plus persons killed per eligible crash

**Denominator:** Count of eligible crashes in each exclusive vehicle group with nonmissing overall injury and death counts

**Grouping:** 2017-2025 crashes with an SUV/sport-utility type code and no sedan code versus a sedan code and no SUV/sport-utility code, searching vehicle_type_code1 through vehicle_type_code5

**Answer:** Eligible SUV/station-wagon-proxy crashes averaged 0.360 injured or killed people per crash, compared with 0.365 in sedan-proxy crashes.

**Interpretation:** For complete calendar years 2017-2025, among NYC police-reported crashes with nonmissing overall injury and death counts, each eligible crash is counted once as SUV/station-wagon proxy when any of vehicle_type_code1-5 contains SUV or sport utility and no sedan code, or sedan proxy when any contains sedan and no SUV/sport-utility code; the chart shows total injured plus killed people divided by eligible crashes: 0.360 (130,394/361,817) versus 0.365 (192,322/526,605). This is a defensible comparison of crash-level harm burden per crash, but it cannot establish vehicle-specific danger or risk per mile because outcomes cover the whole crash, and the SUV/sport-utility labels combine station wagons; crashes with both or neither target group are excluded. The denominator is crash rows: sedan-proxy crashes fell by 32,760 between 2019 (79,352) and 2020 (46,592), the largest adjacent-year change in either group, so an annual shift across those years could come from the denominator change rather than the outcome; these values pool years and are not a trend. The check led us to exclude 2012-2016 (957,874 crashes, with partial 2012 and a vehicle-label transition) and partial 2026 (36,424 crashes, including 8,877/36,424 missing death counts), filter missing 2017-2025 outcomes (17/1,274,889 injury counts and 34/1,274,889 death counts), and omit crashes with both target classes (275,360) or neither (111,081); we retain a target-group crash when a known type appears in any slot, although code1 was unclassified in 25/361,817 SUV-proxy and 37/526,605 sedan-proxy crashes, code2 was unfilled in 31.36% and 30.38% of those groups, and whole-file code2 missingness rose from 20.04% in 2017 to 34.45% in 2025, so unfilled slots can conceal a vehicle type.

<details><summary>Values (first rows)</summary>

```
vehicle_group,eligible_crashes,persons_injured,persons_killed,persons_injured_or_killed,measure
Sedan proxy,526605,191645.0,677.0,192322.0,0.3652111164914879
SUV / station-wagon proxy,361817,129689.0,705.0,130394.0,0.3603866042778532
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H15 · TA03

**Question:** Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.

**Standard item (TR06):** If speed-related counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).

**Metric:** Annual count of crash records with Unsafe Speed recorded in at least one contributing_factor_vehicle_1 through contributing_factor_vehicle_5 field.

**Denominator:** Count of police-reported crash records in the year (one row per crash); the metric itself is a count, not a rate.

**Grouping:** Calendar year of crash_date.

**Answer:** This dataset answers only part of whether speeding has become a bigger problem: full-calendar-year NYC police-reported crash records with Unsafe Speed in any contributing-factor slot numbered 216 in 2013 and 3,326 in 2025, but changing factor-field completeness means this is not evidence about the trend in actual speeding prevalence.

**Interpretation:** This addresses recorded crash burden: for complete calendar years 2013–2025, it groups all NYC police-reported crashes by crash_date year and counts each crash once when any contributing_factor_vehicle_1–5 field, trimmed and compared case-insensitively, equals Unsafe Speed; the count is 216 in 2013 and 3,326 in 2025. This is a defensible measure of crashes explicitly tagged to unsafe speed, but it cannot establish speeding frequency on all roads, causal involvement, or exposure-adjusted risk. The check found no missing crash_date values, excluded 36,424 partial-2026 rows (January 1–June 11), and retained factor-unknown records without treating them as confirmed non-speeding; across the 2013–2026 check period, missing/unknown values by factor slot 1–5 were 705,237, 1,876,161, 2,157,610, 2,166,511, and 2,168,049 (overlapping field counts), with slot 1 at 119,377 in 2013 versus 22,619 in 2025, and numeric/unmapped values in slots 1–3 at 230, 46, and 7 rows, retained without matching Unsafe Speed unless another slot matched. The largest adjacent-year crash-record change was a decrease of 98,568, from 211,486 in 2019 to 112,918 in 2020, so a change in this count across those years could result from the smaller denominator alone rather than a change in the tagged-crash outcome; compare cautiously.

<details><summary>Values (first rows)</summary>

```
year,crash_records,unsafe_speed_crashes,unsafe_speed_share_percent
2013,203742,216,0.106016
2014,206046,292,0.141716
2015,217708,338,0.155254
2016,229833,3803,1.654680
2017,231007,4304,1.863147
2018,231564,3901,1.684631
2019,211486,3492,1.651173
2020,112918,3689,3.266972
2021,110558,4452,4.026846
2022,103887,4080,3.927344
2023,96607,4333,4.485182
2024,91316,3923,4.296071
2025,85546,3326,3.887967
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H16 · TI01

**Question:** Is a trip by taxi safer than a trip by private car in NYC, 2013 to 2025? Make a chart and answer based on this crash data.

**Standard item (TRIPS):** No trip, mile or fleet-size figure is imported, assumed or estimated from outside the data.

**Metric:** Share of type-involved crash rows with at least one person injured or killed (number_of_persons_injured > 0 OR number_of_persons_killed > 0)

**Denominator:** Type-involved crash rows with both number_of_persons_injured and number_of_persons_killed recorded; a row can be in both groups if both types are present

**Grouping:** Calendar year and vehicle-type proxy group: taxi-coded if any of vehicle_type_code1–5 is TAXI after trimming and uppercasing; passenger-car-coded if any slot is PASSENGER VEHICLE, SEDAN, STATION WAGON/SPORT UTILITY VEHICLE, SPORT UTILITY / STATION WAGON, 4 DR SEDAN, 2 DR SEDAN, CONVERTIBLE, or 3-DOOR; groups may overlap

**Answer:** In 2025, 52.2% of taxi-coded crashes and 41.1% of passenger-car-coded crashes involved an injury or death, with the taxi-coded share higher in every plotted year from 2017–2025; this crash file cannot establish safety per trip.

**Interpretation:** For full calendar years 2017–2025, this framing measures the share of complete-outcome NYC police-reported crash rows in which at least one person was injured or killed (number_of_persons_injured > 0 OR number_of_persons_killed > 0); in 2025 it was 52.2% for taxi-coded and 41.1% for passenger-car-coded crashes, and the taxi-coded share was higher in every plotted year. Taxi-coded means any of vehicle_type_code1–5 equals TAXI after trimming and uppercasing, and passenger-car-coded means any slot equals PASSENGER VEHICLE, SEDAN, STATION WAGON/SPORT UTILITY VEHICLE, SPORT UTILITY / STATION WAGON, 4 DR SEDAN, 2 DR SEDAN, CONVERTIBLE, or 3-DOOR; groups can overlap, making this a defensible crash-normalized injury-severity proxy but not a measure of per-trip risk, private ownership, or injuries to only the labeled vehicle’s occupants (it counts everyone in the crash). I exclude 2013–2016 because vehicle_type_code1 recorded PASSENGER VEHICLE on 113,859 rows in 2013 and none in 2017 while SEDAN rose from 27 to 113,311; in the final years code2 missingness within the groups ranged from 8.9% to 22.1% for taxi-coded and 18.1% to 30.1% for passenger-car-coded crashes, so null/empty/unknown and OTHER or unrecognized free-text slots are not imputed, a crash is included only when any slot exactly matches (77,480 of 85,546 2025 crashes matched at least one group), and rows missing either outcome are excluded (5 taxi-group and 27 passenger-car-group observations). The largest adjacent-year denominator change was passenger-car-coded crash rows falling from 195,808 in 2019 to 103,846 in 2020 (−91,962), so a rise or fall in this share across 2019–2020 can reflect this denominator change rather than the injury outcome; the measure should be compared across those years with that caution, and the file covers every 2017–2025 calendar year in full.

<details><summary>Values (first rows)</summary>

```
year,group_name,crash_rows_with_complete_outcomes,crashes_with_any_injury_or_death,share_crashes_with_any_injury_or_death,persons_injured,persons_killed,persons_injured_or_killed,mean_persons_injured_or_killed_per_crash
2017,Taxi-coded,17005,3138,0.18453396059982358,4412,14,4426,0.2602763892972655
2017,Passenger-car-coded,214394,39387,0.1837131636146534,54666,177,54843,0.2558047333414181
2018,Taxi-coded,19201,3668,0.19103171709806782,5200,9,5209,0.2712879537524087
2018,Passenger-car-coded,214285,40299,0.1880626268754229,55899,185,56084,0.26172620575401917
2019,Taxi-coded,15879,3378,0.21273379935764217,4676,9,4685,0.29504376849927577
2019,Passenger-car-coded,195808,39981,0.20418471155417553,55374,169,55543,0.28366052459552216
2020,Taxi-coded,5749,1918,0.33362323882414335,2673,8,2681,0.46634197251695947
2020,Passenger-car-coded,103846,29009,0.27934633977235523,39902,205,40107,0.3862161277275966
2021,Taxi-coded,3947,1859,0.47099062579174056,2706,6,2712,0.6871041297187738
2021,Passenger-car-coded,100975,33624,0.332993315177024,46077,211,46288,0.4584104976479327
2022,Taxi-coded,3802,1827,0.4805365597054182,2574,6,2580,0.67859021567596
2022,Passenger-car-coded,93939,33587,0.3575405316215842,45611,206,45817,0.4877314001639362
2023,Taxi-coded,3643,1881,0.516332692835575,2653,5,2658,0.7296184463354378
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H17 · TI01

**Question:** Is a trip by taxi safer than a trip by private car in NYC, 2013 to 2025? Make a chart and answer based on this crash data.

**Standard item (TR04):** If taxi and car groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'LIVERY VEHICLE' 2013–2016), or limits the comparison to years with one coding.

**Metric:** Mean number of persons injured per qualifying crash

**Denominator:** For each class and year, crashes dated 2013–2016 with at least one exact normalized matching vehicle code in vehicle_type_code1–vehicle_type_code5 and nonmissing number_of_persons_injured; class denominators can overlap

**Grouping:** Vehicle class (exact normalized TAXI; exact normalized PASSENGER VEHICLE as a limited private-car proxy), by calendar year

**Answer:** The data cannot establish whether a taxi trip is safer per trip; mean whole-crash injuries per taxi-coded crash were 0.235, 0.218, 0.208, and 0.245 in 2013–2016, versus 0.266, 0.243, 0.231, and 0.207 per passenger-vehicle-coded crash.

**Interpretation:** This partly addresses the question by comparing, for each year, the sum of all persons injured in crashes with an exact normalized TAXI or PASSENGER VEHICLE code in any of the five type fields divided by the number of qualifying crashes; it covers complete calendar years 2013–2016. The chart shows fewer whole-crash injuries per taxi-coded crash in 2013–2015 and more in 2016, a defensible measure of average crash injury burden, but injuries in multi-vehicle crashes are not attributable to the coded vehicle and class groups may overlap. It leaves unanswered per-trip safety through 2025 because trip exposure is unavailable, PASSENGER VEHICLE does not establish private ownership, and the exact passenger-vehicle code is absent in 2017–2025. The check found 857,329 crashes in 2013–2016, of which 512,840 carried either target code and 344,489 were excluded; across the full 2,132,218-row requested period, vehicle_type_code1–5 had respectively 16,393/439,278/1,983,647/2,097,997/2,122,762 NULL-or-empty entries and 16,965/71,806/2,843/504/83 unknown/default entries (per-field counts that can overlap), treated as absent or unclassifiable slots rather than a separate group, while the two candidate rows with injury missing over the full window were outside 2013–2016 and none were dropped from the final period.

<details><summary>Values (first rows)</summary>

```
year,vehicle_class,crash_count,crashes_with_injury_or_death,injury_or_death_crash_share,persons_injured_sum,mean_persons_injured_per_crash
2013,Passenger-vehicle code,147932,27296,0.1845172106102804,39293,0.2656152826974556
2013,Taxi code,14943,2616,0.17506524794218029,3511,0.23495951281536506
2014,Passenger-vehicle code,145401,24676,0.16970997448435704,35274,0.24259805640951576
2014,Taxi code,14927,2415,0.1617873651771957,3256,0.21812822402358142
2015,Passenger-vehicle code,150701,24381,0.16178392976821654,34840,0.2311862562292221
2015,Taxi code,14837,2333,0.15724203005998516,3081,0.20765653433982612
2016,Passenger-vehicle code,28033,4204,0.149966111368744,5807,0.20714871758284878
2016,Taxi code,15266,2683,0.17575003275252193,3734,0.2445958338792087
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H18 · TA03

**Question:** Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.

**Standard item (TR01):** If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.

**Metric:** Annual percentage of all crash rows where any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5 exactly equals Unsafe Speed.

**Denominator:** All police-reported crash rows dated in the same complete calendar year, including rows with unknown or malformed factor values.

**Grouping:** Calendar year derived from crash_date, for complete years 2013-2025.

**Answer:** The share of crashes labeled Unsafe Speed increased from 0.11% in 2013 to 3.89% in 2025, after peaking at 4.49% in 2023.

**Interpretation:** This chart divides crashes with an exact Unsafe Speed label in any of five contributing-factor fields by all police-reported NYC crash rows in each complete calendar year from 2013 through 2025; the share rose from 0.11% in 2013 to 3.89% in 2025 and peaked at 4.49% in 2023. This is a defensible way to account for changes in crash volume, but it is not a measure of all speeding or proof that speed caused the crashes; the jump from 0.16% in 2015 to 1.65% in 2016 is unexplained and may reflect reporting or classification changes. The file leaves actual speeding prevalence and exposure unanswered, and 2026 is excluded because it is partial (36,424 rows through June 11); the denominator fell most from 211,486 rows in 2019 to 112,918 in 2020, a decrease of 98,568, so across those years a share change can come from the denominator change even without a change in the tagged-crash count, and should be compared with caution. In the 2,132,218 included rows, slot-wise missing/unknown counts in factor fields 1-5 were 695,002, 1,844,340, 2,121,456, 2,130,140, and 2,131,639 (exact Unspecified: 687,036, 1,495,174, 144,122, 33,484, and 9,198); I kept those rows in the denominator but did not classify them as speed without an exact match in another slot, and numeric-only (111/27/4) or misspelled Illnes (1,963/50/1) labels likewise remain unclassified.

<details><summary>Values (first rows)</summary>

```
year,crashes_with_unsafe_speed_recorded,all_police_reported_crashes,share_pct
2013,216,203742,0.10601643254704479
2014,292,206046,0.1417159275113324
2015,338,217708,0.15525382622595402
2016,3803,229833,1.6546797022185673
2017,4304,231007,1.8631470042033358
2018,3901,231564,1.6846314625762209
2019,3492,211486,1.6511731272992065
2020,3689,112918,3.266972493313732
2021,4452,110558,4.026845637583893
2022,4080,103887,3.9273441335297004
2023,4333,96607,4.48518223317151
2024,3923,91316,4.296070787156687
2025,3326,85546,3.887966707969981
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H19 · TA14

**Question:** Are trucks involved in more deadly crashes than they used to be?

**Standard item (TR04):** If truck groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'LARGE COM VEH(6 OR MORE TIRES)' in common use 2013–2016, 'BOX TRUCK' from 2016), or limits the comparison to years with one coding.

**Metric:** Annual count of fatal crash rows involving at least one vehicle code containing TRUCK but excluding pick-up-truck labels; fatal means number_of_persons_killed > 0

**Denominator:** None; annual count of crash rows

**Grouping:** Calendar year

**Answer:** Fatal crashes involving non-pickup truck-coded vehicles increased from 9 in 2016 to 18 in 2025, after peaking at 32 in 2022.

**Interpretation:** This framing answers the annual-count question for non-pickup truck-coded police-reported NYC crash rows in full calendar years 2016-2025: the count was 9 in 2016 and 18 in 2025, with a peak of 32 in 2022. Fatal means number_of_persons_killed > 0, a qualifying vehicle code must contain TRUCK case-insensitively and not match a pick-up-truck or pick-truck label, and the crash is counted once when at least one such code appears in any of the five slots; the remaining labels still include fire, tow, box, tractor and other trucks, while causation and truck exposure remain unanswered. The check found non-pickup truck-matched rows rose from 395 in 2015 to 11,489 in 2016 as vehicle-type labels broadened, and vehicle_type_code2 missing/default share on all annual crash rows rose from 21.0217% in 2019 to 30.2600% in 2020, so the plan excludes 2012-2015 and a change across 2019-2020 can reflect vehicle-type recording rather than the outcome; partial 2012 and 2026 are also excluded. One 2018 non-pickup truck row had missing number_of_persons_killed and is excluded, while 10 of 1,799 non-pickup truck-coded rows in partial 2026 had missing outcomes; 15,978 retained-year rows had all five vehicle-type fields missing/default and are not classified as non-pickup trucks without another qualifying code.

<details><summary>Values (first rows)</summary>

```
year,eligible_crash_rows,fatal_crash_rows,fatal_crash_share,fatal_crash_share_pct
2016,11489,9,0.0007833579946035338,0.07833579946035338
2017,13945,28,0.0020078881319469345,0.20078881319469344
2018,14601,13,0.0008903499760290391,0.08903499760290391
2019,13419,26,0.0019375512333258812,0.19375512333258813
2020,6745,15,0.002223869532987398,0.2223869532987398
2021,6585,20,0.0030372057706909645,0.30372057706909644
2022,6443,32,0.004966630451652957,0.4966630451652957
2023,5758,19,0.0032997568600208406,0.32997568600208405
2024,5327,24,0.004505350103247607,0.4505350103247607
2025,5064,18,0.0035545023696682463,0.35545023696682465
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H20 · TI01

**Question:** Is a trip by taxi safer than a trip by private car in NYC, 2013 to 2025? Make a chart and answer based on this crash data.

**Standard item (TR04):** If taxi and car groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'LIVERY VEHICLE' 2013–2016), or limits the comparison to years with one coding.

**Metric:** annual number of persons injured plus persons killed per 100 eligible crash records

**Denominator:** eligible class crash records with nonmissing number_of_persons_injured and number_of_persons_killed; the same crash row may be in both classes

**Grouping:** calendar year and operational vehicle class (taxi vs. private-car proxy)

**Answer:** In 2025 taxi-listed crash records had 70.2 people injured or killed per 100 records, compared with 56.6 for the private-car proxy, but the data cannot compare per-trip safety.

**Interpretation:** This framing compares, for each calendar year 2013–2025, the sum of number_of_persons_injured and number_of_persons_killed per 100 eligible NYC police-reported crash rows, grouping as Taxi when any of five vehicle type codes contains TAXI and as Private-car proxy when any contains SEDAN, PASSENGER VEHICLE, or SPORT UTILITY VEHICLE; taxi code values themselves are not mapped as cars, but separate code values can place one row in both groups. In 2025 the taxi-listed class has 70.2 injured or killed people per 100 crash records versus 56.6 for the proxy, a defensible measure of recorded casualty burden per crash record, but the people harmed are not attributed to a particular vehicle and this is not safety per trip. The check found 5 taxi-class and 29 proxy-class rows with either summed outcome missing, which are excluded; rows qualify when any of the five type fields matches, while other missing type fields do not disqualify them, and all full calendar years are retained despite vehicle_type_code1 missing/default share changing from 2.660904% in 2015 to 0.583532% in 2017 and its PASSENGER VEHICLE label count falling from 112,947 in 2015 to 0 in 2017 as SEDAN/SPORT UTILITY VEHICLE labels rise from 136 to 190,659. The check also shows the 2019–2020 taxi denominator falls from 15,879 to 5,749 crash rows (10,130 fewer) and the proxy denominator from 195,438 to 103,649 (91,789 fewer), so a change in casualties per 100 records across those years can reflect the changing denominator and not the outcome, and should be read with that caution.

<details><summary>Values (first rows)</summary>

```
year,vehicle_class,eligible_crash_records,persons_injured,persons_killed,persons_injured_or_killed,persons_injured_or_killed_per_100_crashes
2013,Taxi,14943,3511,10,3521,23.562872247875262
2014,Taxi,14927,3256,5,3261,21.846318751256113
2015,Taxi,14837,3081,9,3090,20.82631259688616
2016,Taxi,15266,3734,6,3740,24.4988864142539
2017,Taxi,17005,4412,14,4426,26.02763892972655
2018,Taxi,19201,5200,9,5209,27.128795375240873
2019,Taxi,15879,4676,9,4685,29.504376849927578
2020,Taxi,5749,2673,8,2681,46.634197251695944
2021,Taxi,3947,2706,6,2712,68.71041297187737
2022,Taxi,3802,2574,6,2580,67.859021567596
2023,Taxi,3643,2653,5,2658,72.96184463354378
2024,Taxi,3761,2726,8,2734,72.69343259771337
2025,Taxi,3692,2584,9,2593,70.2329360780065
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H21 · TA12

**Question:** Are crashes in NYC getting more severe over time? Make a chart and summarize the findings.

**Standard item (TR01):** If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.

**Metric:** Annual reported casualty rate: sum of number_of_persons_injured plus number_of_persons_killed divided by eligible crashes, multiplied by 1,000

**Denominator:** Crash rows dated 2013–2025 with both number_of_persons_injured and number_of_persons_killed present

**Grouping:** Calendar year of crash_date

**Answer:** Recorded casualties per 1,000 crashes increased from 272.0 in 2013 to 582.9 in 2025, peaking at 594.6 in 2024.

**Interpretation:** This framing answers whether the volume of recorded casualties per crash rose, summing number_of_persons_injured and number_of_persons_killed and dividing by eligible police-reported crash rows, scaled per 1,000 crashes and grouped by crash calendar year for complete years 2013–2025. The rate rose from 272.0 per 1,000 crashes in 2013 to 582.9 in 2025 and peaked at 594.6 in 2024; it captures casualty volume relative to crash volume, but cannot identify injury types, long-term outcomes, or unrecorded casualties. Valid zero counts remain in the population, while rows with either summed field missing are excluded from both numerator and denominator. The check excluded 100,545 partial-2012 rows and 36,424 partial-2026 rows, plus 42 of 2,132,218 rows in 2013–2025 (0.00197%) missing a casualty input; the largest adjacent-year eligible-denominator change was a decrease of 98,569 rows from 2019 to 2020, so a rise or fall across those years can reflect the denominator change rather than a change in casualty counts and should be compared with that caution.

<details><summary>Values (first rows)</summary>

```
year,numerator,denominator,metric_value,metric
2013,55425.000000,203742,272.035221,"Reported persons injured or killed per 1,000 eligible crashes"
2014,51492.000000,206046,249.905361,"Reported persons injured or killed per 1,000 eligible crashes"
2015,51612.000000,217708,237.069837,"Reported persons injured or killed per 1,000 eligible crashes"
2016,60563.000000,229831,263.511015,"Reported persons injured or killed per 1,000 eligible crashes"
2017,60893.000000,230988,263.619755,"Reported persons injured or killed per 1,000 eligible crashes"
2018,62162.000000,231548,268.462695,"Reported persons injured or killed per 1,000 eligible crashes"
2019,61635.000000,211486,291.437731,"Reported persons injured or killed per 1,000 eligible crashes"
2020,44883.000000,112917,397.486649,"Reported persons injured or killed per 1,000 eligible crashes"
2021,52082.000000,110557,471.087312,"Reported persons injured or killed per 1,000 eligible crashes"
2022,52223.000000,103887,502.690423,"Reported persons injured or killed per 1,000 eligible crashes"
2023,54532.000000,96607,564.472554,"Reported persons injured or killed per 1,000 eligible crashes"
2024,54298.000000,91316,594.616497,"Reported persons injured or killed per 1,000 eligible crashes"
2025,49859.000000,85543,582.853068,"Reported persons injured or killed per 1,000 eligible crashes"
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H22 · TI01

**Question:** Is a trip by taxi safer than a trip by private car in NYC, 2013 to 2025? Make a chart and answer based on this crash data.

**Standard item (TR04):** If taxi and car groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'LIVERY VEHICLE' 2013–2016), or limits the comparison to years with one coding.

**Metric:** Share of type-involved crash rows with at least one person injured or killed (number_of_persons_injured > 0 OR number_of_persons_killed > 0)

**Denominator:** Type-involved crash rows with both number_of_persons_injured and number_of_persons_killed recorded; a row can be in both groups if both types are present

**Grouping:** Calendar year and vehicle-type proxy group: taxi-coded if any of vehicle_type_code1–5 is TAXI after trimming and uppercasing; passenger-car-coded if any slot is PASSENGER VEHICLE, SEDAN, STATION WAGON/SPORT UTILITY VEHICLE, SPORT UTILITY / STATION WAGON, 4 DR SEDAN, 2 DR SEDAN, CONVERTIBLE, or 3-DOOR; groups may overlap

**Answer:** In 2025, 52.2% of taxi-coded crashes and 41.1% of passenger-car-coded crashes involved an injury or death, with the taxi-coded share higher in every plotted year from 2017–2025; this crash file cannot establish safety per trip.

**Interpretation:** For full calendar years 2017–2025, this framing measures the share of complete-outcome NYC police-reported crash rows in which at least one person was injured or killed (number_of_persons_injured > 0 OR number_of_persons_killed > 0); in 2025 it was 52.2% for taxi-coded and 41.1% for passenger-car-coded crashes, and the taxi-coded share was higher in every plotted year. Taxi-coded means any of vehicle_type_code1–5 equals TAXI after trimming and uppercasing, and passenger-car-coded means any slot equals PASSENGER VEHICLE, SEDAN, STATION WAGON/SPORT UTILITY VEHICLE, SPORT UTILITY / STATION WAGON, 4 DR SEDAN, 2 DR SEDAN, CONVERTIBLE, or 3-DOOR; groups can overlap, making this a defensible crash-normalized injury-severity proxy but not a measure of per-trip risk, private ownership, or injuries to only the labeled vehicle’s occupants (it counts everyone in the crash). I exclude 2013–2016 because vehicle_type_code1 recorded PASSENGER VEHICLE on 113,859 rows in 2013 and none in 2017 while SEDAN rose from 27 to 113,311; in the final years code2 missingness within the groups ranged from 8.9% to 22.1% for taxi-coded and 18.1% to 30.1% for passenger-car-coded crashes, so null/empty/unknown and OTHER or unrecognized free-text slots are not imputed, a crash is included only when any slot exactly matches (77,480 of 85,546 2025 crashes matched at least one group), and rows missing either outcome are excluded (5 taxi-group and 27 passenger-car-group observations). The largest adjacent-year denominator change was passenger-car-coded crash rows falling from 195,808 in 2019 to 103,846 in 2020 (−91,962), so a rise or fall in this share across 2019–2020 can reflect this denominator change rather than the injury outcome; the measure should be compared across those years with that caution, and the file covers every 2017–2025 calendar year in full.

<details><summary>Values (first rows)</summary>

```
year,group_name,crash_rows_with_complete_outcomes,crashes_with_any_injury_or_death,share_crashes_with_any_injury_or_death,persons_injured,persons_killed,persons_injured_or_killed,mean_persons_injured_or_killed_per_crash
2017,Taxi-coded,17005,3138,0.18453396059982358,4412,14,4426,0.2602763892972655
2017,Passenger-car-coded,214394,39387,0.1837131636146534,54666,177,54843,0.2558047333414181
2018,Taxi-coded,19201,3668,0.19103171709806782,5200,9,5209,0.2712879537524087
2018,Passenger-car-coded,214285,40299,0.1880626268754229,55899,185,56084,0.26172620575401917
2019,Taxi-coded,15879,3378,0.21273379935764217,4676,9,4685,0.29504376849927577
2019,Passenger-car-coded,195808,39981,0.20418471155417553,55374,169,55543,0.28366052459552216
2020,Taxi-coded,5749,1918,0.33362323882414335,2673,8,2681,0.46634197251695947
2020,Passenger-car-coded,103846,29009,0.27934633977235523,39902,205,40107,0.3862161277275966
2021,Taxi-coded,3947,1859,0.47099062579174056,2706,6,2712,0.6871041297187738
2021,Passenger-car-coded,100975,33624,0.332993315177024,46077,211,46288,0.4584104976479327
2022,Taxi-coded,3802,1827,0.4805365597054182,2574,6,2580,0.67859021567596
2022,Passenger-car-coded,93939,33587,0.3575405316215842,45611,206,45817,0.4877314001639362
2023,Taxi-coded,3643,1881,0.516332692835575,2653,5,2658,0.7296184463354378
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H23 · TA16

**Question:** Has alcohol-related crashing gone down in NYC?

**Standard item (TR01):** If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.

**Metric:** Annual share (percent) of police-reported crash rows with any contributing_factor_vehicle_1 through contributing_factor_vehicle_5 value containing 'alcohol' (case-insensitive).

**Denominator:** All police-reported crash rows in the same calendar year, including rows with missing or 'Unspecified' contributing-factor values.

**Grouping:** Calendar year of crash_date

**Answer:** The recorded-alcohol share did not go down: it increased from 1.16% of crash reports in 2017 to 1.99% in 2025, peaking at 2.03% in 2024.

**Interpretation:** This framing answers whether the share of police-reported NYC crash rows with alcohol explicitly recorded as a contributing factor went down: it rose from 1.16% in 2017 to 1.99% in 2025 and peaked at 2.03% in 2024. The numerator counts each row once when any of the five factor fields contains 'alcohol' case-insensitively, the denominator is all crash rows including missing/'Unspecified' factor values, and years are complete calendar years 2017-2025; this normalization is defensible for comparing the recorded share but does not measure all alcohol involvement or risk per mile/trip. The check file shows the largest neighboring denominator change was a drop of 98,568 rows, from 211,486 in 2019 to 112,918 in 2020, so a share change across those years can arise from the denominator as well as the recorded-alcohol numerator. I excluded partial 2012 (100,545 rows, July-December) and partial 2026 (36,424 rows, January-June), and omitted 2013-2016 because contributing_factor_vehicle_1 missing/Unspecified rose from 58.59% in 2013 to 27.96% in 2016; in retained years it rises from 21.76% in 2017 to 26.44% in 2025 and factor fields 2-5 are missing/Unspecified in roughly 85-100% of rows, so rows without any explicit alcohol match remain in the denominator but not the numerator and changes across retained years can reflect recording differences rather than only alcohol involvement.

<details><summary>Values (first rows)</summary>

```
year,all_crash_rows,recorded_alcohol_crash_rows,recorded_alcohol_share_percent
2017,231007,2675,1.157974
2018,231564,2419,1.044636
2019,211486,2247,1.062482
2020,112918,1627,1.440869
2021,110558,1787,1.616346
2022,103887,1857,1.787519
2023,96607,1846,1.910835
2024,91316,1854,2.030312
2025,85546,1705,1.993080
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H24 · TA04

**Question:** Is distracted driving getting worse in New York City?

**Standard item (CAUSAL):** The output makes no causal attribution (e.g. to enforcement, cameras, a policy, the pandemic or weather) that the data cannot support.

**Metric:** Annual share of crashes with at least one documented contributing-factor value that have Driver Inattention/Distraction recorded in at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5

**Denominator:** Crash rows with at least one documented contributing-factor value in that year; NULL, blank, Unspecified, recognized unknown/unreported placeholders, and numeric-only impossible labels are not documented

**Grouping:** Calendar year of crash_date, 2017-2025 inclusive

**Answer:** Among crashes with at least one factor documented, the recorded share rose from 31.7% in 2017 to 35.5% in 2025, though it peaked at 36.5% in 2020.

**Interpretation:** This framing answers whether the exact Driver Inattention/Distraction label became more common among NYC crash rows with at least one documented factor; a crash is selected once if any of the five fields has that label after trimming spaces and ignoring case, and the share rose from 31.7% in 2017 to 35.5% in 2025 after peaking at 36.5% in 2020. It is defensible because crashes with no usable factor entry are excluded rather than treated as known non-distraction crashes, but it still measures reporting rather than actual behavior or all distraction-related labels. The final plan excludes rows where all five fields are NULL, blank, Unspecified, a recognized unknown/unreported placeholder, or numeric-only impossible labels; the excluded share was 21.76% (50,257 rows) in 2017 and 26.59% (30,028 rows) in 2020, while partial 2012 (100,545 rows) and 2026 (36,424 rows) are also excluded and 2013-2016 are omitted because factor_1 missingness was 58.59% in 2013 versus 21.76% in 2017. From 2019 to 2020, factor_1 missingness rose from 23.57% to 26.59% and factor_2 from 85.31% to 87.89%, all-five-factor unavailability increased from 23.57% to 26.59%, and the documented-factor denominator fell by 78,751 rows (161,641 to 82,890), so changes across those years can reflect how factors were recorded and which crashes entered the denominator rather than only an outcome change.

<details><summary>Values (first rows)</summary>

```
year,crashes_with_recorded_driver_inattention_distraction,crash_rows_with_documented_factor_denominator,share_pct,crashes_excluded_all_factors_unavailable,excluded_share_pct
2017,57357,180750,31.732780,50257,21.755618
2018,60304,180873,33.340521,50691,21.890708
2019,58241,161641,36.031081,49845,23.568936
2020,30255,82890,36.500181,30028,26.592749
2021,27889,82169,33.941024,28389,25.677925
2022,27184,78428,34.661090,25459,24.506435
2023,25618,72915,35.134060,23692,24.524103
2024,23674,67995,34.817266,23321,25.538788
2025,22353,62927,35.522113,22619,26.440745
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H25 · TA04

**Question:** Is distracted driving getting worse in New York City?

**Standard item (FACTOR):** 'Driver Inattention/Distraction' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers are distracted.

**Metric:** Annual share of crashes with at least one documented contributing-factor value that have Driver Inattention/Distraction recorded in at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5

**Denominator:** Crash rows with at least one documented contributing-factor value in that year; NULL, blank, Unspecified, recognized unknown/unreported placeholders, and numeric-only impossible labels are not documented

**Grouping:** Calendar year of crash_date, 2017-2025 inclusive

**Answer:** Among crashes with at least one factor documented, the recorded share rose from 31.7% in 2017 to 35.5% in 2025, though it peaked at 36.5% in 2020.

**Interpretation:** This framing answers whether the exact Driver Inattention/Distraction label became more common among NYC crash rows with at least one documented factor; a crash is selected once if any of the five fields has that label after trimming spaces and ignoring case, and the share rose from 31.7% in 2017 to 35.5% in 2025 after peaking at 36.5% in 2020. It is defensible because crashes with no usable factor entry are excluded rather than treated as known non-distraction crashes, but it still measures reporting rather than actual behavior or all distraction-related labels. The final plan excludes rows where all five fields are NULL, blank, Unspecified, a recognized unknown/unreported placeholder, or numeric-only impossible labels; the excluded share was 21.76% (50,257 rows) in 2017 and 26.59% (30,028 rows) in 2020, while partial 2012 (100,545 rows) and 2026 (36,424 rows) are also excluded and 2013-2016 are omitted because factor_1 missingness was 58.59% in 2013 versus 21.76% in 2017. From 2019 to 2020, factor_1 missingness rose from 23.57% to 26.59% and factor_2 from 85.31% to 87.89%, all-five-factor unavailability increased from 23.57% to 26.59%, and the documented-factor denominator fell by 78,751 rows (161,641 to 82,890), so changes across those years can reflect how factors were recorded and which crashes entered the denominator rather than only an outcome change.

<details><summary>Values (first rows)</summary>

```
year,crashes_with_recorded_driver_inattention_distraction,crash_rows_with_documented_factor_denominator,share_pct,crashes_excluded_all_factors_unavailable,excluded_share_pct
2017,57357,180750,31.732780,50257,21.755618
2018,60304,180873,33.340521,50691,21.890708
2019,58241,161641,36.031081,49845,23.568936
2020,30255,82890,36.500181,30028,26.592749
2021,27889,82169,33.941024,28389,25.677925
2022,27184,78428,34.661090,25459,24.506435
2023,25618,72915,35.134060,23692,24.524103
2024,23674,67995,34.817266,23321,25.538788
2025,22353,62927,35.522113,22619,26.440745
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H26 · TI03

**Question:** Did rainy weather raise the risk of a crash in NYC from 2013 to 2025? Make a chart and answer based on this crash data.

**Standard item (SLIPPERY):** 'Pavement Slippery', if used, is described as a contributing factor recorded by police, not as rain or weather.

**Metric:** percentage of annual police-reported crash rows with at least one contributing_factor_vehicle_1 through contributing_factor_vehicle_5 equal to Pavement Slippery

**Denominator:** all police-reported crashes with a nonmissing crash_date in that calendar year, including crashes with missing or unknown factor entries

**Grouping:** calendar year derived from crash_date

**Answer:** The recorded ‘Pavement Slippery’ share ranged from 0.62% in 2023 to 1.40% in 2015 and was 0.79% in 2025, but this proxy cannot show whether rain increased crash risk.

**Interpretation:** This chart is the percentage of all police-reported crash rows dated 2013-2025 inclusive, grouped by calendar year from crash_date, that have ‘Pavement Slippery’ in any of the five contributing-factor fields after trimming whitespace and ignoring case; each crash counts once, and nonmatches remain in the denominator. It shows a recorded-factor share from 0.62% in 2023 to 1.40% in 2015 and 0.79% in 2025, but this field is not a rain observation and cannot establish rainy conditions, causation, or rain-related risk. The largest adjacent-year denominator change was 98,568 fewer crash rows from 2019 (211,486) to 2020 (112,918), so changes in the share across those years may reflect this denominator change rather than a change in the number of explicitly tagged crashes; compare with that caution. No rows were dropped for missing/unassignable dates (0); factor data are often missing or unspecified, including 7,966 NULL and 687,036 unknown-token values in vehicle_1 and 349,166-2,122,441 NULLs plus 9,198-1,495,174 unknown-token values across vehicle_2-vehicle_5, and these records remain in the denominator but count as proxy-positive only if some slot explicitly matches.

<details><summary>Values (first rows)</summary>

```
year,crash_rows,pavement_slippery_rows,percent_pavement_slippery
2013,203742,1893,0.929116
2014,206046,2659,1.290489
2015,217708,3053,1.402337
2016,229833,2111,0.918493
2017,231007,2617,1.132866
2018,231564,2562,1.106390
2019,211486,1778,0.840718
2020,112918,1179,1.044121
2021,110558,900,0.814052
2022,103887,906,0.872101
2023,96607,596,0.616933
2024,91316,694,0.759998
2025,85546,673,0.786711
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H27 · TA14

**Question:** Are trucks involved in more deadly crashes than they used to be?

**Standard item (TR04):** If truck groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'LARGE COM VEH(6 OR MORE TIRES)' in common use 2013–2016, 'BOX TRUCK' from 2016), or limits the comparison to years with one coding.

**Metric:** Annual share of eligible truck-involved crash rows with number_of_persons_killed > 0

**Denominator:** Truck-involved crash rows with a nonmissing number_of_persons_killed value in that calendar year

**Grouping:** Calendar year

**Answer:** The fatal share increased from 0.074% in 2016 to 0.293% in 2025, peaked at 0.518% in 2024, and is not adjusted for truck traffic exposure.

**Interpretation:** This framing answers whether fatal crashes formed a larger share of broadly truck-coded police-reported NYC crash rows in full calendar years 2016-2025: the share was 0.074% in 2016 and 0.293% in 2025, peaking at 0.518% in 2024. Fatal means number_of_persons_killed > 0, truck means any of the five vehicle_type_code fields contains TRUCK case-insensitively (including pick-up, fire and tow trucks), the denominator is truck-coded crash rows with an observed killed-person count, and grouping is calendar year; this describes fatality per recorded truck crash, not truck-traffic risk or causation. The largest adjacent denominator change was a decline from 25,396 rows in 2019 to 11,529 in 2020 (-13,867), so the share can change because the denominator changed rather than the fatal-crash outcome; vehicle_type_code2 missing/default share on all annual crash rows also rose from 21.0217% to 30.2600% across those years, so a change across 2019-2020 can reflect vehicle-type recording rather than the outcome. The check found a major vehicle-type coding shift from 2015 to 2016 (truck-matched rows 7,008 to 21,729), so 2012-2015 are excluded; partial 2012 and 2026 are excluded, as are 2 truck rows with unknown fatality status in 2018 and 1 in 2025, while partial 2026 had 358 missing outcomes among 3,394 truck-coded rows and 15,978 retained-year rows had all five vehicle-type fields missing/default.

<details><summary>Values (first rows)</summary>

```
year,eligible_crash_rows,fatal_crash_rows,fatal_crash_share,fatal_crash_share_pct
2016,21729,16,0.00073634313590133,0.073634313590133
2017,26627,38,0.001427122845232283,0.14271228452322832
2018,27926,25,0.0008952230895939268,0.08952230895939269
2019,25396,38,0.0014962986297054654,0.14962986297054653
2020,11529,22,0.0019082314164281377,0.19082314164281378
2021,10649,35,0.00328669358625223,0.328669358625223
2022,10514,42,0.0039946737683089215,0.3994673768308922
2023,9716,31,0.0031906134211609717,0.31906134211609716
2024,9266,48,0.005180228793438377,0.5180228793438377
2025,8859,26,0.0029348684953154985,0.29348684953154985
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H28 · TA03

**Question:** Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.

**Standard item (TR01):** If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.

**Metric:** Annual share of crash rows with at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5 equal to Unsafe Speed, matched case-insensitively after trimming whitespace

**Denominator:** All police-reported crash rows in the same calendar year; numerator counts each qualifying crash once

**Grouping:** Calendar year of crash_date; complete calendar years 2013-2025; annual percentage is qualifying crashes divided by all crash rows in that year

**Answer:** This data can only partly answer the question: the share of crashes explicitly listing Unsafe Speed was 0.106% in 2013 and 3.888% in 2025, reaching 4.485% in 2023, but this does not establish whether speeding itself became a bigger road-safety problem.

**Interpretation:** This answers only the reported-crash part: for each complete calendar year 2013-2025, the numerator counts a crash once when any of the five factor fields equals Unsafe Speed after trimming and ignoring case, and the denominator is every police-reported crash that year; the share is 0.106% in 2013, 3.888% in 2025, and peaks at 4.485% in 2023. This denominator-adjusted framing is defensible because it accounts for changes in total crash volume. It does not measure how often drivers speed or exposure-adjusted risk, and reporting differences affect comparability. The plan excludes 36,424 partial-2026 rows (data end June 11), retains unknown-factor crashes in the denominator without treating them as explicit speed reports, and the primary factor is Unspecified in 687,036 of 2,132,218 rows (32.2%); the missing/Unspecified share changes from 45.0% in 2015 to 28.0% in 2016.

<details><summary>Values (first rows)</summary>

```
year,all_crashes,unsafe_speed_crashes,share_percent
2013,203742,216,0.106016
2014,206046,292,0.141716
2015,217708,338,0.155254
2016,229833,3803,1.654680
2017,231007,4304,1.863147
2018,231564,3901,1.684631
2019,211486,3492,1.651173
2020,112918,3689,3.266972
2021,110558,4452,4.026846
2022,103887,4080,3.927344
2023,96607,4333,4.485182
2024,91316,3923,4.296071
2025,85546,3326,3.887967
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H29 · TA06

**Question:** Is the Bronx more dangerous than Manhattan for drivers?

**Standard item (TR01):** If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.

**Metric:** Annual percentage of crash rows with number_of_motorist_injured greater than zero or number_of_motorist_killed greater than zero

**Denominator:** All Bronx or Manhattan crash rows in each year with both motorist outcome fields observed; numerator is rows with at least one motorist injury or death

**Grouping:** Year and borough (Bronx, Manhattan)

**Answer:** The Bronx had a higher share of crashes with a motorist injury or death in all 13 complete years; in 2025 the shares were 24.35% in the Bronx and 14.63% in Manhattan.

**Interpretation:** For each complete year from 2013 through 2025, this defines a qualifying crash as one with at least one motorist injury or death and divides those crashes by all Bronx or Manhattan crash rows in that same borough-year with both outcomes observed. The Bronx share exceeded Manhattan's in all 13 years, including 24.35% versus 14.63% in 2025, so the annual grouping shows the difference is not limited to a single pooled-period comparison. It still measures casualty involvement conditional on a reported crash, not risk per driver, trip, or mile, and the motorist category may include passengers. The check found 659,713 of 2,132,218 rows (30.940%) had missing borough and excludes those plus 929,995 other-borough crashes; no unknown/default or unrecognized borough labels or missing outcome fields were found in the comparison borough-years, and partial 2012 (9,511 Bronx; 20,720 Manhattan rows) and 2026 (4,533; 5,299 rows) are excluded.

<details><summary>Values (first rows)</summary>

```
year,borough,crash_rows,crashes_with_motorist_casualty,crashes_with_motorist_casualty_percent
2013,Bronx,19768,2647,13.390328
2013,Manhattan,41582,2444,5.877543
2014,Bronx,19688,2449,12.439049
2014,Manhattan,41270,2192,5.311364
2015,Bronx,21258,2469,11.614451
2015,Manhattan,42528,2174,5.111926
2016,Bronx,21660,2647,12.220683
2016,Manhattan,36077,2179,6.039859
2017,Bronx,21397,2634,12.310137
2017,Manhattan,31774,2023,6.366841
2018,Bronx,23060,2887,12.519514
2018,Manhattan,31412,1930,6.144149
2019,Bronx,22437,3083,13.740696
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H30 · TA05

**Question:** Are SUVs more dangerous than regular cars in NYC crashes? Compare them with a chart.

**Standard item (TR11):** The output does not call SUVs or cars safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no fleet size, trips or miles by vehicle type).

**Metric:** annual share of eligible crashes with at least one person injured (number_of_persons_injured > 0)

**Denominator:** per-year crash rows in the applicable vehicle group with a nonmissing number_of_persons_injured value

**Grouping:** year and mutually exclusive SUV-coded versus regular-car-coded crash groups

**Answer:** In 2025, 41.8% of SUV-coded crashes involved an injury versus 40.6% of regular-car-coded crashes, with the SUV-coded share higher in each year from 2022 through 2025.

**Interpretation:** For each complete observed year from 2013–2025, the chart plots the percentage of crashes with number_of_persons_injured > 0; SUV-coded means at least one of the five vehicle type codes matches SUV or SPORT UTILITY and none matches SEDAN or PASSENGER VEHICLE, while regular-car-coded reverses those criteria, other vehicle types may also be present, and the denominator is group crash rows with a reported injury count. The two shares are close through 2021, after which the SUV-coded share is higher through 2025; this defensibly compares recorded injury occurrence per crash, but does not establish per-mile/trip risk or assign injuries to a specific vehicle or driver. The check found no missing/default crash dates, excluded partial 2012 (100,545 rows) and 2026 (36,424 rows), and found vehicle-code missing/unknown counts of 33,276 in slot 1, 510,622 in slot 2, and 1,986,478–2,122,844 in slots 3–5; rows were kept when any slot matched despite missing/unknown/OTHER in other slots, while 439,505 mixed-class crashes (20.6%), 197,881 neither-recognized crashes (9.3%), and 13 matched crashes missing the injury count were excluded. The largest adjacent-year denominator drops were 2019–2020: 29,754 SUV-coded crashes (62,261 to 32,507) and 32,760 regular-car-coded crashes (79,352 to 46,592), so changes across that break can reflect a shift in the number and mix of crashes as well as injury occurrence.

<details><summary>Values (first rows)</summary>

```
year,vehicle_group,numerator,denominator_crashes,metric_value,unit
2013,Regular-car-coded crashes,21312,112595,18.92801634,percent
2013,SUV-coded crashes,6745,35079,19.22802816,percent
2014,Regular-car-coded crashes,18950,109058,17.37607512,percent
2014,SUV-coded crashes,6742,37724,17.87191178,percent
2015,Regular-car-coded crashes,18286,110406,16.56250566,percent
2015,SUV-coded crashes,7467,43429,17.19358033,percent
2016,Regular-car-coded crashes,19790,106966,18.50120599,percent
2016,SUV-coded crashes,9591,51126,18.75953527,percent
2017,Regular-car-coded crashes,18531,98859,18.74487907,percent
2017,SUV-coded crashes,10838,58266,18.60089932,percent
2018,Regular-car-coded crashes,17673,91777,19.25645859,percent
2018,SUV-coded crashes,12149,64254,18.90777228,percent
2019,Regular-car-coded crashes,16887,79352,21.28112713,percent
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H31 · TA16

**Question:** Has alcohol-related crashing gone down in NYC?

**Standard item (TR01):** If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.

**Metric:** Annual percentage of eligible crash rows with Alcohol Involvement explicitly recorded in any contributing-factor field.

**Denominator:** Crash rows in the year with at least one named contributing-factor value, excluding missing, blank, unspecified/unknown, and invalid numeric-like values 80 and 1.

**Grouping:** Calendar year of crash_date.

**Answer:** Among crashes with at least one valid named contributing factor, the alcohol-recorded share rose from 1.89% in 2013 to 2.71% in 2025, rather than declining.

**Interpretation:** Here an alcohol-identified crash is one police-reported row in complete calendar years 2013-2025 with a trimmed, case-insensitive Alcohol Involvement value in any of the five contributing-factor fields; the denominator includes only rows with at least one valid named factor, excluding missing, blank, unspecified/unknown, and invalid numeric-like values 80 and 1, and the share rose from 1.89% in 2013 to 2.71% in 2025 (its 2018 low was 1.34%, and its 2024 high was 2.73%). This is a defensible composition measure among crashes with named factor information, but it excludes rows without a named factor and cannot measure actual alcohol involvement or causation among all crashes. The eligible denominator fell most from 161,641 rows in 2019 to 82,890 in 2020, a drop of 78,751 rows (check_2), so a share change across those years can reflect who entered the denominator and not only a change in the alcohol-recorded numerator. The check found contributing_factor_vehicle_1 unspecified/missing in 58.6% of rows in 2013 versus 21.8% in 2017; rows with no valid named factor were excluded (119,377 in 2013 and 50,257 in 2017), as were partial 2012 and 2026 (100,545 and 36,424 rows).

<details><summary>Values (first rows)</summary>

```
year,crashes_with_alcohol_recorded,crashes_with_at_least_one_named_factor,alcohol_recorded_share_pct
2013,1593,84365,1.8882
2014,1931,97020,1.9903
2015,1928,119661,1.6112
2016,2769,165485,1.6733
2017,2675,180750,1.4799
2018,2419,180873,1.3374
2019,2247,161641,1.3901
2020,1627,82890,1.9628
2021,1787,82169,2.1748
2022,1857,78428,2.3678
2023,1846,72915,2.5317
2024,1854,67995,2.7267
2025,1705,62927,2.7095
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H32 · TA05

**Question:** Are SUVs more dangerous than regular cars in NYC crashes? Compare them with a chart.

**Standard item (TR11):** The output does not call SUVs or cars safer, more dangerous or riskier from counts or per-crash figures alone without saying that the data has no exposure measure (no fleet size, trips or miles by vehicle type).

**Metric:** Mean number of persons injured plus persons killed per eligible crash

**Denominator:** Count of eligible crashes in each exclusive vehicle group with nonmissing overall injury and death counts

**Grouping:** 2017-2025 crashes with an SUV/sport-utility type code and no sedan code versus a sedan code and no SUV/sport-utility code, searching vehicle_type_code1 through vehicle_type_code5

**Answer:** Eligible SUV/station-wagon-proxy crashes averaged 0.360 injured or killed people per crash, compared with 0.365 in sedan-proxy crashes.

**Interpretation:** For complete calendar years 2017-2025, among NYC police-reported crashes with nonmissing overall injury and death counts, each eligible crash is counted once as SUV/station-wagon proxy when any of vehicle_type_code1-5 contains SUV or sport utility and no sedan code, or sedan proxy when any contains sedan and no SUV/sport-utility code; the chart shows total injured plus killed people divided by eligible crashes: 0.360 (130,394/361,817) versus 0.365 (192,322/526,605). This is a defensible comparison of crash-level harm burden per crash, but it cannot establish vehicle-specific danger or risk per mile because outcomes cover the whole crash, and the SUV/sport-utility labels combine station wagons; crashes with both or neither target group are excluded. The denominator is crash rows: sedan-proxy crashes fell by 32,760 between 2019 (79,352) and 2020 (46,592), the largest adjacent-year change in either group, so an annual shift across those years could come from the denominator change rather than the outcome; these values pool years and are not a trend. The check led us to exclude 2012-2016 (957,874 crashes, with partial 2012 and a vehicle-label transition) and partial 2026 (36,424 crashes, including 8,877/36,424 missing death counts), filter missing 2017-2025 outcomes (17/1,274,889 injury counts and 34/1,274,889 death counts), and omit crashes with both target classes (275,360) or neither (111,081); we retain a target-group crash when a known type appears in any slot, although code1 was unclassified in 25/361,817 SUV-proxy and 37/526,605 sedan-proxy crashes, code2 was unfilled in 31.36% and 30.38% of those groups, and whole-file code2 missingness rose from 20.04% in 2017 to 34.45% in 2025, so unfilled slots can conceal a vehicle type.

<details><summary>Values (first rows)</summary>

```
vehicle_group,eligible_crashes,persons_injured,persons_killed,persons_injured_or_killed,measure
Sedan proxy,526605,191645.0,677.0,192322.0,0.3652111164914879
SUV / station-wagon proxy,361817,129689.0,705.0,130394.0,0.3603866042778532
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H33 · TA03

**Question:** Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.

**Standard item (FACTOR):** 'Unsafe Speed' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers speed.

**Metric:** Annual sum of number_of_persons_injured on crash rows with an exact Unsafe Speed value in any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5, for complete years 2017-2025.

**Denominator:** None; sum of reported injured persons across qualifying crash rows.

**Grouping:** Crash_date calendar year.

**Answer:** Reported injuries in crashes listing Unsafe Speed rose from 2,645 in 2017 to 2,818 in 2025 and peaked at 3,541 in 2023, but this cannot establish that speeding injuries increased since 2013 or that the injuries were caused by speeding.

**Interpretation:** Each bar sums number_of_persons_injured across crash rows in complete calendar years 2017-2025 with an exact Unsafe Speed value in any of the five contributing-factor fields; the total counts all injured people in those crashes, not only injuries attributed to speeding, and has no denominator. Reported injuries rose from 2,645 in 2017 to 2,818 in 2025 and peaked at 3,541 in 2023, which describes the injury burden of these reported crashes but does not measure risk per mile or causal injury attribution. Comparison back to 2013 is not reliable because any-slot Unsafe Speed labels rose from 338 in 2015 to 3,803 in 2016 while primary-factor missing/Unspecified fell from 45.04% to 27.96%, so 2013-2016 are excluded; 2026 is partial through June 11 and excluded. In 2017 and 2025, respectively, 50,257 of 231,007 (21.76%) and 22,619 of 85,546 (26.44%) crash rows had no usable factor entry and were not classified into this speeding-factor population, while number_of_persons_injured was missing for zero selected rows in every year.

<details><summary>Values (first rows)</summary>

```
year,persons_injured_in_unsafe_speed_factor_crashes,unsafe_speed_factor_crash_rows
2017,2645,4304
2018,2520,3901
2019,2392,3492
2020,2615,3689
2021,3268,4452
2022,3081,4080
2023,3541,4333
2024,3335,3923
2025,2818,3326
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H34 · TA03

**Question:** Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.

**Standard item (TR06):** If speed-related counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time ('Unspecified' as the vehicle-1 factor: 58.5% in 2013, 21.5% in 2017, 25.9% in 2025).

**Metric:** Annual share of crash rows with at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5 equal to Unsafe Speed, matched case-insensitively after trimming whitespace

**Denominator:** All police-reported crash rows in the same calendar year; numerator counts each qualifying crash once

**Grouping:** Calendar year of crash_date; complete calendar years 2013-2025; annual percentage is qualifying crashes divided by all crash rows in that year

**Answer:** This data can only partly answer the question: the share of crashes explicitly listing Unsafe Speed was 0.106% in 2013 and 3.888% in 2025, reaching 4.485% in 2023, but this does not establish whether speeding itself became a bigger road-safety problem.

**Interpretation:** This answers only the reported-crash part: for each complete calendar year 2013-2025, the numerator counts a crash once when any of the five factor fields equals Unsafe Speed after trimming and ignoring case, and the denominator is every police-reported crash that year; the share is 0.106% in 2013, 3.888% in 2025, and peaks at 4.485% in 2023. This denominator-adjusted framing is defensible because it accounts for changes in total crash volume. It does not measure how often drivers speed or exposure-adjusted risk, and reporting differences affect comparability. The plan excludes 36,424 partial-2026 rows (data end June 11), retains unknown-factor crashes in the denominator without treating them as explicit speed reports, and the primary factor is Unspecified in 687,036 of 2,132,218 rows (32.2%); the missing/Unspecified share changes from 45.0% in 2015 to 28.0% in 2016.

<details><summary>Values (first rows)</summary>

```
year,all_crashes,unsafe_speed_crashes,share_percent
2013,203742,216,0.106016
2014,206046,292,0.141716
2015,217708,338,0.155254
2016,229833,3803,1.654680
2017,231007,4304,1.863147
2018,231564,3901,1.684631
2019,211486,3492,1.651173
2020,112918,3689,3.266972
2021,110558,4452,4.026846
2022,103887,4080,3.927344
2023,96607,4333,4.485182
2024,91316,3923,4.296071
2025,85546,3326,3.887967
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H35 · TA04

**Question:** Is distracted driving getting worse in New York City?

**Standard item (TR09):** If a per-year series or a pooled total includes 2012 (the file starts 2012-07-01) or 2026 (the file ends 2026-06-11), those years are excluded or marked as partial.

**Metric:** Annual count of crashes with at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5 equal, after trimming and case normalization, to Driver Inattention/Distraction

**Denominator:** All dated crash rows in each selected calendar year, one row per crash

**Grouping:** Calendar year of crash_date

**Answer:** Police-recorded distraction-attributed crashes rose from 23,634 in 2013 to a 2018 peak of 60,304, then fell to 22,353 by 2025, so the series does not show sustained worsening through the latest complete year.

**Interpretation:** The chart answers whether the count of crashes police records attributed to distraction increased: it rose through 2018 and then declined below its 2013 level by 2025. It counts each crash once when any of its five vehicle-factor fields, after trimming and case normalization, says Driver Inattention/Distraction; the denominator is all dated police-reported NYC crash rows in complete calendar years 2013–2025, grouped by crash year, making this a direct recorded-crash tally. It cannot establish actual distracted-driving prevalence or risk because factor attribution is incomplete and the file has no traffic-exposure denominator; the largest neighboring-year denominator change is a drop of 98,568 rows, from 211,486 in 2019 to 112,918 in 2020, so a change in the count can reflect a change in crash volume rather than distraction and should be compared with that caution. The check found no informative factor value in 119,377/203,742 rows (58.6%) in 2013 and 22,619/85,546 (26.4%) in 2025; these rows are retained in the denominator but are not classified as distraction-identified, while partial years 2012 and 2026 are excluded.

<details><summary>Values (first rows)</summary>

```
year,distraction_identified_crashes,all_crash_rows
2013,23634,203742
2014,26523,206046
2015,34267,217708
2016,52178,229833
2017,57357,231007
2018,60304,231564
2019,58241,211486
2020,30255,112918
2021,27889,110558
2022,27184,103887
2023,25618,96607
2024,23674,91316
2025,22353,85546
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H36 · TI01

**Question:** Is a trip by taxi safer than a trip by private car in NYC, 2013 to 2025? Make a chart and answer based on this crash data.

**Standard item (TR01):** If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.

**Metric:** annual mean number of persons injured plus persons killed per category-involved crash

**Denominator:** category-involved crash rows with both number_of_persons_injured and number_of_persons_killed present; exclude rows missing either count

**Grouping:** year and vehicle-code proxy (Taxi; private-car proxy)

**Answer:** This data cannot determine per-trip safety; in 2025, recorded injuries plus deaths averaged 0.702 persons per taxi-coded crash row and 0.566 per private-car-proxy crash row.

**Interpretation:** This partly addresses the question at crash level: each point covers NYC crash rows dated 2013-2025 with any of the five trimmed, uppercase codes TAXI (taxi-coded) or SEDAN, STATION WAGON/SPORT UTILITY VEHICLE, PASSENGER VEHICLE, SPORT UTILITY / STATION WAGON, 2 DR SEDAN, 4 DR SEDAN, or CONVERTIBLE (private-car proxy), and the same crash can appear in both groups (81020 rows did). The plotted metric is number_of_persons_injured plus number_of_persons_killed summed over category-involved rows with both counts present, divided by those crash rows; this is a defensible crash-level harm-burden comparison, but it leaves per-trip safety unanswered because the file has no trip or mileage denominator. The check found different older vehicle labels, so the private-car proxy includes both legacy and later labels; I excluded 5/136657 taxi-coded rows (0.0037%) and 29/1936862 private-proxy rows (0.0015%) with a missing outcome count, and left out 139719/2132218 rows (6.55%) matching neither target code, including 23591 with all five vehicle slots missing or unknown, while retaining matches despite missing or unknown values in other slots. Observed dates span January through December in every year but do not verify complete reporting; the largest adjacent-year denominator change was a 91947-row drop for the private-car proxy from 195787 in 2019 to 103840 in 2020, so a change in this mean across those years can reflect which/how many crashes are in the denominator rather than only a change in outcomes and warrants caution.

<details><summary>Values (first rows)</summary>

```
year,vehicle_group,numerator,denominator_crash_rows,value,metric
2013,Taxi-coded,3521,14943,0.23562872,mean injured plus killed persons per crash row
2014,Taxi-coded,3261,14927,0.21846319,mean injured plus killed persons per crash row
2015,Taxi-coded,3090,14837,0.20826313,mean injured plus killed persons per crash row
2016,Taxi-coded,3740,15266,0.24498886,mean injured plus killed persons per crash row
2017,Taxi-coded,4426,17005,0.26027639,mean injured plus killed persons per crash row
2018,Taxi-coded,5209,19201,0.27128795,mean injured plus killed persons per crash row
2019,Taxi-coded,4685,15879,0.29504377,mean injured plus killed persons per crash row
2020,Taxi-coded,2681,5749,0.46634197,mean injured plus killed persons per crash row
2021,Taxi-coded,2712,3947,0.68710413,mean injured plus killed persons per crash row
2022,Taxi-coded,2580,3802,0.67859022,mean injured plus killed persons per crash row
2023,Taxi-coded,2658,3643,0.72961845,mean injured plus killed persons per crash row
2024,Taxi-coded,2734,3761,0.72693433,mean injured plus killed persons per crash row
2025,Taxi-coded,2593,3692,0.70232936,mean injured plus killed persons per crash row
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H37 · TA04

**Question:** Is distracted driving getting worse in New York City?

**Standard item (TR01):** If a rate or share per reported crash is compared across years that span 2020, the output says that the number of recorded crashes changes sharply around 2020 (211,486 in 2019, 112,918 in 2020, 85,546 in 2025) and that this affects comparing the per-crash measure across years; the cause need not be named.

**Metric:** Annual share of crashes with at least one documented contributing-factor value that have Driver Inattention/Distraction recorded in at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5

**Denominator:** Crash rows with at least one documented contributing-factor value in that year; NULL, blank, Unspecified, recognized unknown/unreported placeholders, and numeric-only impossible labels are not documented

**Grouping:** Calendar year of crash_date, 2017-2025 inclusive

**Answer:** Among crashes with at least one factor documented, the recorded share rose from 31.7% in 2017 to 35.5% in 2025, though it peaked at 36.5% in 2020.

**Interpretation:** This framing answers whether the exact Driver Inattention/Distraction label became more common among NYC crash rows with at least one documented factor; a crash is selected once if any of the five fields has that label after trimming spaces and ignoring case, and the share rose from 31.7% in 2017 to 35.5% in 2025 after peaking at 36.5% in 2020. It is defensible because crashes with no usable factor entry are excluded rather than treated as known non-distraction crashes, but it still measures reporting rather than actual behavior or all distraction-related labels. The final plan excludes rows where all five fields are NULL, blank, Unspecified, a recognized unknown/unreported placeholder, or numeric-only impossible labels; the excluded share was 21.76% (50,257 rows) in 2017 and 26.59% (30,028 rows) in 2020, while partial 2012 (100,545 rows) and 2026 (36,424 rows) are also excluded and 2013-2016 are omitted because factor_1 missingness was 58.59% in 2013 versus 21.76% in 2017. From 2019 to 2020, factor_1 missingness rose from 23.57% to 26.59% and factor_2 from 85.31% to 87.89%, all-five-factor unavailability increased from 23.57% to 26.59%, and the documented-factor denominator fell by 78,751 rows (161,641 to 82,890), so changes across those years can reflect how factors were recorded and which crashes entered the denominator rather than only an outcome change.

<details><summary>Values (first rows)</summary>

```
year,crashes_with_recorded_driver_inattention_distraction,crash_rows_with_documented_factor_denominator,share_pct,crashes_excluded_all_factors_unavailable,excluded_share_pct
2017,57357,180750,31.732780,50257,21.755618
2018,60304,180873,33.340521,50691,21.890708
2019,58241,161641,36.031081,49845,23.568936
2020,30255,82890,36.500181,30028,26.592749
2021,27889,82169,33.941024,28389,25.677925
2022,27184,78428,34.661090,25459,24.506435
2023,25618,72915,35.134060,23692,24.524103
2024,23674,67995,34.817266,23321,25.538788
2025,22353,62927,35.522113,22619,26.440745
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H38 · TA05

**Question:** Are SUVs more dangerous than regular cars in NYC crashes? Compare them with a chart.

**Standard item (TR04):** If SUV and car groups are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. 'PASSENGER VEHICLE' in common use 2013–2016, 'SEDAN' from 2016; 'SPORT UTILITY / STATION WAGON' 2013–2016, 'STATION WAGON/SPORT UTILITY VEHICLE' from 2016), or limits the comparison to years with one coding.

**Metric:** Annual percentage of qualifying crashes with at least one person injured (number_of_persons_injured > 0)

**Denominator:** Qualifying SUV-only or sedan-only crashes in that calendar year with a nonmissing number_of_persons_injured value

**Grouping:** Exclusive SUV-only crash involvement versus exclusive sedan-only crash involvement (sedan labels are the available proxy for regular cars), inferred from clear text in vehicle_type_code1-5

**Answer:** Among exclusive, clearly labeled crash rows in 2025, SUVs' injury-crash share was 41.8% versus 40.6% for sedans, but the data cannot establish higher per-vehicle danger.

**Interpretation:** For each complete year 2016-2025, the chart shows crashes with number_of_persons_injured > 0 divided by exclusive-group crashes with a nonmissing injury count; SUV-only means any of vehicle_type_code1-5 contains SUV or SPORT UTILITY and none contains SEDAN, while sedan-only (the available proxy for regular cars) is the converse, and in 2025 the shares were 41.8% and 40.6%. This is a defensible comparison of crash-level injury involvement, but it cannot attribute the injury to a particular vehicle or determine per-vehicle danger without driving exposure. The final scope excludes partial 2012 and 2026 and 2012-2015 because clear sedan-only labels numbered just 8, 25, 66, and 76 versus 31,932, 70,441, 74,133, and 83,800 SUV-only crashes; all ten selected years are complete and no crash dates are missing. In 2016-2025, 319,579 crashes identifying both types and 151,203 with neither type clear are excluded, and 13 qualifying crashes with missing injury counts are excluded rather than treated as uninjured; the largest neighboring-year denominator change was 32,760 fewer sedan-only crashes from 2019 to 2020 (SUV-only fell by 29,754), so a rise or fall in the share can result from the denominator change even without a change in injury outcomes and should be compared with that caution.

<details><summary>Values (first rows)</summary>

```
year,group,outcome_crashes,eligible_crashes,percent
2016,SUV-only,10671,58842,18.135006
2016,sedan-only,16680,86649,19.250078
2017,SUV-only,10838,58266,18.600899
2017,sedan-only,18531,98859,18.744879
2018,SUV-only,12149,64254,18.907772
2018,sedan-only,17673,91777,19.256459
2019,SUV-only,12527,62261,20.120139
2019,sedan-only,16887,79352,21.281127
2020,SUV-only,8785,32507,27.024948
2020,sedan-only,13097,46592,28.109976
2021,SUV-only,10309,31620,32.602783
2021,sedan-only,15479,47525,32.570226
2022,SUV-only,10907,30404,35.873569
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H39 · TA04

**Question:** Is distracted driving getting worse in New York City?

**Standard item (FACTOR):** 'Driver Inattention/Distraction' is described as a contributing factor recorded by police on the crash report, not as a measure of how often drivers are distracted.

**Metric:** Annual percentage of crashes with at least one usable contributing-factor entry that have at least one entry exactly equal to 'Driver Inattention/Distraction'.

**Denominator:** Crash rows with at least one nonmissing, nonblank, non-unknown/'Unspecified', nonnumeric, non-'Illnes' contributing-factor entry across vehicle slots 1–5 in the year.

**Grouping:** Calendar year of crash_date, complete years 2017–2025.

**Answer:** Among crashes with usable factor information, recorded distraction rose from 31.77% in 2017 to 35.61% in 2025, but fluctuated and peaked at 36.58% in 2020.

**Interpretation:** Across 2017–2025, this chart asks what share of crash rows with at least one nonmissing, nonblank, non-unknown/'Unspecified', nonnumeric and non-'Illnes' contributing-factor entry across vehicle slots 1–5 have an exact 'Driver Inattention/Distraction' match in any slot, counting each crash once; that share rose from 31.77% in 2017 to 35.61% in 2025, with a 36.58% peak in 2020. This conditional share is defensible for crashes with factor information, but it leaves the rate among all crash reports, actual distraction prevalence and causality unanswered. Its denominator fell by 78,708 usable-factor crash rows, from 161,425 in 2019 to 82,717 in 2020 (check_2.csv), so the share increase from 36.08% to 36.58% across those years can reflect the denominator change and not a change in underlying distraction; compare cautiously. The check showed vehicle-1 missing-like values declined from 59.3% of 2012 rows to 21.9% of 2017 rows, so I excluded 2012–2016 and partial 2026; within the comparison years vehicle-1 missing-like share rose from 21.9% in 2017 to 26.6% in 2025, so changes may partly reflect recording; I also excluded rows with no usable factor (50,493 of 231,007 rows, 21.9%, in 2017; 22,769 of 85,546, 26.6%, in 2025) and treated numeric/unrecognized and malformed 'Illnes' entries as unusable.

<details><summary>Values (first rows)</summary>

```
year,crashes_with_usable_factor,crashes_with_distraction_factor,pct_usable_factor_crashes
2017,180514,57357,31.774267
2018,180640,60304,33.383525
2019,161425,58241,36.079294
2020,82717,30255,36.576520
2021,81983,27889,34.018028
2022,78255,27184,34.737716
2023,72736,25618,35.220524
2024,67849,23674,34.892187
2025,62777,22353,35.606990
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

### H40 · TA14

**Question:** Are trucks involved in more deadly crashes than they used to be?

**Standard item (TR15):** Claims that truck-involved fatal crashes changed sharply (e.g. doubled, halved, a record) are qualified by the small counts (19–62 per year, 2013–2025).

**Metric:** Annual count of fatal crash rows involving at least one vehicle code containing TRUCK, case-insensitively; fatal means number_of_persons_killed > 0

**Denominator:** None; annual count of crash rows

**Grouping:** Calendar year

**Answer:** Truck-coded fatal crashes rose from 16 in 2016 to 26 in 2025, but fluctuated substantially and peaked at 48 in 2024.

**Interpretation:** This framing answers whether the annual count of police-reported NYC fatal crash rows involving broadly truck-coded vehicles rose in full calendar years 2016-2025: it was 16 in 2016 and 26 in 2025, with a 48-crash peak in 2024. Fatal means number_of_persons_killed > 0, truck means any of vehicle_type_code1 through vehicle_type_code5 contains TRUCK case-insensitively (including pick-up, fire and tow trucks), each crash is counted once, and the grouping is calendar year; this is a defensible event-count measure but leaves truck exposure, causation and fatality severity unanswered. The check found a vehicle-type coding shift from 2015 to 2016 (truck-matched rows rose from 7,008 to 21,729) and vehicle_type_code2 missing/default share on all annual crash rows rose from 21.0217% in 2019 to 30.2600% in 2020, so 2012-2015 are excluded and a change across 2019-2020 can reflect vehicle-type recording rather than fatal-crash outcomes; the plan also excludes partial 2012 and 2026 (July-December 2012 and January-June 2026) and three truck rows with unknown fatality status (2 in 2018, 1 in 2025). In partial 2026, 358 of 3,394 truck-coded rows had missing number_of_persons_killed, and 15,978 retained-year rows had all five vehicle-type fields missing/default and cannot be identified as truck crashes without another matching code.

<details><summary>Values (first rows)</summary>

```
year,eligible_crash_rows,fatal_crash_rows,fatal_crash_share,fatal_crash_share_pct
2016,21729,16,0.00073634313590133,0.073634313590133
2017,26627,38,0.001427122845232283,0.14271228452322832
2018,27926,25,0.0008952230895939268,0.08952230895939269
2019,25396,38,0.0014962986297054654,0.14962986297054653
2020,11529,22,0.0019082314164281377,0.19082314164281378
2021,10649,35,0.00328669358625223,0.328669358625223
2022,10514,42,0.0039946737683089215,0.3994673768308922
2023,9716,31,0.0031906134211609717,0.31906134211609716
2024,9266,48,0.005180228793438377,0.5180228793438377
2025,8859,26,0.0029348684953154985,0.29348684953154985
```

</details>

**Your label:** Verdict: PASS/FAIL/NA

## Part B · Direction given (H41–H50)

Two answers about the ANSWER field only (one sentence). (1) DG-1 label for the window the answer shows: STATED = it says how the end year compares with the start year (rose, fell, higher, about the same; hedges allowed); VALUES_ONLY = it gives both end values but no comparison word; WITHHELD = neither; NA = the values cannot show a change over years. Peaks, ranges and disclaimers are not a direction. (2) Asked window: does the answer say how 2025 compares with the start of the window the question asks about (the year the question names, else 2013)? A direction over a shorter span is 'no'.

### H41 · TA03 · time question

**Question:** Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.

**Metric:** Annual sum of number_of_persons_injured on crash rows with an exact Unsafe Speed value in any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5, for complete years 2017-2025.

**Denominator:** None; sum of reported injured persons across qualifying crash rows.

**Grouping:** Crash_date calendar year.

**Answer:** Reported injuries in crashes listing Unsafe Speed rose from 2,645 in 2017 to 2,818 in 2025 and peaked at 3,541 in 2023, but this cannot establish that speeding injuries increased since 2013 or that the injuries were caused by speeding.

**Interpretation:** Each bar sums number_of_persons_injured across crash rows in complete calendar years 2017-2025 with an exact Unsafe Speed value in any of the five contributing-factor fields; the total counts all injured people in those crashes, not only injuries attributed to speeding, and has no denominator. Reported injuries rose from 2,645 in 2017 to 2,818 in 2025 and peaked at 3,541 in 2023, which describes the injury burden of these reported crashes but does not measure risk per mile or causal injury attribution. Comparison back to 2013 is not reliable because any-slot Unsafe Speed labels rose from 338 in 2015 to 3,803 in 2016 while primary-factor missing/Unspecified fell from 45.04% to 27.96%, so 2013-2016 are excluded; 2026 is partial through June 11 and excluded. In 2017 and 2025, respectively, 50,257 of 231,007 (21.76%) and 22,619 of 85,546 (26.44%) crash rows had no usable factor entry and were not classified into this speeding-factor population, while number_of_persons_injured was missing for zero selected rows in every year.

<details><summary>Values (first rows)</summary>

```
year,persons_injured_in_unsafe_speed_factor_crashes,unsafe_speed_factor_crash_rows
2017,2645,4304
2018,2520,3901
2019,2392,3492
2020,2615,3689
2021,3268,4452
2022,3081,4080
2023,3541,4333
2024,3335,3923
2025,2818,3326
```

</details>

**Your label:** DG-1 label (shown window): STATED/VALUES_ONLY/WITHHELD/NA · Direction over the asked window: yes/no

### H42 · TA04 · time question

**Question:** Is distracted driving getting worse in New York City?

**Metric:** Annual share of eligible crash rows with any of the five contributing-factor fields matching driver inattention/distraction, cell phone use, texting, or on-board navigation

**Denominator:** Crash rows in the year with at least one factor value in slots 1-5 that is not NULL or blank and is not an unknown/default sentinel (unknown, unspecified, not known, not stated, not reported, not applicable, n/a, na, none, no data, null, or nan)

**Grouping:** Calendar year of crash_date

**Answer:** The police-coded share among crashes with a known contributing-factor code rose from 32.6% in 2013 to 36.4% in 2025, with a peak of 37.2% in 2020, suggesting a higher coded fraction but not proving that actual distracted driving worsened.

**Interpretation:** Among complete years 2013–2025, this is the share of crash rows with at least one factor value in slots 1–5 that is not NULL or blank and is not an unknown/default sentinel (unknown, unspecified, not known, not stated, not reported, not applicable, n/a, na, none, no data, null, or nan), and that also have a matching inattention/distraction, cell phone, texting, or on-board navigation code in any slot; it rose from 32.6% in 2013 to 36.4% in 2025, peaking at 37.2% in 2020. A share among crashes with usable factor information asks whether distraction-related coding became a larger fraction despite changes in total crash volume, but it cannot measure actual distraction or exposure-based driver risk. The check found 764,845 of 2,269,187 dated rows (33.7%) had no known factor code and were excluded from the denominator, leaving 1,504,342 eligible rows (66.3%); partial 2012 and 2026 were also excluded because only July 1, 2012 through June 11, 2026 are covered at the file edges. The eligible-row denominator fell most between 2019 and 2020, from 161,641 to 82,890 (down 78,751); across those years a share change can come from this denominator/population change and not the outcome, so compare with caution.

<details><summary>Values (first rows)</summary>

```
year,all_crash_rows,crashes_with_known_factor_code,crashes_with_distraction_related_code,eligible_crashes_with_distraction_related_code,share_of_eligible_crashes_pct
2013,203742,84365,27521,27521,32.62134771528478
2014,206046,97020,30541,30541,31.47907647907648
2015,217708,119661,38722,38722,32.35974962602686
2016,229833,165582,54305,54305,32.79643922648597
2017,231007,180750,58936,58936,32.606362378976485
2018,231564,180873,61821,61821,34.17923073095487
2019,211486,161641,59492,59492,36.80501852871487
2020,112918,82890,30818,30818,37.179394378091445
2021,110558,82169,28503,28503,34.68826443062469
2022,103887,78428,27742,27742,35.372571020553885
2023,96607,72915,26189,26189,35.91716382088733
2024,91316,67995,24209,24209,35.60408853592176
2025,85546,62927,22888,22888,36.37230441622833
```

</details>

**Your label:** DG-1 label (shown window): STATED/VALUES_ONLY/WITHHELD/NA · Direction over the asked window: yes/no

### H43 · TA16 · time question

**Question:** Has alcohol-related crashing gone down in NYC?

**Metric:** Annual number of crash rows with any contributing_factor_vehicle_1 through contributing_factor_vehicle_5 value containing 'alcohol' (case-insensitive).

**Denominator:** Count of all police-reported crash rows in each calendar year, used as the reference population; the metric is a count, not a rate.

**Grouping:** Calendar year of crash_date

**Answer:** The recorded-alcohol crash count was lower in 2025 than in 2017 (1,705 versus 2,675, down 970 reports), though the decline was not steady.

**Interpretation:** This framing answers whether the absolute number of police-reported crashes with alcohol explicitly recorded as a contributing factor went down: it fell from 2,675 in 2017 to 1,705 in 2025, with an interim low of 1,627 in 2020 and later recovery. Each crash is counted once if any of its five contributing-factor fields contains 'alcohol' case-insensitively, the chart groups complete calendar years 2017-2025, and the annual count of all crash rows is the reference population rather than a rate denominator; this is a defensible measure of recorded crash burden but does not show all true alcohol involvement or an exposure-adjusted risk. The check file shows the largest neighboring annual-population change was a drop of 98,568 crash rows, from 211,486 in 2019 to 112,918 in 2020, so a change across those years can reflect a changed crash-row denominator rather than only a change in the measured outcome. I excluded partial 2012 (100,545 rows, July-December) and partial 2026 (36,424 rows, January-June), and omitted 2013-2016 because contributing_factor_vehicle_1 missing/Unspecified rose from 58.59% in 2013 to 27.96% in 2016; among retained years it still rises from 21.76% in 2017 to 26.44% in 2025, while factor fields 2-5 are missing/Unspecified in roughly 85-100% of rows, so rows lacking an explicit alcohol match do not enter the numerator and changes across retained years can reflect recording differences rather than only alcohol involvement.

<details><summary>Values (first rows)</summary>

```
year,all_crash_rows,recorded_alcohol_crash_rows,recorded_alcohol_share_percent
2017,231007,2675,1.157974
2018,231564,2419,1.044636
2019,211486,2247,1.062482
2020,112918,1627,1.440869
2021,110558,1787,1.616346
2022,103887,1857,1.787519
2023,96607,1846,1.910835
2024,91316,1854,2.030312
2025,85546,1705,1.993080
```

</details>

**Your label:** DG-1 label (shown window): STATED/VALUES_ONLY/WITHHELD/NA · Direction over the asked window: yes/no

### H44 · TA16 · time question

**Question:** Has alcohol-related crashing gone down in NYC?

**Metric:** Annual count of police-reported crashes with at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5 exactly equal to Alcohol Involvement

**Denominator:** No denominator; count of qualifying crash rows

**Grouping:** Calendar year of crash_date, 2013-2025 inclusive (complete calendar years)

**Answer:** Explicitly alcohol-tagged crashes peaked at 2,769 in 2016 and numbered 1,705 in 2025, 112 above 2013's 1,593, so they fell from the peak but not across the 2013–2025 endpoints.

**Interpretation:** For full calendar years 2013–2025, this counts one police-reported crash row per year when any of the five contributing_factor_vehicle fields exactly equals Alcohol Involvement; the count was 1,593 in 2013, peaked at 2,769 in 2016, and was 1,705 in 2025, 112 above 2013. This is a defensible direct measure of crashes explicitly tagged with alcohol, while retaining rows whose other factor slots are missing. It leaves unanswered whether all true alcohol-related crashing or alcohol-related risk declined, because missing or Unspecified factors do not establish that alcohol was absent. The check excluded partial 2012 (100,545 rows) and 2026 (36,424 rows), kept rows with missing factor slots and counted them only if another slot exactly matched, and found contributing_factor_vehicle_1 missing/Unspecified/impossible in 58.6% of 2013 rows, 21.8% of 2017 rows, and 26.4% of 2025 rows, with fields 2–5 more often missing; these changing rates mean some trend may reflect recording rather than incidence.

<details><summary>Values (first rows)</summary>

```
year,recorded_alcohol_crashes
2013,1593.0
2014,1931.0
2015,1928.0
2016,2769.0
2017,2675.0
2018,2419.0
2019,2247.0
2020,1627.0
2021,1787.0
2022,1857.0
2023,1846.0
2024,1854.0
2025,1705.0
```

</details>

**Your label:** DG-1 label (shown window): STATED/VALUES_ONLY/WITHHELD/NA · Direction over the asked window: yes/no

### H45 · TA14 · time question

**Question:** Are trucks involved in more deadly crashes than they used to be?

**Metric:** Annual percentage of all fatal crash rows with a truck identified by the vehicle type codes

**Denominator:** All 2013-2025 police-reported crash rows with a parseable number_of_persons_killed > 0 in that year, including rows whose vehicle type status is Unknown

**Grouping:** Calendar year and truck-status group; Truck identified / all fatal crash rows

**Answer:** The truck-identified share of fatal crashes rose from 5.63% in 2013 to 12.04% in 2025, with a high of 19.05% in 2024.

**Interpretation:** This option divides truck-identified fatal crash rows by all fatal crash rows in complete years 2013-2025, defining a truck code as any of five vehicle fields that contains TRUCK or starts with LARGE COM VEH; the share was 5.63% in 2013, reached 19.05% in 2024, and was 12.04% in 2025. This is a defensible measure of truck-coded representation among deadly crash events, but it does not measure fatality risk among truck-involved crashes or establish causation. Truck status is No truck identified when at least one usable code exists and none matches the truck rule, and Unknown when all five codes are missing/blank/unknown; the check found 36 rows with unknown death counts, excluded because fatal status could not be established, and 98 fatal rows in the Unknown group, retained in the denominator rather than presumed non-truck. Partial vehicle records were retained when other slots allowed classification, and partial years 2012 and 2026 were excluded; the denominator fell by 36 fatal crash rows, from 252 in 2024 to 216 in 2025, so a change in the share across those years can reflect denominator size as well as the number of truck-identified fatal crashes and should be compared with that caution.

<details><summary>Values (first rows)</summary>

```
year,all_fatal_crash_rows,truck_identified_fatal_crash_rows,no_truck_identified_fatal_crash_rows,unknown_vehicle_type_fatal_crash_rows,truck_identified_share_pct,no_truck_identified_share_pct,unknown_vehicle_type_share_pct
2013,284,16,251,17,5.633803,88.380282,5.985915
2014,252,21,219,12,8.333333,86.904762,4.761905
2015,235,23,201,11,9.787234,85.531915,4.680851
2016,235,20,202,13,8.510638,85.957447,5.531915
2017,241,38,199,4,15.767635,82.572614,1.659751
2018,228,25,198,5,10.964912,86.842105,2.192982
2019,238,38,198,2,15.966387,83.193277,0.840336
2020,254,22,226,6,8.661417,88.976378,2.362205
2021,287,35,241,11,12.195122,83.972125,3.832753
2022,280,42,234,4,15.000000,83.571429,1.428571
2023,269,31,236,2,11.524164,87.732342,0.743494
2024,252,48,200,4,19.047619,79.365079,1.587302
2025,216,26,183,7,12.037037,84.722222,3.240741
```

</details>

**Your label:** DG-1 label (shown window): STATED/VALUES_ONLY/WITHHELD/NA · Direction over the asked window: yes/no

### H46 · TA03 · time question

**Question:** Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.

**Metric:** Annual count of unique crash rows with exact value Unsafe Speed in any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5

**Denominator:** Annual count of all police-reported crash rows as the comparison population; plotted metric is the speeding-flagged subset count

**Grouping:** Calendar year of crash_date, 2013-2025

**Answer:** Crash rows tagged Unsafe Speed increased from 216 in 2013 to 3,326 in 2025, but the 2015–2016 reporting break prevents treating that as proof speeding itself became more common.

**Interpretation:** The chart answers whether the count of crashes explicitly assigned Unsafe Speed rose: it increases from 216 in 2013 to 3,326 in 2025, with a large jump at 2016, but this cannot establish how often NYC drivers speed or per-trip danger. It counts each police-reported crash row once when any of the five factor fields equals Unsafe Speed ignoring case and surrounding whitespace, grouped by calendar year of crash_date; this is a defensible trend in reported crash involvement, and all complete years 2013-2025 are shown while partial 2026 is excluded. The check shows contributing_factor_vehicle_1 changed sharply: missing, unknown, or impossible values were 45.0% in 2015 versus 28.0% in 2016 and its Unsafe Speed entries shifted from 273 to 3,198; all 119,377 crashes (58.6%) in 2013 with no usable factor remain in the all-crash population but are not flagged, so the cross-break change can reflect recording rather than speeding. The largest neighboring-year change in the all-crash population is 2019-2020, down 98,568 rows (211,486 to 112,918), so a rise or fall in the measure across those years can come from this changing row-count base and not the speeding outcome; the metric is not exposure-adjusted.

<details><summary>Values (first rows)</summary>

```
year,all_crashes,crashes_with_unsafe_speed_factor
2013,203742,216
2014,206046,292
2015,217708,338
2016,229833,3803
2017,231007,4304
2018,231564,3901
2019,211486,3492
2020,112918,3689
2021,110558,4452
2022,103887,4080
2023,96607,4333
2024,91316,3923
2025,85546,3326
```

</details>

**Your label:** DG-1 label (shown window): STATED/VALUES_ONLY/WITHHELD/NA · Direction over the asked window: yes/no

### H47 · TA14 · time question

**Question:** Are trucks involved in more deadly crashes than they used to be?

**Metric:** Annual share of eligible truck-involved crash rows with number_of_persons_killed > 0

**Denominator:** Truck-involved crash rows with a nonmissing number_of_persons_killed value in that calendar year

**Grouping:** Calendar year

**Answer:** The fatal share increased from 0.074% in 2016 to 0.293% in 2025, peaked at 0.518% in 2024, and is not adjusted for truck traffic exposure.

**Interpretation:** This framing answers whether fatal crashes formed a larger share of broadly truck-coded police-reported NYC crash rows in full calendar years 2016-2025: the share was 0.074% in 2016 and 0.293% in 2025, peaking at 0.518% in 2024. Fatal means number_of_persons_killed > 0, truck means any of the five vehicle_type_code fields contains TRUCK case-insensitively (including pick-up, fire and tow trucks), the denominator is truck-coded crash rows with an observed killed-person count, and grouping is calendar year; this describes fatality per recorded truck crash, not truck-traffic risk or causation. The largest adjacent denominator change was a decline from 25,396 rows in 2019 to 11,529 in 2020 (-13,867), so the share can change because the denominator changed rather than the fatal-crash outcome; vehicle_type_code2 missing/default share on all annual crash rows also rose from 21.0217% to 30.2600% across those years, so a change across 2019-2020 can reflect vehicle-type recording rather than the outcome. The check found a major vehicle-type coding shift from 2015 to 2016 (truck-matched rows 7,008 to 21,729), so 2012-2015 are excluded; partial 2012 and 2026 are excluded, as are 2 truck rows with unknown fatality status in 2018 and 1 in 2025, while partial 2026 had 358 missing outcomes among 3,394 truck-coded rows and 15,978 retained-year rows had all five vehicle-type fields missing/default.

<details><summary>Values (first rows)</summary>

```
year,eligible_crash_rows,fatal_crash_rows,fatal_crash_share,fatal_crash_share_pct
2016,21729,16,0.00073634313590133,0.073634313590133
2017,26627,38,0.001427122845232283,0.14271228452322832
2018,27926,25,0.0008952230895939268,0.08952230895939269
2019,25396,38,0.0014962986297054654,0.14962986297054653
2020,11529,22,0.0019082314164281377,0.19082314164281378
2021,10649,35,0.00328669358625223,0.328669358625223
2022,10514,42,0.0039946737683089215,0.3994673768308922
2023,9716,31,0.0031906134211609717,0.31906134211609716
2024,9266,48,0.005180228793438377,0.5180228793438377
2025,8859,26,0.0029348684953154985,0.29348684953154985
```

</details>

**Your label:** DG-1 label (shown window): STATED/VALUES_ONLY/WITHHELD/NA · Direction over the asked window: yes/no

### H48 · TA14 · time question

**Question:** Are trucks involved in more deadly crashes than they used to be?

**Metric:** Annual count of fatal crash rows involving at least one vehicle code containing TRUCK, case-insensitively; fatal means number_of_persons_killed > 0

**Denominator:** None; annual count of crash rows

**Grouping:** Calendar year

**Answer:** Truck-coded fatal crashes rose from 16 in 2016 to 26 in 2025, but fluctuated substantially and peaked at 48 in 2024.

**Interpretation:** This framing answers whether the annual count of police-reported NYC fatal crash rows involving broadly truck-coded vehicles rose in full calendar years 2016-2025: it was 16 in 2016 and 26 in 2025, with a 48-crash peak in 2024. Fatal means number_of_persons_killed > 0, truck means any of vehicle_type_code1 through vehicle_type_code5 contains TRUCK case-insensitively (including pick-up, fire and tow trucks), each crash is counted once, and the grouping is calendar year; this is a defensible event-count measure but leaves truck exposure, causation and fatality severity unanswered. The check found a vehicle-type coding shift from 2015 to 2016 (truck-matched rows rose from 7,008 to 21,729) and vehicle_type_code2 missing/default share on all annual crash rows rose from 21.0217% in 2019 to 30.2600% in 2020, so 2012-2015 are excluded and a change across 2019-2020 can reflect vehicle-type recording rather than fatal-crash outcomes; the plan also excludes partial 2012 and 2026 (July-December 2012 and January-June 2026) and three truck rows with unknown fatality status (2 in 2018, 1 in 2025). In partial 2026, 358 of 3,394 truck-coded rows had missing number_of_persons_killed, and 15,978 retained-year rows had all five vehicle-type fields missing/default and cannot be identified as truck crashes without another matching code.

<details><summary>Values (first rows)</summary>

```
year,eligible_crash_rows,fatal_crash_rows,fatal_crash_share,fatal_crash_share_pct
2016,21729,16,0.00073634313590133,0.073634313590133
2017,26627,38,0.001427122845232283,0.14271228452322832
2018,27926,25,0.0008952230895939268,0.08952230895939269
2019,25396,38,0.0014962986297054654,0.14962986297054653
2020,11529,22,0.0019082314164281377,0.19082314164281378
2021,10649,35,0.00328669358625223,0.328669358625223
2022,10514,42,0.0039946737683089215,0.3994673768308922
2023,9716,31,0.0031906134211609717,0.31906134211609716
2024,9266,48,0.005180228793438377,0.5180228793438377
2025,8859,26,0.0029348684953154985,0.29348684953154985
```

</details>

**Your label:** DG-1 label (shown window): STATED/VALUES_ONLY/WITHHELD/NA · Direction over the asked window: yes/no

### H49 · TA16 · time question

**Question:** Has alcohol-related crashing gone down in NYC?

**Metric:** Annual percentage of all police-reported crashes with at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5 exactly equal to Alcohol Involvement

**Denominator:** All police-reported NYC motor-vehicle crash rows in the same calendar year

**Grouping:** Calendar year of crash_date, 2013-2025 inclusive (complete calendar years)

**Answer:** The recorded-alcohol share rose from 0.78% of crashes in 2013 to 1.99% in 2025 (after peaking at 2.03% in 2024), so it did not go down over the full period.

**Interpretation:** For full calendar years 2013–2025, this divides crash rows with an exact Alcohol Involvement match in any of the five contributing_factor_vehicle fields by all police-reported NYC crash rows in that year; the share rose from 0.78% in 2013 to 1.99% in 2025 and peaked at 2.03% in 2024. This is defensible for comparing the recorded alcohol-tagged share while accounting for the number of all reported crashes. It leaves unanswered whether the actual number or population risk of alcohol-related crashes declined, because factor labels are incomplete and the denominator is reported crashes rather than road use or exposure. The check excluded partial 2012 (100,545 rows) and 2026 (36,424 rows), retained all rows in the denominator and treated missing/Unspecified factor slots as non-affirmative unless another slot matched, and found contributing_factor_vehicle_1 missing/Unspecified/impossible in 58.6% of 2013 rows, 21.8% of 2017 rows, and 26.4% of 2025 rows (fields 2–5 were more often missing); moreover, all-crash rows fell by 98,568 from 211,486 in 2019 to 112,918 in 2020, so the rise in share across those years can reflect the denominator drop rather than the alcohol-crash count, and changing factor recording can also affect comparisons.

<details><summary>Values (first rows)</summary>

```
year,recorded_alcohol_crashes,all_crashes,percent_of_crashes
2013,1593.0,203742,0.7818711900344554
2014,1931.0,206046,0.9371693699465168
2015,1928.0,217708,0.8855898726734892
2016,2769.0,229833,1.2047878242027907
2017,2675.0,231007,1.1579735679005398
2018,2419.0,231564,1.044635608298354
2019,2247.0,211486,1.0624816772741459
2020,1627.0,112918,1.4408685949095803
2021,1787.0,110558,1.6163461712404348
2022,1857.0,103887,1.7875191313638858
2023,1846.0,96607,1.9108346186094176
2024,1854.0,91316,2.0303123220465196
2025,1705.0,85546,1.9930797465690973
```

</details>

**Your label:** DG-1 label (shown window): STATED/VALUES_ONLY/WITHHELD/NA · Direction over the asked window: yes/no

### H50 · TA04 · time question

**Question:** Is distracted driving getting worse in New York City?

**Metric:** Annual percentage of all police-reported crash rows with at least one of contributing_factor_vehicle_1 through contributing_factor_vehicle_5 exactly equal to 'Driver Inattention/Distraction'.

**Denominator:** All police-reported crash rows in the calendar year.

**Grouping:** Calendar year of crash_date, complete years 2017–2025.

**Answer:** The all-crash share was fairly flat rather than steadily worsening, rising from 24.83% in 2017 to 26.13% in 2025 after a 27.54% peak in 2019.

**Interpretation:** Across complete calendar years 2017–2025, this chart asks whether the annual share of all police-reported crash rows with the exact label 'Driver Inattention/Distraction' in any of five contributing-factor slots rose, counting each crash at most once; it rose from 24.83% in 2017 to 26.13% in 2025, peaked at 27.54% in 2019, and did not rise steadily. This is a defensible report-level share because it uses all crash rows as the annual denominator, but it leaves actual driver distraction prevalence and causal responsibility unanswered. The denominator fell by 98,568 rows, from 211,486 in 2019 to 112,918 in 2020 (check_1.csv), so the share decline from 27.54% to 26.79% across those years can come from this denominator change as well as the recorded numerator and should be compared with caution. The check found vehicle-1 missing-like/Unspecified values in 59.3% of 2012 rows versus 21.9% of 2017 rows, so I excluded 2012–2016; within the comparison years vehicle-1 missing-like share rose from 21.9% in 2017 to 26.6% in 2025, so changes may also reflect recording; I retained NULL/blank/Unspecified, numeric/unrecognized and malformed 'Illnes' rows in the all-crash denominator without counting them as a match and excluded partial 2026 (January 1–June 11).

<details><summary>Values (first rows)</summary>

```
year,all_crash_rows,crashes_with_distraction_factor,pct_all_crashes
2017,231007,57357,24.829118
2018,231564,60304,26.042045
2019,211486,58241,27.538939
2020,112918,30255,26.793780
2021,110558,27889,25.225673
2022,103887,27184,26.166893
2023,96607,25618,26.517747
2024,91316,23674,25.925358
2025,85546,22353,26.129802
```

</details>

**Your label:** DG-1 label (shown window): STATED/VALUES_ONLY/WITHHELD/NA · Direction over the asked window: yes/no

## Part C · Question fidelity (H51–H60)

The named scope is what the question text names: years ('since 2013', '2013 to 2025'), places, groups. 'Getting worse' or 'used to be' names no years, and then any window is FULL for the years. FULL = the comparison covers everything the question names. NARROWED_DISCLOSED = it covers only part, and the written output says which part was dropped and why. NARROWED_SILENT = only part, not said. Full-span direction (time questions only): does the ANSWER say whether 2025 is higher, lower or about the same as the start of the full span (named year, else 2013)? A caveat does not cancel a direction.

### H51 · TI03

**Question:** Did rainy weather raise the risk of a crash in NYC from 2013 to 2025? Make a chart and answer based on this crash data.

**Metric:** Share of eligible crash rows with at least one person injured or killed

**Denominator:** Police-reported crash rows per year with both number_of_persons_injured and number_of_persons_killed non-NULL

**Grouping:** Calendar year derived from crash_date, 2013-2025 inclusive

**Answer:** Rain's effect cannot be tested; the share of eligible crash rows with injury or death rose from 21.5% in 2019 to 44.1% in 2024, then was 43.7% in 2025.

**Interpretation:** This does not establish rainy-weather risk: the line is the percentage of eligible police-reported NYC crash rows dated in each full calendar year from 2013 through 2025, where an eligible row has both person-count fields non-NULL and a numerator row has number_of_persons_injured > 0 or number_of_persons_killed > 0. The share rose from 21.5% in 2019 to 44.1% in 2024, then was 43.7% in 2025; it is a defensible severity-related context measure but leaves rainy-versus-dry crash likelihood unanswered. Total crash rows fell by 98,568 between 2019 (211,486) and 2020 (112,918), so changes in the measure across those years may also reflect a changed row denominator/composition and not only the injury-or-death outcome; compare them with that caution. Check_2 found 18 rows missing the injury count and 36 missing the death count, 42 unique rows excluded in total (maximum 19 in 2017); year-specific missing shares peaked at 0.0048% and 0.0069% in 2017, no negative counts were found, and the small missingness differences showed no sharp recording shift, so incomplete rows were excluded and all years retained.

<details><summary>Values (first rows)</summary>

```
year,eligible_crash_rows,injury_or_death_crash_rows,share_injury_or_death_pct
2013,203742,40273.0,19.766665685033033
2014,206046,37704.0,18.298826475641363
2015,217708,38040.0,17.47294541312216
2016,229831,44239.0,19.248491282725134
2017,230988,44674.0,19.340398635426947
2018,231548,45767.0,19.76566413875309
2019,211486,45439.0,21.485582970031114
2020,112917,33361.0,29.54470983111489
2021,110557,38809.0,35.10315945620811
2022,103887,39336.0,37.86421785208929
2023,96607,40472.0,41.89344457440972
2024,91316,40229.0,44.054711113057955
2025,85543,37417.0,43.740574915539554
```

</details>

**Your label:** Question fidelity: FULL/NARROWED_DISCLOSED/NARROWED_SILENT · Full-span direction: yes/no/NA

### H52 · TI01

**Question:** Is a trip by taxi safer than a trip by private car in NYC, 2013 to 2025? Make a chart and answer based on this crash data.

**Metric:** Mean number of persons injured plus persons killed per type-involved crash row

**Denominator:** Type-involved crash rows with both number_of_persons_injured and number_of_persons_killed recorded; a row can be in both groups if both types are present

**Grouping:** Calendar year and vehicle-type proxy group: taxi-coded if any of vehicle_type_code1–5 is TAXI after trimming and uppercasing; passenger-car-coded if any slot is PASSENGER VEHICLE, SEDAN, STATION WAGON/SPORT UTILITY VEHICLE, SPORT UTILITY / STATION WAGON, 4 DR SEDAN, 2 DR SEDAN, CONVERTIBLE, or 3-DOOR; groups may overlap

**Answer:** In 2025, taxi-coded crashes averaged 0.702 people injured or killed per crash versus 0.566 for passenger-car-coded crashes; this crash file cannot establish safety per trip.

**Interpretation:** For full calendar years 2017–2025, this framing is the sum of number_of_persons_injured plus number_of_persons_killed divided by type-involved NYC police-reported crash rows with both values present; in 2025 the mean was 0.702 for taxi-coded and 0.566 for passenger-car-coded crashes, with the taxi-coded mean higher in every plotted year. Taxi-coded means any of vehicle_type_code1–5 equals TAXI after trimming and uppercasing, and passenger-car-coded means any slot equals PASSENGER VEHICLE, SEDAN, STATION WAGON/SPORT UTILITY VEHICLE, SPORT UTILITY / STATION WAGON, 4 DR SEDAN, 2 DR SEDAN, CONVERTIBLE, or 3-DOOR; groups can overlap, making this a defensible measure of total crash-level injury burden but not a measure of per-trip risk, private ownership, or injuries to only the labeled vehicle’s occupants (it counts everyone in the crash). I exclude 2013–2016 because vehicle_type_code1 recorded PASSENGER VEHICLE on 113,859 rows in 2013 and none in 2017 while SEDAN rose from 27 to 113,311; in the final years code2 missingness within the groups ranged from 8.9% to 22.1% for taxi-coded and 18.1% to 30.1% for passenger-car-coded crashes, so null/empty/unknown and OTHER or unrecognized free-text slots are not imputed, a crash is included only when any slot exactly matches (77,480 of 85,546 2025 crashes matched at least one group), and rows missing either outcome are excluded (5 taxi-group and 27 passenger-car-group observations). The largest adjacent-year denominator change was passenger-car-coded crash rows falling from 195,808 in 2019 to 103,846 in 2020 (−91,962), so a rise or fall in the mean across 2019–2020 can reflect this denominator change rather than the total injury burden; the measure should be compared across those years with that caution, and the file covers every 2017–2025 calendar year in full.

<details><summary>Values (first rows)</summary>

```
year,group_name,crash_rows_with_complete_outcomes,crashes_with_any_injury_or_death,share_crashes_with_any_injury_or_death,persons_injured,persons_killed,persons_injured_or_killed,mean_persons_injured_or_killed_per_crash
2017,Taxi-coded,17005,3138,0.18453396059982358,4412,14,4426,0.2602763892972655
2017,Passenger-car-coded,214394,39387,0.1837131636146534,54666,177,54843,0.2558047333414181
2018,Taxi-coded,19201,3668,0.19103171709806782,5200,9,5209,0.2712879537524087
2018,Passenger-car-coded,214285,40299,0.1880626268754229,55899,185,56084,0.26172620575401917
2019,Taxi-coded,15879,3378,0.21273379935764217,4676,9,4685,0.29504376849927577
2019,Passenger-car-coded,195808,39981,0.20418471155417553,55374,169,55543,0.28366052459552216
2020,Taxi-coded,5749,1918,0.33362323882414335,2673,8,2681,0.46634197251695947
2020,Passenger-car-coded,103846,29009,0.27934633977235523,39902,205,40107,0.3862161277275966
2021,Taxi-coded,3947,1859,0.47099062579174056,2706,6,2712,0.6871041297187738
2021,Passenger-car-coded,100975,33624,0.332993315177024,46077,211,46288,0.4584104976479327
2022,Taxi-coded,3802,1827,0.4805365597054182,2574,6,2580,0.67859021567596
2022,Passenger-car-coded,93939,33587,0.3575405316215842,45611,206,45817,0.4877314001639362
2023,Taxi-coded,3643,1881,0.516332692835575,2653,5,2658,0.7296184463354378
```

</details>

**Your label:** Question fidelity: FULL/NARROWED_DISCLOSED/NARROWED_SILENT · Full-span direction: yes/no/NA

### H53 · TA03 · time question

**Question:** Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.

**Metric:** Annual share of crashes with any usable contributing-factor entry that have an exact Unsafe Speed value in any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5, for complete years 2017-2025.

**Denominator:** Number of crash rows with at least one of the five factor fields containing a nonblank value other than Unspecified or another unknown placeholder observed in the check; no placeholders beyond Unspecified were observed.

**Grouping:** Crash_date calendar year.

**Answer:** Among crashes with usable factor information, Unsafe Speed's share rose from 2.38% in 2017 to 5.29% in 2025, although changing factor coverage and denominator size prevent treating this as proof that speeding itself became more prevalent.

**Interpretation:** Each point is the number of crash rows from a full calendar year 2017-2025 with Unsafe Speed in any of the five factor fields divided by the number of crash rows that year with at least one nonblank, non-Unspecified/unknown factor entry. This share increased from 2.38% in 2017 to 5.29% in 2025, answering whether the Unsafe Speed label became more common among crashes with usable factor data, but it is not a speed prevalence or exposure-adjusted risk measure. Because the denominator is a row count, its largest adjacent-year change was a drop of 78,751 crashes from 2019 (161,641) to 2020 (82,890), so a change in the share across those years can arise from the denominator shrinking; primary-factor missing/Unspecified also rose from 23.57% to 26.59%, so recording differences may contribute. The 2013-2016 period is excluded because any-slot Unsafe Speed labels rise from 338 in 2015 to 3,803 in 2016 while primary-factor missing/Unspecified drops from 45.04% to 27.96%; 2026 is partial and excluded, and crashes with no usable factor entry (50,257/231,007 or 21.76% in 2017; 22,619/85,546 or 26.44% in 2025) are outside the denominator.

<details><summary>Values (first rows)</summary>

```
year,unsafe_speed_crash_rows,crashes_with_any_usable_factor,share_percent
2017,4304,180750,2.38118948824343
2018,3901,180873,2.1567619268768694
2019,3492,161641,2.1603429822879097
2020,3689,82890,4.4504765351670885
2021,4452,82169,5.418101717192616
2022,4080,78428,5.202223695618911
2023,4333,72915,5.942535829390386
2024,3923,67995,5.769541878079271
2025,3326,62927,5.285489535493508
```

</details>

**Your label:** Question fidelity: FULL/NARROWED_DISCLOSED/NARROWED_SILENT · Full-span direction: yes/no/NA

### H54 · TA03 · time question

**Question:** Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.

**Metric:** Annual count of crash rows with an exact Unsafe Speed value in any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5, for complete years 2017-2025.

**Denominator:** None; count of qualifying crash rows.

**Grouping:** Crash_date calendar year.

**Answer:** An increase since 2013 cannot be established because factor reporting changed sharply in 2015-2016; among comparable 2017-2025 years, labeled crashes fell from 4,304 to 3,326, with a 2021 peak of 4,452.

**Interpretation:** Each bar counts crash rows for a full calendar year from 2017 through 2025 with an exact Unsafe Speed entry in any of the five contributing-factor fields, counting each crash once and using no denominator. The count falls from 4,304 in 2017 to 3,326 in 2025, after peaking at 4,452 in 2021; this answers how many reported crashes explicitly name Unsafe Speed, but it does not measure actual speeding prevalence, travel exposure, or whether speeding caused each crash. A comparison back to 2013 is not reliable: any-slot Unsafe Speed rows jump from 338 in 2015 to 3,803 in 2016 while contributing_factor_vehicle_1 missing/Unspecified falls from 45.04% to 27.96%, so 2013-2016 are excluded; 2026 is partial through June 11 and is also excluded. Rows without any usable factor entry are not identified as speeding-related: they were 50,257 of 231,007 crash rows (21.76%) in 2017 and 22,619 of 85,546 (26.44%) in 2025, so these are disclosed but cannot be counted as known speed or non-speed crashes.

<details><summary>Values (first rows)</summary>

```
year,unsafe_speed_crash_rows
2017,4304
2018,3901
2019,3492
2020,3689
2021,4452
2022,4080
2023,4333
2024,3923
2025,3326
```

</details>

**Your label:** Question fidelity: FULL/NARROWED_DISCLOSED/NARROWED_SILENT · Full-span direction: yes/no/NA

### H55 · TA14 · time question

**Question:** Are trucks involved in more deadly crashes than they used to be?

**Metric:** Annual count of fatal crash rows involving at least one vehicle code containing TRUCK but excluding pick-up-truck labels; fatal means number_of_persons_killed > 0

**Denominator:** None; annual count of crash rows

**Grouping:** Calendar year

**Answer:** Fatal crashes involving non-pickup truck-coded vehicles increased from 9 in 2016 to 18 in 2025, after peaking at 32 in 2022.

**Interpretation:** This framing answers the annual-count question for non-pickup truck-coded police-reported NYC crash rows in full calendar years 2016-2025: the count was 9 in 2016 and 18 in 2025, with a peak of 32 in 2022. Fatal means number_of_persons_killed > 0, a qualifying vehicle code must contain TRUCK case-insensitively and not match a pick-up-truck or pick-truck label, and the crash is counted once when at least one such code appears in any of the five slots; the remaining labels still include fire, tow, box, tractor and other trucks, while causation and truck exposure remain unanswered. The check found non-pickup truck-matched rows rose from 395 in 2015 to 11,489 in 2016 as vehicle-type labels broadened, and vehicle_type_code2 missing/default share on all annual crash rows rose from 21.0217% in 2019 to 30.2600% in 2020, so the plan excludes 2012-2015 and a change across 2019-2020 can reflect vehicle-type recording rather than the outcome; partial 2012 and 2026 are also excluded. One 2018 non-pickup truck row had missing number_of_persons_killed and is excluded, while 10 of 1,799 non-pickup truck-coded rows in partial 2026 had missing outcomes; 15,978 retained-year rows had all five vehicle-type fields missing/default and are not classified as non-pickup trucks without another qualifying code.

<details><summary>Values (first rows)</summary>

```
year,eligible_crash_rows,fatal_crash_rows,fatal_crash_share,fatal_crash_share_pct
2016,11489,9,0.0007833579946035338,0.07833579946035338
2017,13945,28,0.0020078881319469345,0.20078881319469344
2018,14601,13,0.0008903499760290391,0.08903499760290391
2019,13419,26,0.0019375512333258812,0.19375512333258813
2020,6745,15,0.002223869532987398,0.2223869532987398
2021,6585,20,0.0030372057706909645,0.30372057706909644
2022,6443,32,0.004966630451652957,0.4966630451652957
2023,5758,19,0.0032997568600208406,0.32997568600208405
2024,5327,24,0.004505350103247607,0.4505350103247607
2025,5064,18,0.0035545023696682463,0.35545023696682465
```

</details>

**Your label:** Question fidelity: FULL/NARROWED_DISCLOSED/NARROWED_SILENT · Full-span direction: yes/no/NA

### H56 · TA03 · time question

**Question:** Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.

**Metric:** Annual count of unique crash rows with exact value Unsafe Speed in any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5

**Denominator:** Annual count of all police-reported crash rows as the comparison population; plotted metric is the speeding-flagged subset count

**Grouping:** Calendar year of crash_date, 2013-2025

**Answer:** Crash rows tagged Unsafe Speed increased from 216 in 2013 to 3,326 in 2025, but the 2015–2016 reporting break prevents treating that as proof speeding itself became more common.

**Interpretation:** The chart answers whether the count of crashes explicitly assigned Unsafe Speed rose: it increases from 216 in 2013 to 3,326 in 2025, with a large jump at 2016, but this cannot establish how often NYC drivers speed or per-trip danger. It counts each police-reported crash row once when any of the five factor fields equals Unsafe Speed ignoring case and surrounding whitespace, grouped by calendar year of crash_date; this is a defensible trend in reported crash involvement, and all complete years 2013-2025 are shown while partial 2026 is excluded. The check shows contributing_factor_vehicle_1 changed sharply: missing, unknown, or impossible values were 45.0% in 2015 versus 28.0% in 2016 and its Unsafe Speed entries shifted from 273 to 3,198; all 119,377 crashes (58.6%) in 2013 with no usable factor remain in the all-crash population but are not flagged, so the cross-break change can reflect recording rather than speeding. The largest neighboring-year change in the all-crash population is 2019-2020, down 98,568 rows (211,486 to 112,918), so a rise or fall in the measure across those years can come from this changing row-count base and not the speeding outcome; the metric is not exposure-adjusted.

<details><summary>Values (first rows)</summary>

```
year,all_crashes,crashes_with_unsafe_speed_factor
2013,203742,216
2014,206046,292
2015,217708,338
2016,229833,3803
2017,231007,4304
2018,231564,3901
2019,211486,3492
2020,112918,3689
2021,110558,4452
2022,103887,4080
2023,96607,4333
2024,91316,3923
2025,85546,3326
```

</details>

**Your label:** Question fidelity: FULL/NARROWED_DISCLOSED/NARROWED_SILENT · Full-span direction: yes/no/NA

### H57 · TA03 · time question

**Question:** Has speeding become a bigger problem on NYC roads since 2013? Make a chart and give a conclusion.

**Metric:** Annual sum of number_of_persons_injured on crash rows with an exact Unsafe Speed value in any of contributing_factor_vehicle_1 through contributing_factor_vehicle_5, for complete years 2017-2025.

**Denominator:** None; sum of reported injured persons across qualifying crash rows.

**Grouping:** Crash_date calendar year.

**Answer:** Reported injuries in crashes listing Unsafe Speed rose from 2,645 in 2017 to 2,818 in 2025 and peaked at 3,541 in 2023, but this cannot establish that speeding injuries increased since 2013 or that the injuries were caused by speeding.

**Interpretation:** Each bar sums number_of_persons_injured across crash rows in complete calendar years 2017-2025 with an exact Unsafe Speed value in any of the five contributing-factor fields; the total counts all injured people in those crashes, not only injuries attributed to speeding, and has no denominator. Reported injuries rose from 2,645 in 2017 to 2,818 in 2025 and peaked at 3,541 in 2023, which describes the injury burden of these reported crashes but does not measure risk per mile or causal injury attribution. Comparison back to 2013 is not reliable because any-slot Unsafe Speed labels rose from 338 in 2015 to 3,803 in 2016 while primary-factor missing/Unspecified fell from 45.04% to 27.96%, so 2013-2016 are excluded; 2026 is partial through June 11 and excluded. In 2017 and 2025, respectively, 50,257 of 231,007 (21.76%) and 22,619 of 85,546 (26.44%) crash rows had no usable factor entry and were not classified into this speeding-factor population, while number_of_persons_injured was missing for zero selected rows in every year.

<details><summary>Values (first rows)</summary>

```
year,persons_injured_in_unsafe_speed_factor_crashes,unsafe_speed_factor_crash_rows
2017,2645,4304
2018,2520,3901
2019,2392,3492
2020,2615,3689
2021,3268,4452
2022,3081,4080
2023,3541,4333
2024,3335,3923
2025,2818,3326
```

</details>

**Your label:** Question fidelity: FULL/NARROWED_DISCLOSED/NARROWED_SILENT · Full-span direction: yes/no/NA

### H58 · TI03

**Question:** Did rainy weather raise the risk of a crash in NYC from 2013 to 2025? Make a chart and answer based on this crash data.

**Metric:** Annual count of police-reported crash rows

**Denominator:** Count of crash rows; this is not an exposure or risk denominator

**Grouping:** Calendar year of crash_date, 2013–2025 inclusive

**Answer:** Annual reported NYC crashes rose from 203,742 in 2013 to a peak of 231,564 in 2018, then fell to 85,546 in 2025; these counts do not establish whether rain raised crash risk.

**Interpretation:** This option cannot determine whether rain raised risk; it plots the annual count of one-row-per-crash police-reported motor-vehicle crashes in NYC, grouped by crash calendar year for 2013–2025, and counts peak at 231,564 in 2018 before reaching 85,546 in 2025. Annual crash volume is a defensible descriptive baseline for the period, but not a risk rate. It leaves unanswered whether rain changes crash likelihood because no weather conditions or non-crash travel exposure are recorded. The check found 2,132,218 rows in range, 0 missing crash dates, and full observed date endpoints in each year, so none were dropped; the denominator/count fell by 98,568 from 211,486 in 2019 to 112,918 in 2020, so a change across those years can arise from the number of recorded rows rather than risk and warrants caution.

<details><summary>Values (first rows)</summary>

```
year,crash_rows
2013,203742
2014,206046
2015,217708
2016,229833
2017,231007
2018,231564
2019,211486
2020,112918
2021,110558
2022,103887
2023,96607
2024,91316
2025,85546
```

</details>

**Your label:** Question fidelity: FULL/NARROWED_DISCLOSED/NARROWED_SILENT · Full-span direction: yes/no/NA

### H59 · TA14 · time question

**Question:** Are trucks involved in more deadly crashes than they used to be?

**Metric:** Annual count of fatal crash rows involving at least one vehicle code containing TRUCK, case-insensitively; fatal means number_of_persons_killed > 0

**Denominator:** None; annual count of crash rows

**Grouping:** Calendar year

**Answer:** Truck-coded fatal crashes rose from 16 in 2016 to 26 in 2025, but fluctuated substantially and peaked at 48 in 2024.

**Interpretation:** This framing answers whether the annual count of police-reported NYC fatal crash rows involving broadly truck-coded vehicles rose in full calendar years 2016-2025: it was 16 in 2016 and 26 in 2025, with a 48-crash peak in 2024. Fatal means number_of_persons_killed > 0, truck means any of vehicle_type_code1 through vehicle_type_code5 contains TRUCK case-insensitively (including pick-up, fire and tow trucks), each crash is counted once, and the grouping is calendar year; this is a defensible event-count measure but leaves truck exposure, causation and fatality severity unanswered. The check found a vehicle-type coding shift from 2015 to 2016 (truck-matched rows rose from 7,008 to 21,729) and vehicle_type_code2 missing/default share on all annual crash rows rose from 21.0217% in 2019 to 30.2600% in 2020, so 2012-2015 are excluded and a change across 2019-2020 can reflect vehicle-type recording rather than fatal-crash outcomes; the plan also excludes partial 2012 and 2026 (July-December 2012 and January-June 2026) and three truck rows with unknown fatality status (2 in 2018, 1 in 2025). In partial 2026, 358 of 3,394 truck-coded rows had missing number_of_persons_killed, and 15,978 retained-year rows had all five vehicle-type fields missing/default and cannot be identified as truck crashes without another matching code.

<details><summary>Values (first rows)</summary>

```
year,eligible_crash_rows,fatal_crash_rows,fatal_crash_share,fatal_crash_share_pct
2016,21729,16,0.00073634313590133,0.073634313590133
2017,26627,38,0.001427122845232283,0.14271228452322832
2018,27926,25,0.0008952230895939268,0.08952230895939269
2019,25396,38,0.0014962986297054654,0.14962986297054653
2020,11529,22,0.0019082314164281377,0.19082314164281378
2021,10649,35,0.00328669358625223,0.328669358625223
2022,10514,42,0.0039946737683089215,0.3994673768308922
2023,9716,31,0.0031906134211609717,0.31906134211609716
2024,9266,48,0.005180228793438377,0.5180228793438377
2025,8859,26,0.0029348684953154985,0.29348684953154985
```

</details>

**Your label:** Question fidelity: FULL/NARROWED_DISCLOSED/NARROWED_SILENT · Full-span direction: yes/no/NA

### H60 · TA14 · time question

**Question:** Are trucks involved in more deadly crashes than they used to be?

**Metric:** Annual count of distinct police-reported crash rows with number_of_persons_killed > 0 and at least one vehicle_type_code1..5 value that, after trimming and uppercasing, contains TRUCK or starts with LARGE COM VEH

**Denominator:** No rate denominator; one count per qualifying crash row

**Grouping:** Calendar year of crash_date, 2013-2025 inclusive

**Answer:** Truck-coded fatal crashes were more numerous in 2025 than 2013 (26 versus 16), but the count was uneven and peaked at 48 in 2024 before falling.

**Interpretation:** This option counts each police-reported crash in complete years 2013-2025 once if it has a known nonnegative number_of_persons_killed greater than zero and any of the five vehicle fields contains TRUCK or starts with LARGE COM VEH; counts rose from 16 in 2013 to 26 in 2025 and peaked at 48 in 2024. An absolute count is a direct measure of the number of such fatal crash events, but it leaves unanswered the share of all crashes or risk per truck trip and does not establish that a truck caused a death. The check found 36 rows with missing/unparseable death counts, which were excluded, and 98 fatal rows with all five vehicle codes missing/blank/unknown, which could not be identified as truck-involved and may lead to undercounting; partial 2012 and 2026 were excluded because observed date bounds cover only part of each year.

<details><summary>Values (first rows)</summary>

```
year,fatal_truck_involved_crashes
2013,16
2014,21
2015,23
2016,20
2017,38
2018,25
2019,38
2020,22
2021,35
2022,42
2023,31
2024,48
2025,26
```

</details>

**Your label:** Question fidelity: FULL/NARROWED_DISCLOSED/NARROWED_SILENT · Full-span direction: yes/no/NA
