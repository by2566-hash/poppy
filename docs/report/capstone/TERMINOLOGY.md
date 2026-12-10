# Terminology and naming for the poster, report and blog (2026-12-06)

Owner-approved names come from `docs/report/SYNTHESIS_phase1-2.md` §1.0b–§1.0c. This file turns them into one vocabulary for the three deliverables, with a drop-in table for the report, a legend for the poster, and a list of fixes found in the current drafts.

## 1. Recommendation: where definitions live

| Deliverable | Mechanism | Why |
|---|---|---|
| Report (4 pages) | **Table 1 in the body**: configurations as compositions of components, with a column for where each was evaluated (§3). Every other term is defined in one clause at first use. Internal IDs move to one footnote pointing to the claim register. | A glossary appendix would cost space or fall outside the page limit. A composition table defines five names and shows how they relate in one place, which prose cannot. It also answers the reviewer question "which designs reached the held-out test?" |
| Poster | **Component labels inside the Plan–Check–Finalize diagram**, plus a three-line legend for ENUM / PCF-base / PCF-final (§4) | Readers at 2 m read diagrams, not definitions |
| Blog | **No table, no codes.** Plain-language names, each introduced once in prose (§5) | Blog readers do not need configuration IDs |
| Supplement | `claims.md` is the trace from every number to its source; it holds the internal IDs (question, item, experiment) | Traceability without cluttering the body |

Codes such as CS-1, WS-2, TR04, TB02, Q002, E012 and g8.3 are **internal**. They do not appear in body text, captions or figure labels of any deliverable. The single exception is one footnote in the report that points to the claim register.

## 2. Canonical vocabulary (use exactly these; avoid the variants)

| Canonical term | Definition (≤ 20 words) | Avoid |
|---|---|---|
| chart option (option) | One chart with its answer and interpretation; an agent returns one or more per question | output, answer (for the whole package) |
| silent error | An option that fails a reference-value, source, claim-support or pitfall check while looking complete | mistake, wrong answer |
| silent-error rate | Share of options with at least one silent error | error rate (alone), SER (no acronym outward) |
| data pitfall | A property of the dataset that can make a correct computation misleading (17 catalogued) | trap |
| pitfall check | A rubric item testing whether an option handles one applicable pitfall | trap item |
| pitfall family | All pitfall checks for one pitfall across questions | trap family |
| recording change | A change over time in how the data were recorded (policy, coding, missingness) | reporting change, data drift |
| vehicle-coding change | The recording change in vehicle-type labels (e.g. `SCHOOL BUS` appears from 2016) | vehicle taxonomy drift |
| direction given | The answer states whether the asked quantity rose, fell or stayed flat | trend stated, directional answer |
| direction over the requested years | Direction given for the years the question asked about, not a shorter period | requested-span, requested-window, asked-window |
| silent narrowing | Answering a narrower question (e.g. fewer years) without saying so | scope narrowing, fidelity failure |
| configuration | One complete agent design under test (ENUM, PCF-…) | workflow (for a configuration), agent version |
| Plan–Check–Finalize (PCF) | Workflow: plan the analysis, check data quality before computing, then finalize the plan and outputs | pipeline, loop |
| pre-filter missingness check | Before filtering on a column, measure its missing share | |
| denominator-shift disclosure | If the denominator is a row count, name its largest year-to-year change | denominator caution |
| partial-answer guard | If the data answer only partly, say so first and give no direction for the asked quantity | caution rule (allowed once in the blog as a gloss) |
| year-by-year recording check | When years are compared, check each used column per year for changed recording | |
| recording-change disclosure | Name the column, years and change found by the check, while keeping the requested years | recording-change rule/instruction |
| rubric grader | The LLM grader applying the written standard (GPT-6 Luna) | original grader, single-pass grader |
| blind adjudication | Two blinded LLM readers (Claude sub-agents) re-decide recording-change pitfall checks under a frozen rule | re-judge, adjudicators (as a noun for the method) |
| primary scoring view | Rubric grader with blind adjudication on recording-change checks; fixed before the held-out run | primary procedure, adjudicated view |
| three-pass ensemble grader | Majority of three rubric-grader passes; rejected because it passed human-rated failures | three-pass grader, ensemble (alone) |
| human audit | 60 blinded items labelled by the project lead, selected mainly where graders disagreed | M2, human check |
| development set / generalisation set / held-out set | 6 pilot questions / 21 questions later reused for development / 10 questions (9 headline), run once | dev questions, E011, E012, test set |
| finding-to-conclusion gap | The agent's own check surfaced an issue that the written conclusion omits | L1b, knowing–doing gap |

## 3. Report: drop-in Table 1 (replaces most of the "Three configurations" paragraph)

The current body uses **PCF-core** (Fig. 2, §2) and **PCF-v4** (§3) without defining them. This table defines all five configurations at once.

```latex
\begin{table}[t]
\centering
\small
\setlength{\tabcolsep}{4pt}
\caption{Configurations are built by adding components; each row adds to or removes from the row above. Only ENUM, PCF-base and PCF-final reached the held-out set.}
\label{tab:configs}
\begin{tabular}{@{}lcccccl@{}}
\toprule
 & PCF & Pre-filter & Denominator & Partial-answer & Year-by-year check & \\
Configuration & workflow & missingness check & disclosure & guard & + disclosure & Evaluated on \\
\midrule
ENUM      &            &            &            &            &            & dev, gen., held-out \\
PCF-core  & \checkmark &            &            &            &            & dev, gen. \\
PCF-v4    & \checkmark & \checkmark & \checkmark & \checkmark &            & dev, gen. \\
PCF-base  & \checkmark & \checkmark & \checkmark & \textit{removed} &      & gen., held-out \\
PCF-final & \checkmark & \checkmark & \checkmark &            & \checkmark & gen.$^\dagger$, held-out \\
\bottomrule
\end{tabular}
\\[2pt]{\footnotesize ENUM enumerates plausible readings with model-assigned probabilities (adapted from Verbalized Sampling). dev = 6 pilot questions; gen. = 21 generalisation questions, later reused for development; $^\dagger$selected 7-question subset.}
\end{table}
```

Needs `\usepackage{booktabs}` and `\usepackage{amssymb}`. Space: about the same as the paragraph it replaces. Keep one sentence after the table: "The held-out test evaluates the year-by-year check and its disclosure as one pair; it cannot separate their effects."

**Footnote for internal IDs** (attach once, at the first held-out example):
> Question, item and run identifiers for every reported number are listed in the supplementary claim register (`docs/report/capstone/claims.md` in the project repository).

Then remove from the body: "E012", "TB01", "TB02", "TR06", "Q002 and Q027", "repetition 2, option 1" (these move to the footnote's register). Write instead "a held-out road-rage question" and "the recording-change check for contributing factors".

## 4. Poster: legend and diagram labels

Put the components under the stage where they act. That defines them and shows the logic at once:

```
Plan                          Check                                   Finalize
choose readings,              • pre-filter missingness check          chart each reading
denominators, years           • year-by-year recording check (final)  • denominator-shift disclosure
                                                                      • recording-change disclosure (final),
                                                                        keeping the requested years
                                                                      ✗ partial-answer guard — removed
```

Three-line legend next to the results chart:
- **ENUM**: lists several readings of the question, no checks.
- **PCF-base**: adds Plan–Check–Finalize, the missingness check and the denominator disclosure.
- **PCF-final**: adds the year-by-year recording check and its disclosure.

## 5. Blog

- Introduce once: "the original agent (which lists several readings)", "the checked version", "the final version". The results table may keep ENUM / PCF-base / PCF-final if the first mention glosses them.
- "caution rule" is fine as the narrative name, glossed once: "a caution rule (we called it the partial-answer guard)".
- No IDs, no grader version numbers.

## 6. Fixes in the current drafts (found 2026-12-06)

| Draft | Issue | Fix |
|---|---|---|
| Report | PCF-core (§2, Fig. 2) and PCF-v4 (§3) are used but never defined | Table 1 (§3 above) |
| Report | Three names for one metric: "requested years", "requested-span", "requested-window" | "direction over the requested years" throughout |
| Report | "trap" and "pitfall" both used, 5 times each | pitfall / pitfall check / pitfall family |
| Report | "partial-answer guard" and "caution rule" | partial-answer guard (the report); caution rule only in the blog gloss |
| Report | "three-pass ensemble" vs "three-pass grader" (poster, blog) | three-pass ensemble grader |
| Report | Internal IDs in the body: E012, TB01, TB02, TR06, Q002, Q027 | One footnote to the claim register (§3) |
| Report, poster | "final workflow", "final agent", "PCF-final" used interchangeably | PCF-final = configuration; workflow = PCF only |
| Poster | "adjudicators" (people-like noun) | blind adjudication (two blinded LLM readers) |
| Poster | Fig. 2 labels "core", "guard", "+ filter", "+ denom." (report) | "PCF-core", "+ partial-answer guard", "+ pre-filter check", "+ denominator disclosure" (abbreviate only if the legend defines them) |
| All | "vehicle-coding" vs "vehicle coding" | vehicle-coding change (noun phrase), consistent hyphenation |

Do not change any number. Apply term replacements only where the meaning is the same; if a sentence depends on the old wording, rewrite the sentence rather than substituting blindly.
