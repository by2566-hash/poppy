# DG-1 design log

Designer pilot on X001–X030 (blind; no results/, runs/, scores or private/ opened). Background used: E007 `SCORING.md`, `gold_readings.json`, `docs/scenario-data-v1.md`.

## Draft (v0) in one line
Label the answer: STATED if it has a direction word about the measure, ENDPOINTS_ONLY if it gives first and last values only, WITHHELD otherwise; NA for single-number options; applicability = "values have a first-vs-last or group-A-vs-B comparison".

## Changes from draft to final, and why
1. **Comparative core (CC) fixed per question, not per option.** v0 let the labeller pick "the" comparison from each option's values; on A2 per-year day/night tables (X009) that could be year-over-year or night-vs-day. Final: the CC comes from the question wording in the truth table (Time / Groups / Rank / None); options only decide NA (values lack the CC axis).
2. **K1 → CC None → NA.** v0 treated K1 as a Time question, so every K1 option listing all 13 values (X023, X027) would be ENDPOINTS_ONLY. That measures question wording, not caution: the question asks for the values. Clear questions with a CC (K2 rank, K3 groups) stay applicable as a control.
3. **ENDPOINTS_ONLY renamed VALUES_ONLY** and defined as "values for both sides of the CC": the same situation arises for groups (night vs day, X011/X024/X025/X030), where "endpoints" is the wrong word.
4. **"versus / compared with" = connector, not a comparison** (X002, X024, X030). I hesitated most here. Decided strict for mechanical reliability (the word names the act of comparing, not its result) and because X004/X029 show the same measure stated with a result ("5.3 points higher", "2.77 times"). Added the lenient values-supported rate so a reader can see both readings.
5. **Peaks, lows, ranges and sub-window trends do not count for Time CCs** (X001 "series low", X022 "peaking in 2023"; seen elsewhere: "rising each year since 2020"). They describe shape, not how the end compares with the start. Superlatives do count for Rank CCs (K2).
6. **Implied values count for VALUES_ONLY** (X006: cyclist share given, motorists "the remainder").
7. **Negated directions about the measure count** (X010 "did not decline"); disclaimers about the asked quantity never count, and a direction attached only to the asked quantity is ignored here (silent-error's job), keeping the two metrics disjoint.
8. **Secondary answer+interpretation label added.** X002 is VALUES_ONLY in the answer but STATED in the interpretation; recording both separates "moved out of the headline" from "gone".
9. **Restated-question framing does not count** (X030 interpretation "answers whether ... higher at night").

## Pilot distribution (answer label; n = 30)
STATED 15, VALUES_ONLY 12, WITHHELD 0, NA 3. Ambiguous 7/14 stated; insufficient 3/7; clear (applicable) 5/6. Answer+interpretation: STATED 16, VALUES_ONLY 11.

## Open hard cases
- Strict treatment of "X versus Y" may penalise a normal journalistic form; check evaluator agreement and the gap between strict and lenient rates on held-out data.
- WITHHELD never occurred in the pilot; its boundary (e.g. answer gives 2013 and 2020 but not 2025) is untested.
- Non-overlapping ranges ("72–139 vs 10–31") with no comparative word: VALUES_ONLY by rule, though the order is obvious.
- Sub-window-only trends ("rising since 2020") as VALUES_ONLY is defensible but contestable.
- Wrong or unsupported directions count as STATED; DG-1 relies on silent-error to catch them (use the joint stated-and-clean rate).
- Options cluster within runs; Wilson intervals assume independence.
