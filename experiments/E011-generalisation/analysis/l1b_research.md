# L1b fix: research notes (2026-12-04)

For `docs/prompts/l1b-research-prompt.md` step 2. A research sub-agent did web research only. The sources below were read on their abstract, HTML or docs pages; numbers are as the sub-agent reported them from those pages, and I did not re-verify them. PDF-only sources were not read and are marked. Nothing here was tested on GPT-6 Luna or on caveat disclosure specifically, so every transfer to our setup is an inference.

| Pattern | Source | What it shows | Evidence | Transfer to our setup |
|---|---|---|---|---|
| Structured output | OpenAI, *Structured Outputs* guide (developers.openai.com, current) | Strict schemas guarantee the format, not the content. Keys are emitted in schema order. Business rules still need validation. | guidance | Our agent writes options.json through a tool, so the schema is only a prompt instruction unless code validates it. |
| Format vs reasoning | Tam et al., *Let Me Speak Freely?*, arXiv 2408.02442 (2024) | Strict formats lowered reasoning scores in several settings. Putting the answer before the reasons hurt chain-of-thought. | measured (older models) | Low risk for us, because our reasoning happens in code steps before the JSON. A vendor counterpoint (dottxt blog) found no loss with matched prompts. |
| Intrinsic self-correction | Huang et al., *LLMs Cannot Self-Correct Reasoning Yet*, ICLR 2024, arXiv 2310.01798 | Without external feedback, self-correction often turned correct answers into wrong ones. | measured | A generic "review your answer" pass could flip or hedge a correct direction, which is a DG-1 risk. |
| Verification against a tool | Gou et al., *CRITIC*, ICLR 2024, arXiv 2305.11738; Kamoi et al., TACL 2024, arXiv 2406.01297 (survey) | Correction works when feedback comes from an external tool. Without it, gains vanish or reverse. | measured, plus a survey | Our check CSV is such an external artefact. Feedback should be grounded in it. |
| Gates and evaluator loops | Anthropic, *Building effective agents* (2024-12-19) | Start simple. Put programmatic "gate" checks between chained steps. Use evaluator–optimizer loops when the criteria are clear. | guidance | Supports a cheap code gate before any LLM critic. |
| Position and recency | Liu et al., *Lost in the Middle*, TACL, arXiv 2307.03172; OpenAI GPT-4.1 prompting guide (2025) | Information in the middle of a long context is used less. Instructions placed at both ends help. | measured (QA); guidance | Our diagnosis does **not** support a distance effect: the median gap is 5 events for both written and missed cases. |
| Checklists | Cook et al., *TICK/STICK*, arXiv 2410.03608 | Yes/no checklists improved agreement with human judgements and helped refinement. | measured, preprint | Would add one call per option. |
| Claim–evidence links | Gao et al., *ALCE*, EMNLP 2023, arXiv 2305.14627; Anthropic docs, *Reduce hallucinations* | Citation support is often incomplete, and links need to be checked. | measured; guidance | A caveat that cites its check row would need a checker. |
| Instruction density | Jaroslawicz et al., arXiv 2507.11538 (2025) | Adherence falls as the number of instructions grows. | measured | Explains why each prose rule is followed imperfectly. |
| Validate and re-ask | Instructor docs (*Reask/Validation*); OpenAI Agents SDK *Guardrails* docs | A failed validator returns its error and the model is called again. An output tripwire alone does not regenerate. | library docs | A re-ask loop would have to be built into our runner. |
| Data agents | Hong et al., *Data Interpreter*, arXiv 2402.18679 | Per-step verification improved task accuracy. No data-agent paper found measures caveat disclosure. | measured (task accuracy) | Gap in the literature. |
| Official statistics | UK Government Analysis Function, *Communicating quality, uncertainty and change* (2018) | Put critical caveats next to the points they qualify; say what can and cannot be concluded. "Exercise caution" alone is not enough. | guidance | Supports specific caveats placed in the interpretation, without suppressing the finding. |
| Official statistics | OMB 2006 *Standards for Statistical Surveys*; Census quality standards | PDF only | not read | none |

## Candidates compared (before seeing round 4)

| Fix | Expected effect on L1b | Main risks | Cost |
|---|---|---|---|
| B0: required caveat field (round 4) | Some: the field forces a listing. But the grader reads the prose, and nothing moves the caveat into it | none large; longer output | 0 steps |
| F1: code gate plus a targeted re-ask. Code checks that each listed caveat's column appears in the interpretation, and that a generic per-year detector on the check CSV is covered; on failure it asks once to "add the limitation; keep the stated direction" | highest, per CRITIC, Kamoi and Huang [inf] | detector threshold overfits; hedging; runner change; extra steps near the limit | 0 when it passes; about 2 steps or 1 call when it fires |
| F2: put the check summary just before the writing step, and order the fields caveats → answer → interpretation | moderate [inf] | variance stays; longer context | 0–1 steps |
| F3: same-model checklist critic | moderate [inf] | flips and over-caution [Huang]; most cost | +1 call per option |

The sub-agent recommends F1. How this compares with our diagnosis is set out in PREFREEZE addendum A4.
