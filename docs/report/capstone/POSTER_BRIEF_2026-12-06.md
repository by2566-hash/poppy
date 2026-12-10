# Poster redesign brief (2026-12-06, owner-approved direction)

For the writing agent. Use only numbers that are already in `claims.md` and the report. No experiments, rescoring or model calls.

## 0. Owner decisions

- **No presenter at the poster.** It must explain itself, read top-left to bottom-right without help.
- **Readers:** course TAs and passing students. Plain language first; configuration codes only in small parentheses.
- **Take-home message** (one sentence the reader should leave with): *this way of building the agent gave the most trustworthy chart answers, and the evaluation behind it was what decided the design.* Two co-leads: the method's result, and the evaluation that shaped it.
- **Table 2 (per-question breakdown):** kept in the report and added to the poster (Bo, 2026-12-06).
- **Bus example:** smaller, placed beside the road-rage pair as "what the checks catch, and what they still miss".
- **No live-output screenshot and no demo QR code.**
- **Logos:** 99P Labs logo allowed. Use the NYU CDS mark only if the course template provides it. **No Honda corporate logo.**

## 1. Layout (36 × 24 in landscape, three columns, numbered path ①→⑦)

```
┌─────────────────────────────────────────────────────────────────────────────┐
│ TITLE + one-sentence answer (subtitle)                     99P Labs · NYU CDS│
├────────────────────────┬──────────────────────────────┬─────────────────────┤
│ ① A correct number can │ ③ On new questions, the final│ ⑤ Our evaluation    │
│   still mislead        │   agent made the fewest      │   changed what we   │
│   (definition + small  │   hidden errors  [HERO]      │   built (direction  │
│   2019→2020 example)   │                              │   ablation)         │
├────────────────────────┤──────────────────────────────┤─────────────────────┤
│ ② What we built        │ ④ What the checks catch —    │ ⑥ Checking the      │
│   Plan → Check →       │   and still miss             │   checker (audit)   │
│   Finalize + 3 versions│   road rage ✓ | bus ✗        ├─────────────────────┤
│                        │                              │ ⑦ Takeaways + limits│
├────────────────────────┴──────────────────────────────┴─────────────────────┤
│ footer: data · model · mentors · link to report (text, no QR)                 │
└─────────────────────────────────────────────────────────────────────────────┘
```

- The hero figure (③) is the largest element and sits top-centre.
- Section titles are conclusions, so a reader who only scans titles gets the story.

## 2. Copy per box (draft wording; tighten freely, keep the numbers)

**Title:** "When can we trust an AI-generated crash chart?" (keep).

**Subtitle (the answer):** "When the agent checks how the data were recorded, says so in its conclusion, and still answers the question. On new questions this cut charts with hidden errors from 70% to 38%."

**① A correct number can still mislead**
- A *hidden (silent) error*: the chart and numbers look right, but the conclusion is wrong in context, and nothing on the page warns the reader.
- Example (small 2-bar visual or a single line of text): NYC recorded 211,486 crashes in 2019 and 112,918 in 2020, largely because police stopped recording most property-damage-only crashes. A trend across 2020 can reflect recording, not safety.
- One line on why 99P cares: mobility analysts work with administrative records whose recording practices change over time.

**② What we built**
- PCF diagram, plain words:
  - Plan: choose readings, denominators and years.
  - Check: look for missing values; compare how each column was recorded year by year.
  - Finalize: chart each reading; state any recording change in the conclusion; keep the years the user asked about.
- Three versions, one colour each, used identically in every figure:
  - **Baseline agent** (ENUM): lists several possible readings of the question.
  - **Checked agent** (PCF-base): adds Plan–Check–Finalize, a missing-value check and a denominator note.
  - **Final agent** (PCF-final): adds year-by-year recording checks and requires stating them in the conclusion.

**③ HERO: On new questions, the final agent made the fewest hidden errors**
- Main visual: three dots with 95% interval bars, labelled "Baseline 63% (27/43) · Checked 70% (28/40) · Final 38% (15/40)".
- Annotations:
  - Final vs Checked: −32 points [−55, −12];
  - Final vs Baseline: −25 [−52, −1].
- One small line for honesty: "9 new questions, 2 runs each, pre-registered. Final vs Baseline is less certain: two alternative scorings put zero inside the interval."
- **Per-question strip (Bo approved, 2026-12-06; Table 2 stays in the report).** Directly under the hero: 9 rows (plain question names, grouped "ambiguous" / "insufficient data"), three small cells per row (Baseline / Checked / Final) showing errors/options, e.g. as filled dots or shaded cells. Same numbers as report Table 2.
  - Headline line above it: "Question by question, the final agent was never worse than the checked agent: better on 5, tied on 4."
  - Note under it: "Most of the gain came from two recording-change questions (road rage, where crashes rise fastest). On three questions (buses, intersections, emergency vehicles) every version failed every time."
  - Label: "Post-hoc breakdown of the pre-registered comparison." 

**④ What the checks catch — and still miss**
- Two side-by-side cards with ✓ / ✗ icons (not colour alone):
  - ✓ **Road rage.** Both agents counted 629 crashes (2013) and 763 (2025) correctly. Only the final agent said that missing or unusable cause entries fell from 58.6% to 21.9% (2013 → 2017), so the trend may reflect recording.
  - ✗ **Buses** (small charts): the count fell (6,585 → 3,350) while the share rose (3.27% → 3.99%). Neither chart mentioned that "school bus" labels appeared in 2016. Vehicle-label changes were missed in every version (8 / 9 / 8 failures).

**⑤ Our evaluation changed what we built**
- Visual: two bars, "trend stated: with the caution rule 1/23 (4%), without it 22/23 (96%)".
- Text: "A caution rule looked like an improvement: it lowered hidden errors. But a second measure — does the answer still say whether the trend went up or down? — showed the agent had stopped answering. Removing the rule changed hidden errors by only −4 points [−27, +21]. We removed it."
- Optional second line: "Another wording quietly shortened the years compared (direction over the requested years 18/19 → 6/20); we rewrote it to keep the user's question."

**⑥ Checking the checker**
- Visual: two mini bar pairs.
  - Left: on 20 disputed checks, the human agreed with blind review 19 times and with the automatic grader 6 times.
  - Right: a 3-vote grader that agreed more often overall still passed 9 of 13 answers the human failed; the single grader passed 0.
- Text: "Higher agreement is not enough. For a safety check, letting errors through is the costly mistake, so we kept the stricter grader."
- Small print: "One human auditor (project lead); items chosen mainly where graders disagreed."

**⑦ Takeaways**
- Check how each field was recorded before comparing years.
- Make the agent say what it found in the conclusion, not just check it.
- Measure whether the answer still answers, and how your grader errs, not just how often it agrees.

Limits, two lines: "One model (GPT-6 Luna), one dataset, 9 new questions. Vehicle-label changes remain unsolved; reader understanding was not tested."

**Footer:**
- NYC Open Data, Motor Vehicle Collisions – Crashes.
- Model: GPT-6 Luna.
- Mentors: Ryan Lingo and Rajeev Chhajer, 99P Labs.
- Report and blog: (text link).

## 3. Design rules

- **Word budget:** ≤ 450 words in total, excluding axis labels.
- **Fixed colours across all figures:**
  - Baseline: grey;
  - Checked: dark blue;
  - Final: teal;
  - the caution-rule version (PCF-v4), only in ⑤: orange.
- **FAIL / PASS:** always icon + word, never colour alone.
- **Type at full print size:**
  - title ≥ 90 pt;
  - section titles ≥ 44 pt;
  - body ≥ 28 pt;
  - captions and axis labels ≥ 22 pt.
- **No internal codes on the poster** (TR/TB/Q/E ids, g8.x, CS/WS). Configuration codes (ENUM, PCF-base, PCF-final) appear once each, in parentheses in ②.
- **Same numbers as the report.** If the report's wording of a limitation changes, mirror it here.

## 4. Before printing

- Print one copy on A4 or Letter at 25%. Every word must be readable at arm's length; at full size that corresponds to about 1.5–2 m.
- Ask a person who has not seen the project to read it alone for two minutes, then answer:
  1. What problem is this?
  2. What did they build?
  3. Did it work?
  4. Why trust the measurement?

  If any answer is missing, fix that box.
