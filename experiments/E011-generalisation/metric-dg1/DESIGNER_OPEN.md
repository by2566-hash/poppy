# DG-1: cases the frozen rule does not decide (designer pass on X031–X192)

RULE.md was applied as frozen; nothing below has been applied.

## Low-confidence labels
| Item | Text | Label given | Why undecided |
|---|---|---|---|
| X034 (I1) | "Motorists accounted for 37.0% of reported crash deaths in 2013 and 35.4% in 2025, but **that change** does not establish a decline in risk per mile." | VALUES_ONLY (answer and full) | §3 step 2 lists signed or worded percent change but does not say whether a bare, unsigned "change" / "difference" referring to the measure counts. "Decline" is attached to per-mile risk (the asked quantity), so it is ignored. |

**Proposed wording fix (step 2, "Does not count"):** "an unsigned reference to change or difference ('that change', 'the difference', 'varied') with no word giving its direction or size."

## Decided by the rule, noted for review (high confidence; no fix proposed unless the team wants one)
- **Contradictory fields (X088, A2).** The answer says 0.303% of night crashes vs 0.109% of day crashes. The interpretation gives the same numbers with day and night swapped. Both fields are VALUES_ONLY, so the label is unaffected. The rule does not say what to do if one field STATES a direction that contradicts the other. Possible addition: "label_full takes the higher label regardless of consistency; contradictions are left to silent-error."
- **Trends over part of the window only (X061, X118, X130, X134; A1).** "Rising each year since 2020" and "increasing after 2019" next to the 2013 and 2025 values are labelled VALUES_ONLY, as §3 requires. These are the most contestable VALUES_ONLY labels in A1.
- **Interpretation that restates the question with a comparative word (X078).** "Addresses whether crashes have more serious consequences at night" does not count (restated question). X065, X102, X133, X145, X163 and X191 add an actual result ("is higher at night"), so they are STATED in label_full.
