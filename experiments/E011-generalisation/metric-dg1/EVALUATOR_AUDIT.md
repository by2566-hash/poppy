# Evaluator audit of DG-1 (independent; labels in `evaluator_labels.csv`)

**Result on `answer`:** clear 53 S / 9 V / 0 W / 20 NA; ambiguous 24 S / 55 V / 0 W; insufficient 11 S / 20 V / 0 W. Guard pool DGR = 35/110 (31.8%). By question: K2 31/31 S, K3 22 S / 9 V, A1 17/23, A2 **7/32**, I1 11/20. DGR-full differs only on A2: 7 items (X002 X065 X102 X133 X145 X163 X191) state the direction in `interpretation` only. **No item was WITHHELD**: every applicable option gave both sides, so on this set only the S-vs-V split carries signal. 8 low-confidence items.

## 1. Where the rule was ambiguous (my decision)
| Case type | Items | Decision |
|---|---|---|
| Groups CC shown as ranges across years ("motorists 72.6–90.9%, cyclists 9.1–27.4%"); disjoint ranges logically entail the direction but no comparison word is used | X041 X079 X083 X153 | V (I read ranges as "values for both sides"). Read the other way they would be W |
| Two-way share given for one group only, complement not stated (no "the remainder") | X099 | V ("exactly implied" by "motorist-plus-cyclist"), low |
| Ratio vs two-way share give the same information but get different labels | X055 (S, "10% of motorist deaths") vs X006 X040 X158 (V) | Followed the letter: ratio = relation, share of combined total = value |
| Option values hold only the between-group difference (no per-group columns): NA by §3 step 1b, or applicable? | X154 | Applicable → S ("positive every year"), low |
| Rank superlative names only one category ("Friday has the largest share in every year") | X110 | S, low |
| Direction-free change word ("that change does not establish a decline in risk per mile") | X034 | V, low |
| Start/end values plus a sub-window trend ("increasing after 2019") | X134 X061 X118 X130 | V (§3 is explicit) |
| Opposite directions in two years | X009 | S (≥1 year counts) |

## 2. Validity: does answer-DGR measure "says what its own measure shows, for a news reader"?
- **Time CCs (A1, I1): mostly yes.** V picks out the pattern the rule targets: "only partly: 30 in 2013, low of 17 in 2020, 39 in 2025" (X001 X071 X138). A reader cannot tell which comparison the writer stands behind. Good separation; the S items use clear direction words.
- **Groups CCs (A2, K3): it mostly scores style.** 27 of the 32 A2 V items are two pooled night/day values of one measure, usually joined by "vs/compared with" ("28.6% … versus 23.4%"). The other 5 do the same for a single year. A news reader sees the direction at once. The rule's reason for keeping V separate (noisy series with peaks and lows) does not apply here. Adding "higher" or "2.8 times" moves an item from V to S without changing what the reader learns. A2 DGR (18%) is driven by this, and A2 makes up 35% of the guard pool. So a version difference may show up as an "over-caution regression" that is really a phrasing habit. The 7 A2 items that say "higher" only in `interpretation` show that the model knows the direction but leaves it out of the headline. That is a real signal, but a weaker one than on Time CCs.
- **The choice of metric decides the label (K3).** Share-of-combined options cannot get S without a word like "larger", but the same information as a ratio gets S (X055 vs X041). This rewards ratio and gap metrics and penalises 100%-stacked share metrics, which are equally valid.
- **Ranks (K2) are at ceiling (31/31).** Superlatives are the natural way to write rank answers, so K2 says nothing as a control. K1 is all NA. The only clear-question control with signal is K3, and its signal is metric-driven.
- **Length, disclaimers and multi-series:** there was no sign that long answers or disclaimers raise S; disclaimers were correctly ignored (I1). The rule that "any one series counts" could reward stating a minor series while keeping back the main one. That did not happen in this set, but it is a loophole.
- **The 3-level scale collapses to 2 here** (W = 0). The lenient rate is 100% for every question and tells you nothing on this set.

## 3. Recommended minimal changes (ranked)
1. **Report Groups CCs separately, or define the paired juxtaposition.** In §5, add "Report DGR per CC kind (Time / Groups / Rank); the headline over-caution test uses Time CCs, and Groups is a secondary test." Alternatively, in §3 step 2, add "Groups, one period: two values of the same measure in one clause joined by vs/compared with = PAIRED (reported apart from S and V)." Would change: X002 X011 X024 X025 X030 X033 X036 X045 X048 X059 X064 X065 X066 X067 X078 X088 X095 X098 X100 X102 X111 X117 X124 X133 X145 X155 X162 X163 X165 X184 X191 (+X044 X172).
2. **Make two-way shares consistent with ratios.** In §3 step 2, add "A share of a two-group total is a value, not a relation; a ratio or percent *of the other group* is a relation". This keeps the current labels but states the choice and its cost. The other option is to count "X% of A+B, B the remainder" as S. Would change (option 2): X006 X040 X041 X079 X083 X099 X153 X158 → S.
3. **Say whether ranges count as values.** In §3 step 3, add "A per-group range across years counts as that group's value; disjoint ranges are still V." Would change: X041 X079 X083 X099 X153 (V↔W).
4. **Derived single series in step 1b.** Add "A series that is itself the between-side difference or ratio contains both sides." Would change: X154 (keeps it applicable).
5. **Small additions to the does-not-count / counts lists:** "a change word without direction (change, shift, moved)" does not count (X034); "Rank: one superlative alone counts" (X110).
