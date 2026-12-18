# E011 pre-registration: standard and headline (frozen 2026-12-03, before any held-out output is scored or read)

Decided by Bo on 2026-12-03, after a council review (5 advisors + chair). Only TA01 outputs had been read, during the 12-02 debugging, and TA01 is therefore treated as a development question.

## Instrument

- **Scorer:** g8.3, unchanged. `scripts/score_runs.py`, SHA-256 `97503507…`.
- **Standard:** `E007-pilot-prompts/gold_readings.json`, SHA-256 `10cc66ce…`. It holds 31 entries: the 6 pilot entries, byte-for-byte as frozen (`99e81bab…`), plus the 25 entries from `gold-draft/` (built from SQL only; `validate.py`: 0 failures). Merged with `gold-draft/merge_gold.py`.
  - `gold_readings.py` was not re-run. Its text predates the decision-8/11 wording that is in the frozen JSON, so regenerating would have changed A1 and I1.
- **DG-1 rule:** `metric-dg1/RULE.md` v1, SHA-256 `f45c1583…`.

## Decisions on the draft (`gold-draft/REVIEW.md`)

1. **TR01 keeps its frozen scope**: per-reported-crash rates or shares across 2020. Crash-*count* trends across 2020 become a separate item, **TR01C**. It is reported beside the headline and is not part of it.
2. **The new trap ids are accepted.**
3. The NULL-count inaccuracy in the grader's data facts is **not fixed**. It is disclosed in the report.
4. Candidate traps that cannot be verified from the data stay **excluded**.
5. The **4 near-original questions** (TA01, TA11, TA18, TA19) are kept, scored and reported separately. They are not re-run.
6. **TI03** ("Pavement Slippery" as the supported measure) is accepted and flagged as borderline. A sensitivity result without TI03 is reported.
7. The **reference definitions** are accepted. Any clearly stated definition passes.

## Headline (one main result)

**On the 21 questions** (TA02–TA20 without TA11, TA18 and TA19, plus TI01–TI05), the same-day pair from 12-03 is compared: v4 (`…-1203`) against D v2 (`…-1203`).

- **Silent-error under all traps except TR01C.** Report the paired difference v4 − D v2, with a question-level bootstrap 95% interval.
- **DG-1 beside it** (direction-given rate, RULE.md §5), as a mandatory co-metric.

## Supplementary (reported, not headline)

- Silent-error using the catalog trap ids only (TR*, PERMILE, NIGHTDEF, VMT). This is the bridge to the development set.
- TR01C alone, per arm.
- All 25 questions; the 4 near-original questions alone.
- The headline without TI03.
- Failures by trap category × arm.
- v4 first pass (11-19/20, other machine) against v4 12-03: repeatability only.

## Grader check before full scoring

1. Grade only the D v2 12-03 options.
2. A human checks 8 options against the grader's trap verdicts.
3. If agreement is below 80%, unreliable trap items are dropped. This is recorded before any v4 output is graded or read.
4. If too many items are dropped, the headline falls back to catalog traps only.
