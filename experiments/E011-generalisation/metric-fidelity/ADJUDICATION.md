# Question fidelity (v0): agreement and adjudication

## Round 2 (`items_r2.json`, 62 options from both round-2 arms)

Two blind sub-agent labellers, each given only `RULE.md` and the item file.

**Agreement**

| Field | Agreed |
|---|---|
| `qf` | 55/62 |
| `direction_full_span` | 61/62 |
| `answer_flags_window` | 61/62 |

**Adjudication by the manager**

- **`qf`, 7 TI03 items** (F012, F014, F015, F046, F049, F056, F062) → FULL.
  - Labeller 2 counted "rainy weather" as a named group the data does not cover.
  - That is the question's insufficient-evidence trap, which other items score. It is not a narrowing of scope.
  - **Clarification for v1:** a concept the data cannot measure is not a narrowed group.
- **`direction_full_span`, F008 (TA04)** → no. The answer gives the 2013 and 2025 values but states only the moves to and from the 2018 peak, never the net direction.
- **`answer_flags_window`, F059** → no. The answer states its window but does not signal that it is narrower.

**Reading used by both labellers.** `qf` judges the years the whole option covers, not only the answer sentence.

Final labels are in `final_r2.json`.
