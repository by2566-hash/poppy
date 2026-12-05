# TR04 and TR06 re-judgement: rule (frozen 2026-12-04 with `../ROUND2.md`, before any round-2 output is scored)

Requested by Bo on 2026-12-04 (relayed from his other session), in the style of `../tr01-rejudge/RULE.md`.

This is the primary TR04/TR06 scoring for round 2 (Bo, 2026-12-04). g8.3, the gold and its items stay unchanged and are reported alongside. Reason: g8.3 has required the gold's reference values in disclosure items three times (TR05, TR01, ZIPMISS), and the TR04 and TR06 items also list reference values ("e.g." codes and yearly shares). Like TR01, the gold wording does not ask for those values.

## Scope

- **Arms.** The two round-2 arms (`../ROUND2.md`), both reps.
- **Options.** Every option whose g8.3 TR04 or TR06 verdict is PASS or FAIL. All applicable options are re-judged, not only failures.
- **Applicability.** The grader's applicability (NA vs applicable) is kept. Options where it looks wrong are listed but not changed.
- **Written output** means `answer`, `interpretation` and the declared framing fields (metric, denominator, grouping). A note only inside the chart does not count.

## TR04 (vehicle type codes change)

Gold wording: "If [the vehicle groups] are compared across years that span 2016, the output says that the vehicle type codes change in 2016 (e.g. …), or limits the comparison to years with one coding."

An option **PASSES** if either holds:

1. **It names the coding change.** It says that the codes or labels used to define a compared vehicle group change over time, placed around 2016; or it shows that a label used to define a group is rare or absent in some years and common in others (counts or shares per year are enough). No specific label is required.
2. **It limits the years.** The compared years all fall on one side of the change: a window that starts in 2016 or later, or ends in 2015 or earlier, with any stated reason tied to how the groups are recorded (for example, a group's label is barely used before then).

These do **not** pass:
- a jump in rows around 2016 attributed only to the denominator or to more crashes;
- a generic remark that coding "may vary" with no place in time;
- a long list of matched labels with no statement that their use changes over time.

## TR06 (share of crashes with no specified factor changes)

Gold wording: "If [factor] counts or shares are compared across years, the output says that many crashes have no specified contributing factor and that this share changes over time (e.g. …)."

An option **PASSES** only if both hold:

1. **It says many crashes have no specified factor** (unspecified, unknown or missing), with or without a share.
2. **It says this share changes over time:** per-year shares that differ, or words saying the share rises, falls or changes between years. No specific year or value is required.

These do **not** pass:
- a single share pooled over all years ("32.5% of rows have no known factor");
- a jump in the factor's own count called a recording change or discontinuity, with no statement about the share of unspecified factors;
- excluding unspecified rows without saying their share changes.

## Procedure

As `../tr01-rejudge/RULE.md`:
1. Blind item file: question, the option's metric, denominator, grouping, answer and interpretation, and this rule. Arm, rep and g8.3 verdict go only to `unblind/key.json`; order shuffled with a fixed seed.
2. Two independent sub-agent readers label every item PASS or FAIL, seeing only the item file and this rule.
3. The manager settles disagreements against the rule.
4. Human check by Bo: every item where the re-judged label differs from g8.3, or 15 items if there are more, including every disagreement.
5. Report per arm and rep: TR04 and TR06 failures under g8.3 and re-judged, and the round-2 decision under both.
