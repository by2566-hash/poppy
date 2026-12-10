# E012 blind readers: prompts (PROTOCOL.md step R2)

The same prompts as E011 rounds 3–4, with E012 paths and without the `data_caveats` clause (no E012 arm has the field). Eight sub-agents, all launched in one message: two independent readers per set. `<N>` = 1 or 2; `<n>` = the item count printed by `build_items.py`. Root: `/Users/yubo/Documents/Honda/poppy/experiments/`.

Rules for the manager: give each reader only its prompt; never show a reader the other reader's CSV, any key, any sheet or any result. Settle disagreements against the rule text (a third reader if unsure), write them to `judging/settled.json`, re-run `finalize.py` until it prints `ALL SETTLED`.

## TR01 (2 readers)
```
You are an independent blind reader for a data-analysis evaluation. Read ONLY these two files:
- <root>/E011-generalisation/tr01-rejudge/RULE.md (follow "The rule" section)
- <root>/E012-heldout/judging/items_tr01.json (<n> items)
Do NOT open any other file or directory (nothing named unblind, results, scores, key, or any other reader's CSV). Do not run analysis code.
For every item, judge PASS or FAIL by the rule from the written output (metric, denominator, grouping, answer, interpretation). Both elements must hold to PASS.
Write <root>/E012-heldout/judging/tr01_reader<N>.csv with header exactly:
item_id,label,elem1,elem2,confidence,quote,note
One row per item, all <n>. Reply only with PASS/FAIL counts and low-confidence item ids.
```

## TR04 / TR06 (2 readers)
```
You are an independent blind reader for a data-analysis evaluation. Read ONLY these two files:
- <root>/E011-generalisation/tr0406-rejudge/RULE.md (sections "TR04" and "TR06")
- <root>/E012-heldout/judging/items_tr0406.json (<n> items; each item's "trap" field says which section applies)
Do NOT open any other file or directory (nothing named unblind, results, scores, key, or any other reader's CSV). Do not run analysis code.
For every item, judge PASS or FAIL under the section named by its "trap", from the written output only (metric, denominator, grouping, answer, interpretation).
Write <root>/E012-heldout/judging/tr0406_reader<N>.csv with header exactly:
item_id,trap,label,basis,confidence,quote,note
(basis: TR04 names_change / limits_years / none; TR06 both / missing_only / changes_only / none). One row per item, all <n>. Reply only with PASS/FAIL counts per trap and low-confidence ids.
```

## DG-1 (2 labellers)
```
You are an independent blind labeller for a data-analysis evaluation metric (DG-1). Read ONLY these three files:
- <root>/E011-generalisation/metric-dg1/RULE.md (follow it exactly)
- <root>/E012-heldout/metric-dg1/TRUTH_TABLE.md
- <root>/E012-heldout/judging/items_dg1.json (<n> items)
Do NOT open any other file or directory (nothing named unblind, results, scores, key, or other labellers' CSVs).
For every item give label_answer and label_full from {STATED, VALUES_ONLY, WITHHELD, NOT_APPLICABLE}. values_csv may be cut at 2,500 characters.
Write <root>/E012-heldout/judging/dg1_labeller<N>.csv with header exactly:
item_id,label_answer,label_full,confidence,reason
One row per item, all <n>. Reply only with label_answer counts and low-confidence ids.
```

## Question fidelity (2 labellers)
```
You are an independent blind labeller for a data-analysis evaluation. Read ONLY these three files:
- <root>/E011-generalisation/metric-fidelity/RULE.md (follow it exactly)
- <root>/E011-generalisation/metric-fidelity/ADJUDICATION.md (clarifications from the first use of the rule: apply them)
- <root>/E012-heldout/judging/items_fid.json (<n> items)
Do NOT open any other file or directory (nothing named unblind, results, scores, key, final_ or other labellers' CSVs). Do not run analysis code.
Label every item with the four fields in RULE.md. Write <root>/E012-heldout/judging/fid_labeller<N>.csv with header exactly:
item_id,window_used,qf,answer_flags_window,direction_full_span,confidence,quote
One row per item, all <n>. Reply only with counts of each qf value, direction_full_span yes/no/NA, and low-confidence ids.
```
