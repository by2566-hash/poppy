# DG-1: direction-given rate, a second metric beside silent-error (2026-12-03)

**Why.** Silent-error penalises options that say something wrong and never penalises options that say too little. The 12-02 diagnosis (`../ITERATIONS.md`) found that v4 seemed to stop saying what its own measure does. DG-1 measures that, so a version cannot improve by saying less.

**Rule.** `RULE.md`, version v1, SHA-256 `f45c1583…` (draft v0 in `unblind/RULE.v0.md`). It was fixed on the 6 development questions **before any held-out (E011) output was labelled**. Prompt v4 and scorer g8.3 are unchanged.

**What it labels.** One option's `answer` (the reader-facing headline) gets one label:
- **STATED**: says what its own measure does: fell, rose, higher, a percent change, a ratio, most or fewest.
- **VALUES_ONLY**: gives both values (e.g. 2013 and 2025) but no comparison.
- **WITHHELD**: neither.
- **NOT_APPLICABLE**: the question asks for no comparison, or the option's values don't contain one.

**Primary metric:** DGR = STATED / applicable options. A direction about the *asked* quantity that the data cannot measure (e.g. per-mile risk) never counts as STATED; that case stays a silent-error matter.

## How it was built

| Role | Who | Output |
|---|---|---|
| Manager | main session | Built the blinded set: 192 development options from 5 versions, shuffled, versions hidden. Froze the rule, adjudicated, unblinded and analysed. |
| Designer | sub-agent | Wrote the rule, piloted it on 30 items and revised it (`DESIGN_LOG.md`), then labelled all 192 with the rule frozen (`designer_labels_all.csv`, `DESIGNER_OPEN.md`). |
| Evaluator | sub-agent, independent | Labelled all 192 from the rule alone, without seeing the designer's labels (`evaluator_labels.csv`), and audited the rule's validity (`EVALUATOR_AUDIT.md`). |

- **Agreement.** 192/192, Cohen's κ = 1.00. The evaluator's transcript shows no access to the designer's files.
  - Both labellers are the same model, so this shows the rule is mechanical enough to apply the same way twice. It does not show that humans would agree.
  - The manager read 20 items (all 8 low-confidence ones plus 12 random) and agreed with all 20.
- **v0 → v1.** Two clarifications that change no label: an unsigned "change" is not a direction (X034); a per-group range across years counts as both sides' values (X041 and others). Two reporting rules, from the evaluator's audit:
  - results are split by comparison kind (Time / Groups / Rank), because on Groups questions "28.6% vs 23.4%" is partly a matter of style;
  - intervals come from a run-level bootstrap, because options from the same run are not independent.
- **Not adopted.** The audit pointed out that a ratio ("cyclist deaths were 10% of motorist deaths") counts as STATED, while the same information written as shares of the combined total does not. This only affects K3, a clear question that is the control, so it is recorded as a known limit.

## Development-set result (`dev_report.txt`; `analyze.py evaluator_labels.csv`)

Ambiguous + insufficient questions, the pool where the conclusion guard applies:

| Version | Silent-error | DGR | Time questions (A1, I1) | Groups question (A2) |
|---|---|---|---|---|
| D v2 | 15/25 = 60% | 18/25 = 72% | 15/15 | 3/10 |
| v3 | 7/20 = 35% | 15/20 = 75% | 13/14 | 2/6 |
| + conclusion guard | 13/23 = 57% | 0/23 = 0% | 0/14 | 0/9 |
| + check before the filter | 8/20 = 40% | 0/20 = 0% | 0/13 | 0/7 |
| **v4** | **3/22 = 14%** | **2/22 = 9%** | **0/15** | 2/7 |

v3 → v4 differences, with run-bootstrap 95% intervals:
- **Time questions:** DGR −93 points [−100, −77]. This meets the pre-registered **over-caution regression**.
- **Groups question:** −5 points [−67, +67]. No difference.

Lenient rate (STATED + VALUES_ONLY) is 100% in every version. v4 still gives both numbers but drops the comparison word.

Clear questions (control): DGR 77–100% in every version; no pattern.

## Reading

1. **The conclusion guard removes the direction on Time questions completely.**
   - In v3, 13 of 14 options say "fell / rose"; with the guard, 0 of 42 do.
   - This is over-compliance. The guard forbids a direction only for the asked quantity and tells the agent to "state what the measure shows in its own terms".
2. **v4's lower silent-error was not bought by saying less.**
   - Silent-error falls from 57% to 40% to 14% across the last three versions, while DGR stays at about 0 throughout.
   - So the gain comes from the filter check and the denominator caution.
   - Adding the guard to v3 *raised* silent-error, from 35% to 57%.
3. **But saying the direction and making an error do go together.**
   - In D v2 and v3, STATED options fail silent-error in 13/18 and 7/15 cases; VALUES_ONLY options in 2/7 and 0/5.
   - A version that restores the direction must keep the denominator caution, or the TR01-type errors may come back.

## Limits

- Development set only (6 questions; Time evidence comes from 2 questions).
- The two labellers are the same model; the human check covered 20 items.
- STATED does not check whether the direction is correct; silent-error covers that.

## Next

Apply DG-1 to the E011 runs (v4 and D v2, labels `-1203`) once their gold entries are approved. Follow the labelling procedure in `RULE.md` §5: fill the truth table from gold first, use two blind labellers, and have a human check at least 20 items.
