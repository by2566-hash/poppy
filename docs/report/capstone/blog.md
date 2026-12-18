# The crash counts were right. What could the chart actually tell us?

::: {.credit}
Bo Yu, Chloe He and Jintong Li · NYU Center for Data Science × Honda Research Institute, 99P Labs
:::

**Are buses getting into more crashes in New York City?** Our chart-making agent gave us two answers. From 2013 to 2025, the recorded count of crashes involving a bus-labelled vehicle fell from 6,585 to 3,350. Yet among crashes with a classifiable vehicle type, the share involving a bus rose from 3.27% to 3.99%.

<figure>
<div class="busplots">
<img src="figures/blog_bus_count.svg" alt="Annual bus-labelled crash counts, falling overall from 6,585 in 2013 to 3,350 in 2025.">
<img src="figures/blog_bus_share.svg" alt="Bus share among crashes with classifiable vehicle types, rising overall from 3.27% in 2013 to 3.99% in 2025.">
</div>
<figcaption>Two readings of the same bus question. Each point is one year in the NYC police records. Both series use the final agent’s saved values.</figcaption>
</figure>

Both answers have a use. A reporter covering the volume of recorded crashes might want the count. A transit analyst comparing types of vehicles might want the share. But school-bus labels first appeared in these records in 2016. Neither answer warned the reader that what counted as a bus might have changed. We cannot tell how much that affected either trend. **These charts came from our final agent.**

That omission captures the problem we studied in Project Poppy. An agent can retrieve the right rows, do the arithmetic and draw a readable chart while leaving its reader with a conclusion the data cannot support. On nine new questions, adding yearly recording checks and requiring the agent to explain what it found reduced the share of chart options with a silent error from 70% to 38%. Each option pairs one chart with the agent’s answer and interpretation. The bus question shows where those changes still fell short.

## Same counts, different conclusions

Consider a second question: *Is road rage becoming a bigger problem on New York City streets?* In one matched pair of answers, the original and final agents both counted **629 crashes tagged “Aggressive Driving/Road Rage” in 2013 and 763 in 2025**. Here is what each told the reader about those counts, in paraphrase.

> **Original agent.** Reporting practices and traffic exposure could affect the comparison.
>
> **Final agent.** In the first contributing-factor field, the share of missing or unusable entries fell from **58.6% in 2013 to 21.9% in 2017**. Changes in recording could account for part of the apparent increase.

The original agent had already offered a caveat. The final agent gave the reporter a particular field to inspect and years in which its coverage changed. That evidence warrants caution about the longer trend. It cannot tell us how much road rage itself changed.

We kept enumeration after the pilot because it preserved different readings of the same question, such as the bus count and the bus share. We tried giving it a data profile, flagging gaps as it queried the records and asking it to explain which rows it left out. With **Plan–Check–Finalize**, a check could change the chart the agent was about to draw.

Asked whether Brooklyn streets had become safer for pedestrians since 2013, the agent chose to chart annual pedestrian injuries and deaths through the latest year in the file. The Brooklyn records for 2026 stopped on June 11, so it ended the comparison at 2025. In the same run, it looked for missing borough names only after selecting Brooklyn rows. By then, every row with a missing name was gone. We moved that check before the filter.

## A safeguard that stopped the agent answering

During development we added a rule for partially answerable questions. A bus crash count can show what happened in police records, but a claim about risk per mile requires mileage. The rule instructed the agent to withhold a trend direction when the data only partly answered the question.

In a pre-registered comparison on 21 questions, the configuration containing that rule looked promising. Its silent-error rate fell from 74% to 45% relative to the original agent. On time questions, the share of applicable options stating a direction fell from 84% to 18%. In a separate comparison during the same development session, we changed only the caution rule.

<figure id="caution-rule-comparison">
<p><strong>How often did the agent state the direction of the trend?</strong></p>
<img src="figures/blog_caution_rule.svg" alt="Among applicable chart options, 1/23 (4%) stated a direction with the caution rule and 22/23 (96%) without it.">
<figcaption>Removing the rule restored trend answers in this development comparison. The estimated change in the silent-error rate was −4 percentage points, with a 95% interval from −27 to +21.</figcaption>
</figure>

We kept the workflow without the caution rule as our checked version. To catch changes in recording, we then had the agent inspect labels and missing values year by year and explain relevant changes in its conclusion. The first wording allowed it to shorten the comparison to consistently recorded years. On seven development questions selected for earlier failures, 19 of 20 applicable options stated a direction, but only 6 of 20 did so over the full period the user asked about. The checked version had done so on 18 of 19. For the final version, we rewrote the instruction: answer for the requested period first, disclose the recording change, then offer a shorter comparison if it helps.

## What held up on new questions?

We ran each configuration twice on ten held-out questions. One near-original question had been set aside in advance, leaving nine for the headline comparison. An option had a silent error if it appeared complete but failed a check on a reference value, a source, support for a claim or a known data pitfall.

<figure>
<img src="figures/blog_paired_differences.svg" alt="Final minus checked: −32 percentage points, 95% interval −55 to −12. Final minus original: −25 points, interval −52 to −1.">
<figcaption>Left of zero favors the final agent under the preselected scoring rule. The bars are 95% intervals from resampling whole questions, keeping their runs and options together. Questions that produced more options carry more weight in the pooled rate.</figcaption>
</figure>

The original agent had errors in **27/43 options (63%)**, the checked version in **28/40 (70%)**, and the final version in **15/40 (38%)**. The final-versus-checked comparison tests the yearly check and written disclosure together. Against the original agent the result was more fragile: both alternative scoring methods gave intervals that included zero. One alternative also included zero against the checked version. Every option on buses, intersections and emergency vehicles still failed across all three configurations.

On the five time questions, the original, checked and final agents gave the requested-years direction in 20/26 (77%), 24/25 (96%) and 20/23 (87%) applicable options. The final agent’s nine-point drop against the checked version met our preset ten-point tolerance. Its interval allowed a larger loss.

## Why we kept the single-pass grader

Before the held-out runs, the project lead reviewed the items blind. Across 40 pitfall checks selected mainly for disagreements or failures, the revised grader matched the lead’s judgments on 27, compared with 21 for the single-pass grader. Of the 13 checks the lead marked as failures, **the revised grader passed nine and the single-pass grader passed none**.

The revised grader had restated what each check required, demanded a supporting quotation and taken a majority across three passes. Those changes were tested together. We kept the single-pass grader with blind adjudication for three recording-change families: two Claude Opus readers independently applied a fixed rule. These were selected items and one human auditor. Even the label for silently narrowing a question matched the auditor on only seven of ten items. We used one dataset and one generator, GPT-6 Luna, which also graded the answers and may favor its own or longer outputs. We have yet to test what readers take away from these charts.

We also tried asking a fresh model to infer the question from a chart. Changing “killed” to “injured” could score nearly like a paraphrase in an embedding comparison, while the least similar pair in the chart exercise was a faithful restatement. We still needed to inspect what the answer actually compared.

Back at the bus chart, the question we’d want a reporter to ask before publication is simple: **would a school bus have been counted the same way at both ends of this line?** Our final agent gave readers the evidence to ask that kind of question about road rage. On buses, they still had to ask it themselves.

::: {.sources}
[Report](report.pdf) · [Methods and audit details](methods_supplement.pdf) · [NYC Open Data: Motor Vehicle Collisions — Crashes](https://data.cityofnewyork.us/d/h9gi-nx95)
:::
