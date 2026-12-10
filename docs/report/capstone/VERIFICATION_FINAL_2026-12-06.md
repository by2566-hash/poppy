# Final verification of poster, report and blog (2026-12-06, versions of 03:51–03:53)

Read-only. Every new claim was checked against the primary records. No deliverable was edited.

## Result

- **All items of `REVIEW_CONSOLIDATED_2026-12-06.md` §1–§4 are done**, except the per-question breakdown, which awaits the owner.
- **No factual error found.**
- Three optional nits are listed in §3.

## 1. New claims verified against sources

| Claim (where) | Source | Verdict |
|---|---|---|
| Narrowing came from the first disclosure wording; 20/31 options used 2016/17–2025 vs 0/31 for PCF-base (report §3, Fig. 5; blog) | `E011-generalisation/ROUND2.md` L41; `PREFREEZE.md` L94–98 | ✓ |
| Round 3 PCF-final direction over requested years 19/19; round 4 caveat field lower SER, lower direction (report §3, Fig. 5) | `analysis/master_table.md` table A | ✓ (Fig. 5 points match: R2 81/95 → 45/30; R3 76/79 → 31/100; R4 30/78 → 21/61) |
| 235 recording-change misses over 13 development questions: 35 / 54 / 77 / 69 (Fig. 6) | `PREFREEZE.md` §2b table (recording-change row; L2, open and nosig are 0) | ✓ |
| Pre-registration: protocol, prompts, scorer, reference items hash-frozen; scoring-view rule fixed before audit labels and applied before any held-out option was generated (report §3) | `E012-heldout/PREREG.md`; `pipeline/scorer_choice.py`; timeline (PREREG 01:05, run 01:05–02:10) | ✓ |
| Two pre-specified contrasts, base vs ENUM descriptive (report §3) | PREREG: gate 4 = C vs B; statement = C − A; B − A is listed in the headline without a decision rule | ✓ in substance (see nit 1) |
| Ambiguous 93/92/54%, insufficient 7/29/7% (report §3) | `E012-heldout/report.txt` L57–58 | ✓ |
| Appendix A: g1–g8.4 revision history incl. g2 | `E009-enumerate/ITERATIONS.md` L98–99 (g2); `SCORING.md` L44 | ✓ |
| Appendix A: decisions 1–11 and their triggers; decision 10 post-result (41% vs 22%, ENUM 42%) | `SCORING.md` L44; `E010-loop/ITERATIONS.md` L230–232 | ✓ all eleven |
| Appendix B: 17 pitfalls, 7 check classes | `docs/scenario-data-v1.md` §3; `gold_readings.json` | ✓ |
| Appendix C: 10 held-out questions, 7 ambiguous + 3 insufficient, near-original excluded | `E012-heldout/questions.json`; PREREG | ✓ |
| Appendix D: per-set selection and agreement (S1 10/2/10; S2 9/4/7; S3 7/3; S4 10/10; S5 7/10; S6 8/7); 27/40 vs 21/40; 9/13 vs 0/13 | `m2-human-check/validate_output.txt`, `README.md` | ✓ |
| Fig. 7: 19/20 vs 6/20 on 15 disagreements + 5 agreements | `validation_rows.json` (TR01 8 disagree/2 agree; TR04 4/3; TR06 3/0) | ✓ |
| Poster: absolute rates, sponsor line, PCF-v4 defined, PCF diagram top-left | — | ✓ |
| Blog: narrowing attribution, practitioner checklist, data link | — | ✓ |

## 2. Rubric view

| | Estimate |
|---|---|
| Report: motivation, problem, approach (20) | 18–19 |
| Report: results, evaluation, insights (20) | 18–19 |
| Report: clarity and organization (10) | 8–9 |
| Poster: content (5) + presentation (5) | 9–10 |

The body is 6 pages plus a 5-page appendix. The course text says "at most four pages". The owner decided not to constrain the report by it, so this is noted here only, not counted against the estimate.

## 3. Optional nits (no factual impact)

1. **Report §3, "The protocol also listed PCF-base versus ENUM as a descriptive comparison."** PREREG lists all three differences in the headline and attaches decision rules only to C vs B (gate) and C vs A (statement). A stricter wording: "The protocol reported PCF-base versus ENUM without a decision rule."
2. **Appendix D uses a pronoun for the auditor** ("For each item he saw …"). Confirm it is the one the owner uses, or write "the auditor saw".
3. **Figure 5 labels**: in the round-2 panel, the "PCF-base" label touches the arrow. Nudge it for print.

## 4. Still pending (owner decision)

- **Per-question breakdown** (`REVIEW_CONSOLIDATED_2026-12-06.md` §3.6). Not included.
- If approved, it adds the question-level consistency result: PCF-final was never worse than PCF-base on any question (5 better, 4 tied); 9 of the 13-option reduction came from two questions; three questions failed in every configuration.
