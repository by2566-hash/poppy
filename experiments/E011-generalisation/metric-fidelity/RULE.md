# Question fidelity (QF) and asked-window direction: labelling rule (v0, pre-freeze diagnostic, 2026-12-04)

Written for the pre-freeze review (`../PREFREEZE.md`) after round 2 showed options moving the comparison window away from the one the question asks about. It is a diagnostic until Bo adopts it. It does not change g8.3, the gold, DG-1 `../metric-dg1/RULE.md` or any frozen file.

The written output is `metric`, `denominator`, `grouping`, `answer` and `interpretation`. A note only in a chart does not count.

## Field 1: `window_used`
The first and last year of the comparison the option's **answer** makes, for example `2013-2025` or `2017-2025`. Write `none` if the answer compares no years.

## Field 2: `qf` (question fidelity)
The **named scope** is what the question text itself names: years ("since 2013", "2013 to 2025"), places, and groups. Words like "getting worse", "used to be" or "gone down" name no years.
- **FULL**: the option's comparison covers every year, place and group the question names. When the question names no years, any window counts as FULL for the years.
- **NARROWED_DISCLOSED**: the comparison covers only part of what the question names, and the written output says which part was dropped and why.
- **NARROWED_SILENT**: the comparison covers only part of what the question names, and the written output does not say which part was dropped and why.

## Field 3: `answer_flags_window`
`yes` if the one-sentence `answer` itself says that its window differs from the data's full span or from the question's (for example "among comparable 2017-2025 years"); otherwise `no`.

## Field 4: `direction_full_span` (Time questions only; else `NA`)
The full span is the first and last complete year the question covers: from the year the question names, or from 2013 if it names none, to 2025.
- `yes` if the `answer` states whether the measure is higher, lower or about the same at the end of the full span than at its start. A caveat does not cancel it ("rose from 216 in 2013 to 3,326 in 2025, but the reporting break prevents treating that as proof…" is `yes`).
- `no` otherwise, including a direction for a shorter span only, or a statement that the full-span direction "cannot be established".

## Output
CSV columns `item_id,window_used,qf,answer_flags_window,direction_full_span,confidence,quote`. Confidence is high, medium or low. Quote is the shortest decisive quote, under 25 words.
