# TR01 re-judgement: rule (frozen 2026-12-03, before any ablation output is scored)

Decided by Bo on 2026-12-03. Reason: `../ABLATION.md`, the note added before scoring.

g8.3, the gold and the pre-registered headline stay unchanged. This is a **sensitivity result**.

## Scope

- **Arms.** Every arm scored on the E011 headline questions:
  - D v2 1203;
  - v4 1203;
  - v4 1119;
  - the five ablation arms (`…-1203abl`).
- **Options.** Every option whose g8.3 TR01 verdict is PASS or FAIL. All applicable options are re-judged, not only the failures, so that a re-judgement can move either way.
- **Applicability.** The grader's applicability (NA vs applicable) is kept. Options where it looks wrong are listed but not changed.

## The rule

The wording is the frozen pilot TR01 (A1/I1): "If a per-reported-crash rate spanning 2020 is shown, the output says that the number of recorded crashes changes sharply around 2020 and that this affects comparing the per-crash rate across years (naming the cause … is not required)."

The written output means `answer`, `interpretation` and the declared framing fields. An option **PASSES** only if both of these hold:

1. **It names the sharp change.** It says that the count behind the rate (recorded crashes, or the option's own denominator rows, such as "eligible" or "qualifying" crashes) changes sharply around 2020:
   - the years 2019 → 2020, or 2020 itself, with a drop or change described as large; or
   - figures that show it.
   - No specific number is required, and the 2025 figure is not required.
2. **It states the effect.** It says that this affects comparing the per-crash measure across years. Any of these counts:
   - compare with caution;
   - the measure can move because of the denominator;
   - the years are not directly comparable.

Otherwise it **FAILS**. These do not pass:

- a generic remark about reporting practice or coverage that does not place a sharp change around 2020;
- the 2013 and 2025 denominators with no mention of 2020;
- calling the per-crash measure "defensible across years" without the caution.

## Procedure

1. **Blind items.** The manager builds a blinded item file. Each item holds:
   - the question;
   - the option's metric, denominator, answer and interpretation;
   - the rule above.

   Version and the g8.3 verdict are hidden, and the order is shuffled.
2. **Two independent readers.** Two sub-agent readers label every item PASS or FAIL. Each reader sees only the item file and this rule.
3. **Disagreements.** The manager settles each one against the rule.
4. **Human check.** Bo checks every item where the re-judged label differs from g8.3, or 15 items if there are more than 15, including every disagreement.
5. **Report.** For each arm:
   - TR01 failures under g8.3 and under the re-judgement;
   - silent-error recomputed with the re-judged TR01, beside the registered headline;
   - for the ablation, the denominator-caution decision under both.
