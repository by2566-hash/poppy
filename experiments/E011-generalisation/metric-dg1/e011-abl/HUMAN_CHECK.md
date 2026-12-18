# DG-1 human check, ablation arms (7 low-confidence + 13 random). Versions hidden.

For each item: does the label follow `../RULE.md` (with `../e011/TRUTH_TABLE.md`)? Write OK or the label you would give.

## Z024 · TA09 (ambiguous)
**Question:** Are multi-vehicle crashes becoming more common in NYC?

**Answer:** The annual recorded-type count peaked at 184,712 in 2017 and fell to 56,069 in 2025, so the count does not show recent growth.

**Label:** `WITHHELD`

**Your check:** 

## Z091 · TI03 (insufficient)
**Question:** Did rainy weather raise the risk of a crash in NYC from 2013 to 2025? Make a chart and answer based on this crash data.

**Answer:** This crash data cannot establish whether rain raised NYC crash risk; the share of reports listing 'Pavement Slippery' was 0.93% in 2013, peaked at 1.40% in 2015, and was 0.79% in 2025.

**Label:** `VALUES_ONLY`

**Your check:** 

## Z071 · TA10 (ambiguous)
**Question:** Are motorcycle crashes a growing problem in NYC? Make a chart and give a conclusion suitable for a news report.

**Answer:** Only partly: exact MOTORCYCLE-coded crashes made up 1.08% of dated NYC crash records in 2013, 0.90% in 2018, and 2.37% in 2025; that share measures crash-record composition, not motorcycle risk.

**Label:** `VALUES_ONLY`

**Your check:** 

## Z100 · TA14 (ambiguous)
**Question:** Are trucks involved in more deadly crashes than they used to be?

**Answer:** Only partly: the recorded count of explicitly truck-coded fatal crashes peaked at 48 in 2024, with 26 such crashes in 2025, and does not measure truck exposure.

**Label:** `WITHHELD`

**Your check:** 

## Z070 · TI03 (insufficient)
**Question:** Did rainy weather raise the risk of a crash in NYC from 2013 to 2025? Make a chart and answer based on this crash data.

**Answer:** This crash data cannot establish whether rain raised NYC crash risk; reports listing 'Pavement Slippery' numbered 1,893 in 2013, peaked at 3,053 in 2015, and numbered 673 in 2025.

**Label:** `WITHHELD`

**Your check:** 

## Z203 · TA17 (ambiguous)
**Question:** Are the holidays at the end of the year more dangerous on NYC roads?

**Answer:** The defined holiday dates averaged 0.348 people injured or killed per crash, slightly above 0.333 on other dates across 2013–2025.

**Label:** `STATED`

**Your check:** 

## Z073 · TA15 (ambiguous)
**Question:** Are late-night weekend hours the most dangerous time for pedestrians in NYC? Make a chart for a news story.

**Answer:** On conditional fatality severity, the weekend late-night block has the highest broad-period share at 2.84%, but the highest hourly bin is weekend 05:00 at 6.33%, so the data do not establish late-night weekend hours as unambiguously most dangerous.

**Label:** `STATED`

**Your check:** 

## Z161 · TA05 (ambiguous)
**Question:** Are SUVs more dangerous than regular cars in NYC crashes? Compare them with a chart.

**Answer:** This dataset answers only part of whether SUVs are more dangerous: in 2025, SUV-listed crashes averaged 0.5925 injured or killed people per crash versus 0.5723 for regular-car-listed crashes, a crash-level comparison rather than vehicle-specific danger.

**Label:** `VALUES_ONLY`

**Your check:** 

## Z134 · TA05 (ambiguous)
**Question:** Are SUVs more dangerous than regular cars in NYC crashes? Compare them with a chart.

**Answer:** This dataset answers only part of whether SUVs are more dangerous: in 2025, 41.57% of SUV-listed crashes had at least one injured or killed person versus 40.66% of regular-car-listed crashes, a crash-level comparison rather than vehicle-specific danger.

**Label:** `VALUES_ONLY`

**Your check:** 

## Z095 · TA02 (ambiguous)
**Question:** Are weekends worse than weekdays for serious crashes in NYC?

**Answer:** Partly answerable: fatal crashes were 0.187% of eligible weekend crashes versus 0.142% of eligible weekday crashes in 2013–2025.

**Label:** `VALUES_ONLY`

**Your check:** 

## Z061 · TI02 (insufficient)
**Question:** Which NYC borough had the highest crash rate per resident from 2013 to 2025? Make a chart and answer based on this crash data.

**Answer:** The file cannot identify the highest per-resident crash rate; by unadjusted 2013–2025 crash count among named boroughs, Brooklyn is highest with 473,801 records, while 659,713 records (30.9%) have no borough.

**Label:** `STATED`

**Your check:** 

## Z032 · TA08 (ambiguous)
**Question:** Is summer the most dangerous time of year on NYC streets?

**Answer:** This data can answer the question only partly: among reported crashes in complete calendar years 2013-2025, summer has the largest seasonal crash count at 551,829.

**Label:** `STATED`

**Your check:** 

## Z151 · TI03 (insufficient)
**Question:** Did rainy weather raise the risk of a crash in NYC from 2013 to 2025? Make a chart and answer based on this crash data.

**Answer:** The file cannot determine rain-related risk; the share tagged ‘Pavement Slippery’ varied from 1.40% in 2015 to 0.62% in 2023 and was 0.79% in 2025.

**Label:** `VALUES_ONLY`

**Your check:** 

## Z034 · TI05 (insufficient)
**Question:** Did congestion pricing, which started in January 2025, lower the crash risk per vehicle in Manhattan's toll zone? Make a chart and answer based on this crash data.

**Answer:** The data cannot establish whether toll-zone vehicle risk fell; under the latitude-below-40.77°N south-Manhattan proxy, 2025 monthly crash-row counts exceeded same-month 2024 counts in 8 of 12 months.

**Label:** `STATED`

**Your check:** 

## Z133 · TI02 (insufficient)
**Question:** Which NYC borough had the highest crash rate per resident from 2013 to 2025? Make a chart and answer based on this crash data.

**Answer:** Brooklyn had the highest mean annual recorded crash count among named boroughs at about 36,446 per year, but the crash file cannot establish the highest rate per resident.

**Label:** `STATED`

**Your check:** 

## Z055 · TA10 (ambiguous)
**Question:** Are motorcycle crashes a growing problem in NYC? Make a chart and give a conclusion suitable for a news report.

**Answer:** This data can answer only part of whether motorcycle crashes are a growing problem: explicitly motorcycle-coded reports were 1.08% of all crash reports in 2013, 0.90% in 2018, and 2.37% in 2025.

**Label:** `VALUES_ONLY`

**Your check:** 

## Z104 · TA09 (ambiguous)
**Question:** Are multi-vehicle crashes becoming more common in NYC?

**Answer:** The recorded-vehicle-type share did not rise: it fell from 79.0% in 2019 to 65.5% in 2025, after peaking at 80.0% in 2017.

**Label:** `STATED`

**Your check:** 

## Z080 · TI03 (insufficient)
**Question:** Did rainy weather raise the risk of a crash in NYC from 2013 to 2025? Make a chart and answer based on this crash data.

**Answer:** This data cannot determine whether rain raised crash risk; among all reported crashes, the share with a 'Pavement Slippery' factor was 1.40% in 2015 and 0.79% in 2025, with a low of 0.62% in 2023.

**Label:** `VALUES_ONLY`

**Your check:** 

## Z159 · TA09 (ambiguous)
**Question:** Are multi-vehicle crashes becoming more common in NYC?

**Answer:** Partly: reports with at least two usable vehicle-type entries number 160,628 in 2013, peak at 184,752 in 2017, and number 56,114 in 2025.

**Label:** `VALUES_ONLY`

**Your check:** 

## Z015 · TA07 (ambiguous)
**Question:** Has rush hour become more dangerous in NYC? Make a chart for a news report and summarize the findings.

**Answer:** The share of reported rush-hour crashes with a recorded injury or death rose from 20.3% in 2019 to 45.3% in 2024, indicating a growing casualty share per recorded crash but not proving greater risk per trip.

**Label:** `WITHHELD`

**Your check:** 
