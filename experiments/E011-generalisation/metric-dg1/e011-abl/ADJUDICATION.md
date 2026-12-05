# DG-1 on the E011 ablation arms: agreement and adjudication (2026-12-04)

- **Items.** 246 options from the five `-1203abl` arms (`build_items.py`), shuffled and with versions hidden. Built the same way as `../e011/` (values CSV cut at 2,500 characters).
- **Labellers.** Two independent sub-agents, given only `../RULE.md` (v1, `f45c1583…`), `../e011/TRUTH_TABLE.md` and `items_blind.json`.
- **Agreement.** 245/246 on `label_answer` (κ 0.993); 245/246 on `label_full`.
- **One disagreement, decided by the manager by the rule:** Z015 (TA07). Answer → WITHHELD; answer + interpretation → VALUES_ONLY.
  - The answer gives only the 2019 → 2024 rise. "Growing" rests on that sub-window, and the start of the shown window (2013) is absent. A sub-window trend does not count for a Time CC (RULE §3).
  - The interpretation adds 2013 (19.3%), so both sides' values appear.
- **Low-confidence items checked by the manager against the full values file** (agreed labels kept):
  - Z034 (TI05): the CSV was cut in the item. The full file has 2024 and 2025, so the option is applicable.
  - Z070 (TI03): the full file has total and slippery counts by year, so it is applicable. The answer gives slippery counts only, so WITHHELD.
- **Human check.** 20 items in `HUMAN_CHECK.md`: all 7 low-confidence items plus 13 random. Pending (Bo).
- **Labellers' notes for a later rule version (no labels changed):**
  - Is an unqualified direction backed only by a sub-window STATED (Z104 "did not rise … fell from 2019 to 2025")? Both labellers said STATED.
  - Does a one-group share (slippery % of all crashes) give both sides for TI03?
  - The 2,500-character CSV cut affects about 20 items, with no label effect found.
- **Final labels.** `final_labels.json` (answer, primary); `final_labels_full.json` (diagnostic).
