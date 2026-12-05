# Task: while Bo labels M2, prepare the E012 freeze and the writing package (no new runs)

Bo approved this on 2026-12-04. The critical path is Bo's blind M2 labels. Do everything that does not depend on them, so that once `bo_labels.csv` exists, E012 can be frozen and run within about 1 hour. Report to Bo in Chinese and keep the repo in English. Stop for Bo at the end.

## Hard constraints
- Do not open, print or summarise `m2-human-check/unblind/`, and do not quote any g8.4 result on M2 items. Bo is labelling blind.
- Do not open `experiments/E012-heldout/` beyond what the protocol already used (README question texts). Do not read or merge E012 gold yet. Prepare the merge script only.
- No model runs. Run units stay at 62/80. Grader calls are allowed only for dry-run tests on dev data, and must stay ≤ 10.
- Do not change the frozen prompt files, g8.3 or g8.4.
- Do not commit unless Bo asks; if he does, use an explicit pathspec and scan for `sk-` first. The API key lives only in `.env`.

## Part 1: E012 freeze package, ready to sign
Write `experiments/E012-heldout/PROTOCOL.md` as a draft marked "NOT FROZEN". It covers:
1. **Arms.** D v2, the kept base (v4 with check before the filter and denominator caution), and the final candidate (`D_enumerate.v2-plan5-CBTW.md`). Give each prompt's sha256.
2. **Run plan.** 3 arms × 10 questions × 2 reps = 60 units. All arms run concurrently in rotating blocks, because day-to-day DGR noise is about 20 points. Start with a smoke test. Concurrency 3. State the rules for rate limits and retries.
3. **One primary scoring view**, named and defined exactly. This resolves the "47% / 30% / 21%" ambiguity.
   - Primary silent-error = headline items, with TR01/TR04/TR06 judged by the chosen scorer (g8.4 if `validate.py` passes; otherwise g8.3 with the re-judge rules, two passes).
   - List every secondary view and say which tables it appears in.
   - Pre-write both branches, so the choice is mechanical.
4. **Metrics and decision statements.**
   - Silent-error, DG-1 on the asked window, narrowing and FACTOR, each with a question-cluster bootstrap CI.
   - State in advance what result would support "the final harness generalises" and what would refute it.
   - The result is reported whatever it shows, and there is no re-run.
5. **Gold merge.** A script that merges E012 gold into the canonical standard at run time, with a hash before and after. Test it on a copy using dev gold only. Do not run it on E012.
6. **Dry run.** Run the full scoring pipeline (collect → score → re-judge build → DG-1 build → report) end-to-end on an existing dev arm, so that no script breaks on E012 day. Fix any bugs found and list them.
7. **The command sequence** for E012 day, written as a checklist.

## Part 2: one source of truth for the numbers (dev only)
Write `analysis/master_table.py` and its output `analysis/master_table.md`.
- Every arm from D v2 to round 4, on one consistent view: the primary view defined above, with g8.3 + re-judge for now. Add a column for g8.4 that stays empty until validation.
- Columns:
  - silent-error, with CI;
  - asked-window DGR;
  - narrowing;
  - TR01, TR04, TR06 and FACTOR failures;
  - step-limit hits;
  - output length;
  - n.
- Label each row dev or held-out, and give its date and rep count.
- Add the day-to-day noise estimate as its own row, from the base replicated in rounds 3 and 4.

## Part 3: decision log and narrative (the report's backbone)
Write `docs/report/decision_log.md`.
- One row per harness or scorer decision, from v2 to the final candidate, plus g8.x. Columns:
  - date;
  - the evidence that triggered it;
  - the hypothesis;
  - the test (pre-registered file and hash);
  - the result with CI;
  - the 4 gates passed;
  - kept or dropped;
  - the record link.
- Include the rejected ideas: conclusion guard, the round-2 wording and the required caveat field. These show the method works.

Write `docs/report/outline.md` with the section plan for the 12/14 report and the figure list. The spine:
1. the problem (silent errors);
2. the setup (toy pipeline plus the per-step eval layer);
3. the trap set and scoring, and the limits of the scorer;
4. the iterations and ablations;
5. the regression caught by our own eval (over-caution, DGR 84%→18%);
6. the 4-gate discipline;
7. the miss localisation (L1/L2/L3);
8. the E012 held-out result (placeholder);
9. limitations: one model, small n, model judges, run noise, E012 question texts seen once;
10. future work: F1 code gate, g8.4 adoption, more models.

Mark every claim's evidence type: observation, inference or unknown.

## Part 4: poster and blog drafts with placeholders (due 12/7)
- `docs/report/poster_draft.md`: one headline claim, three supporting findings, one figure plan per finding, and E012 placeholders marked `[E012]`. Use only names allowed outward: "v4", "check before the filter", "denominator caution", "recording-change rule". Never ABC/CBT.
- `docs/report/blog_draft.md`, about 1,200 words. The angle: "our eval caught our own improvement making things worse, and the discipline that followed". Concrete, honest about limits, with no claims beyond the evidence.
- Make the figures from dev data with matplotlib (`docs/report/figs/`), in a consistent style. The E012 panels stay as stubs.

## Deliverable
- Send Bo a short Chinese summary covering:
  - which files are ready;
  - any pipeline bugs the dry run found;
  - the 1-hour E012-day checklist;
  - which decisions remain his: the M2 labels; whether a reader-facing UI would show the caveat field (now moot); the commit.
- Then stop.
