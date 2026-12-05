# E011 generalisation: clear questions and chart-only reverse inference

20/20 generation runs completed; 27 chart options generated. 20 maximum-probability charts selected across 20 questions (exact ties retained).

Generator: frozen E010-v4 / GPT-6 Luna, one repeat per question, 50 steps. Data matches the pinned team fingerprint. Original questions and generator explanations were hidden during image-only inference. MiniLM scoring was offline, with the same model snapshot as the previous similarity experiment.

| Question | Option | Probability | Cosine similarity: analytical question | Cosine similarity: full input |
|---|---:|---:|---:|---:|
| TC01 | 1 | 1.0000 | 0.9130 | 0.7306 |
| TC02 | 1 | 0.6000 | 0.9811 | 0.7133 |
| TC03 | 1 | 1.0000 | 0.9564 | 0.7384 |
| TC04 | 1 | 0.8000 | 0.8674 | 0.7723 |
| TC05 | 1 | 1.0000 | 0.9112 | 0.8479 |
| TC06 | 1 | 1.0000 | 0.9183 | 0.8279 |
| TC07 | 1 | 0.6500 | 0.9061 | 0.8350 |
| TC08 | 1 | 1.0000 | 0.7881 | 0.7506 |
| TC09 | 1 | 1.0000 | 0.9261 | 0.8940 |
| TC10 | 1 | 0.6000 | 0.9181 | 0.8475 |
| TC11 | 1 | 1.0000 | 0.9006 | 0.9075 |
| TC12 | 1 | 1.0000 | 0.8178 | 0.8071 |
| TC13 | 1 | 1.0000 | 0.9177 | 0.8831 |
| TC14 | 1 | 1.0000 | 0.8626 | 0.8685 |
| TC15 | 1 | 0.8000 | 0.8775 | 0.8274 |
| TC16 | 1 | 1.0000 | 0.9451 | 0.8730 |
| TC17 | 1 | 0.6000 | 0.9460 | 0.8379 |
| TC18 | 1 | 1.0000 | 0.8806 | 0.8449 |
| TC19 | 1 | 1.0000 | 0.9110 | 0.7852 |
| TC20 | 1 | 0.7000 | 0.9552 | 0.6503 |

## Original and inferred questions

| Question / option | Original analytical question | Question inferred from the image |
|---|---|---|
| TC01 / 1 | For NYC police-reported crashes dated 2013 to 2025, how many crash records fall in each calendar month, pooling the same month across years? | How many NYC police-reported crash records dated 2013–2025 fall in each calendar month when all 13 years are pooled? |
| TC02 / 1 | How many NYC police-reported crashes involved at least one person killed in each year from 2013 to 2025? | How many NYC police-reported crashes involving at least one person killed were recorded in each year from 2013 through 2025? |
| TC03 / 1 | How many NYC police-reported crashes involved at least one person injured in each year from 2013 to 2025? | How many NYC police-reported crash rows had at least one person injured in each calendar year from 2013 through 2025? |
| TC04 / 1 | Among NYC police-reported crashes dated 2013 to 2025 with a nonmissing number of persons injured, how many records report zero, exactly one, exactly two, or three or more people injured? | How many NYC police-reported crash records from 2013–2025 fall into each category of persons injured per crash record? |
| TC05 / 1 | Across NYC police-reported crashes dated 2013 to 2025, what percentage of crashes involved at least one person injured for each day of the week, using all reported crashes on that weekday as the denominator? | For each weekday, what percentage of NYC police-reported crashes from 2013–2025 involved at least one person injured? |
| TC06 / 1 | How many NYC police-reported crashes with at least one cyclist injured occurred in each borough during 2013 to 2025, with records having a missing or blank borough shown as a separate Unknown group? | How many police-reported crash rows from 2013–2025 with at least one cyclist injured are shown for each borough? |
| TC07 / 1 | During 2013 to 2025, what percentage of NYC police-reported crashes in each borough involved at least one pedestrian injured, using all crashes in that borough as the denominator and showing missing or blank boroughs as Unknown? | What percentage of police-reported crashes in each borough had at least one pedestrian injured from 2013–2025? |
| TC08 / 1 | During 2013 to 2025, what percentage of NYC police-reported crashes in each borough involved at least one person killed, using all crashes in that borough as the denominator and showing missing or blank boroughs as Unknown? | What share of police-reported NYC crash rows in each borough group involved at least one person killed during 2013–2025? |
| TC09 / 1 | For each clock hour from 0 to 23, what percentage of NYC police-reported crashes with a recorded crash time involved at least one person killed during 2013 to 2025, using all crashes in that hour as the denominator? | Among NYC police-reported crashes with a recorded time from 2013–2025, what percentage had at least one recorded person killed, for each clock hour? |
| TC10 / 1 | For NYC police-reported crashes dated 2013 to 2025 pooled by calendar month, what was the mean number of persons injured per crash, using only records with a nonmissing injury count? | How does the mean number of persons injured per crash record vary by calendar month in NYC police-reported crashes from 2013 to 2025? |
| TC11 / 1 | What were the ten most frequent recorded vehicle_type_code1 values in NYC police-reported crashes during 2013 to 2025, trimming whitespace and treating NULL or blank values as Unknown, with ties ordered alphabetically? | Among NYC police-reported crash rows from 2013–2025, which ten trimmed vehicle_type_code1 values were recorded most often, and how many crash rows had each value? |
| TC12 / 1 | What percentage of NYC police-reported crashes in each year from 2013 to 2025 have vehicle_type_code1 missing as NULL or blank after trimming whitespace, using all crashes in that year as the denominator? | What share of NYC police-reported crash rows in each year from 2013 to 2025 had vehicle_type_code1 recorded as NULL or blank? |
| TC13 / 1 | Among NYC police-reported crashes dated 2013 to 2025 whose first-vehicle contributing factor is Driver Inattention/Distraction after trimming whitespace and ignoring case, how many involved at least one person injured and how many reported zero persons injured, excluding missing injury counts? | Among NYC police-reported crashes from 2013–2025 with first-vehicle factor Driver Inattention/Distraction and a recorded injury count, how many crash rows had at least one person injured versus zero injured? |
| TC14 / 1 | For each year from 2013 to 2025, what percentage of NYC police-reported crashes have the first-vehicle contributing factor equal to Unspecified after trimming whitespace and ignoring case, using all crashes in that year as the denominator? | How did the percentage of all NYC police-reported crashes whose first-vehicle factor was “Unspecified” change by year from 2013 through 2025? |
| TC15 / 1 | How many NYC police-reported crashes in each year from 2013 to 2025 list Alcohol Involvement in at least one of the five contributing-factor fields, matching after trimming whitespace and ignoring case and counting each crash only once? | How many NYC police-reported crashes listed alcohol involvement in each year from 2013 through 2025? |
| TC16 / 1 | Which ten recorded ZIP codes had the largest number of NYC police-reported crashes involving at least one person injured during 2013 to 2025, considering only nonblank ZIP codes and breaking ties by ZIP code in ascending order? | Which recorded ZIP codes had the most NYC police-reported crashes with at least one person injured from 2013–2025, by count? |
| TC17 / 1 | How many NYC police-reported crashes in each year from 2013 to 2025 have both latitude and longitude present, and how many have at least one coordinate NULL? | How many NYC police-reported crash rows per year from 2013 through 2025 had both latitude and longitude non-NULL versus at least one coordinate NULL? |
| TC18 / 1 | For NYC police-reported crashes dated 2013 to 2025, what percentage of all injured persons were pedestrians in each borough, calculated as the sum of pedestrian injuries divided by the sum of persons injured, with missing or blank boroughs shown as Unknown? | What percentage of all person injuries in NYC police-reported crashes from 2013–2025 were pedestrian injuries in each borough? |
| TC19 / 1 | For NYC police-reported crashes dated 2013 to 2025 pooled by calendar month, how many crashes involved at least one pedestrian injured or killed, counting each crash only once? | How many NYC police-reported crashes from 2013–2025 pooled involved at least one pedestrian injured or killed, grouped by calendar month? |
| TC20 / 1 | How many fatal NYC police-reported crashes dated 2013 to 2025 involved exactly one person killed, and how many involved two or more people killed? | How many NYC police-reported crashes in 2013–2025 had exactly one person killed versus two or more people killed? |

## Limits

- This is the requested chart-only condition. Titles and captions remain visible; it is not the values-only T3 test.
- The same model family generated and read the charts, in separate contexts.
- One generation repeat per question; top-probability ties create dependent rows.
- Cosine similarity is not correctness, alignment probability, or a substitute for checking metrics and denominators.
- No new grading standard or g8.3 error-rate estimate was produced. Independent SQL validated answerability, not all generated numbers.

## Summary and audit (2026-12-04)

Analytical-question cosine similarity: mean 0.9050, median 0.9121; range 0.7881 (TC08) to 0.9811 (TC02). No threshold or accuracy label is assigned.

`verify_reverse.py` verified 20 distinct OpenCode session IDs, the identical saved prompt, matching image hashes, no original questions in the inference input contract, and zero tool calls. No generation runs were repeated. The initial network-restricted attempt produced no answer and is archived separately. No packages were installed.

`question_comparison.csv` contains the original analytical question, inferred question, and both similarity scores. `similarity_summary.json` contains reproducible aggregate statistics; `reverse_context_audit.json` contains per-image session evidence.
