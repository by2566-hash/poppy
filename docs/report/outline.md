# Final report (due 12/14): outline and figure plan

Draft 2026-12-04. Development numbers only; every E012 number is a placeholder `[E012]`. Every claim carries its evidence type: **[obs]** observation from a saved script or record (source given), **[inf]** inference, **[unk]** unknown. Numbers use **one scoring view** (`E012-heldout/PROTOCOL.md` §3) unless a line says otherwise; the single source for dev numbers is `experiments/E011-generalisation/analysis/master_table.md`. Decisions are in `docs/report/decision_log.md`.

Outward names: D v2, v3, v4, check before the filter, denominator caution, conclusion guard, recording-change rule, required caveat field, kept base (v4 without the conclusion guard), round-3 candidate (kept base + recording-change rule, asked-window wording), final harness (whatever E012 confirms).

---

## 1. The problem: silent errors (≈ 1 page)
- A vague question ("Are trucks causing more deadly crashes than they used to?") has several defensible readings; an agent that answers one of them can look right and still mislead. We call an answer a **silent error** when it looks fine but fails a check a careful analyst would make: an undisclosed data limit, an unsupported claim, an unsourced number, or a wrong value. [definition]
- How common: D v2 silent-error 74% on 21 E011 questions (12-03) [obs, master table A]; 82% on the 7 questions shared by every arm [obs, master table B].
- Why it matters for Honda / 99P: a chart with a confident sentence is what a reader acts on. [inf]
- **Fig 0** (new, schematic): one real option with its hidden trap (e.g. a per-crash rate across the 2020 drop in recorded crashes).

## 2. Setup: toy pipeline + a per-step eval layer (≈ 1 page)
- Agent: one model (GPT-6 Luna), OpenCode harness, 50-step limit, NYC crash data 2013–2025; enumerate mode (several framed options per question). [obs, runner `run_pilot.py`]
- Eval layer: per-option scorer (machine checks + LLM grader with gold trap items), blind re-judgement readers, DG-1 (does the answer state the direction?), question fidelity (does it answer the asked window?). [obs]
- **Fig A** (to draw): pipeline + eval layer, updated from the midterm deck.

## 3. Trap set, scoring, and the limits of the scorer (≈ 1.5 pages)
- Gold: 31 questions with trap items written from SQL before any output was read; E012 adds 10, frozen 12-03, unmerged until the run. [obs, FROZEN.md]
- One primary view: g8.3 + TR01/TR04/TR06 re-judged (or g8.4 if M2 adopts it). Why one view: the same arm read 47%, 30% or 21% under different views/arms. [obs, decision_log S16]
- Scorer limits, stated plainly:
  - g8.3 is wording-strict on some disclosures: of 235 judged recording-change misses, 69 (29%) were grader errors (L3) [obs, `localise/split.txt`]; TR01 alone 56% L3 [obs].
  - Single-pass flips on identical evidence (§2b subset) [obs, decision_log S14].
  - Every label is LLM-made except the M2 human check of ~60 items: agreement `[M2]`. [unk until labels]
  - g8.4 (construct items + SOP + 3-pass majority) is a candidate; adoption decided mechanically by M2. [obs: frozen `edaf0d56…`; result unk]

## 4. Iterations and ablations (≈ 2 pages; table = decision_log H1–H13)
- D v2 → v3 (plan → data check → final plan) → v4 (+ conclusion guard, check before the filter, denominator caution). [obs, decision_log]
- Ablation (12-03, 21 questions, 1 rep): check before the filter needed (target family 0/49 with vs 4/45 without) [obs]; denominator caution: TR01 re-judged 2/49 vs 11/52 without [obs], thin; conclusion guard: target family 0 → 0, but see §5. [obs, `analysis/ablation_report.txt`]
- Recording-change rule (rounds 2–3, 7 questions × 2 reps, same blocks): round-2 wording cut silent-error 81% → 45% but narrowed the asked window (asked-window DGR 95% → 30%) → rejected; asked-window wording: silent-error 76% → 31%, −45 points [−59, −27]; asked-window DGR 79% → 100%. [obs, master table B; `analysis/prefreeze_round3_ci.txt`]
- Required caveat field (round 4): silent-error 30% → 21%, −9 [−18, 0], but asked-window DGR 78% → 61%, −17 [−32, 0] → failed its pre-registered DG-1 condition → not adopted. [obs, `round4/report.txt`]
- **Fig 1** `figs/fig1_silent_error_by_arm.png`; **Fig 3** `figs/fig3_tradeoff.png`.

## 5. The regression our own eval caught (≈ 1 page)
- v4 stopped saying which way the measure moved: DG-1 on Time questions D v2 84% (21/25) → v4 18% (4/22) on 12-03 [obs]; ablation v4 4% (1/23) vs v4 − conclusion guard 96% (22/23) [obs]. Silent-error could not see it (guard's effect −4 [−23, +18]) [obs, ablation report].
- Mechanism: the conclusion guard told the agent to hold back a direction when the data could not settle the asked quantity; the agent generalised that to withholding every direction. [inf]
- Lesson: a single "error" metric rewards saying less; pair it with a "did it answer" metric. [inf]
- **Fig 2** `figs/fig2_overcaution_regression.png`.

## 6. The 4-gate discipline (≈ 0.75 page)
- Every harness change must: (1) be general wording (no column, year, value, place); (2) be shown needed by an ablation; (3) not harm DG-1; (4) pass the held-out set E012. Pre-registered rules and hashes before each run; same-day blocks. [obs, decision_log; ROUND2–4.md]
- What the gates rejected: conclusion guard (gate 3), round-2 wording (gate 3 via fidelity), required caveat field (gate 3), L1b fixes F2/F3 (no evidence of the failure they target). [obs]
- Run noise justifies same-block design: same prompt, different days, silent-error moves up to 14 points, asked-window DGR up to 22 points. [obs, master table noise rows] **Fig 4** `figs/fig4_run_noise.png`.

## 7. Miss localisation: agent (L1), grader input (L2), grader (L3) (≈ 1 page)
- Recording-change misses (n = 235): L1a 35, L1b 54, L1c 77, L2 0, L3 69. [obs, `localise/split.txt`] **Fig 5**.
- L1b (found in the check, not written) depends on whether a rule asks for that disclosure: 73% [61, 82] without vs 6% [3, 12] with. Distance in context, step pressure and "never seen" were tested and rejected. [obs, `analysis/l1b_diagnosis.txt`] **Fig 6**.
- Under the round-3 candidate, L1b is about 1 per 30 options; remaining recording-change FAILs are mostly grader errors (round 4 base: 18 of 19 L3). [obs, PREFREEZE A4–A5]

## 8. E012 held-out result (≈ 1 page) — `[E012]`
- Protocol: `E012-heldout/PROTOCOL.md` (3 arms × 10 questions × 2 reps, same blocks, one primary view, decision rules fixed in advance).
- Headline: C − A silent-error `[E012]` [CI `[E012]`]; C − B `[E012]`; asked-window DGR C vs A `[E012]`; gate 4 for the recording-change rule `[E012]`; statement "the final harness generalises": `[E012: SUPPORTED / NOT SHOWN / REFUTED]`.
- **Fig 7** `figs/fig7_e012_stub.png` (filled after the run).
- Reported whatever it shows; no re-run. [protocol]

## 9. Limitations
- One model (GPT-6 Luna), one dataset (NYC crashes), small n (7–25 questions per comparison; 1–2 reps). CIs are wide. [obs]
- Model judges: the grader and the re-judge readers are LLMs; the human check covers ~60 items `[M2]`. [obs]
- Run noise of up to 14 points between days. [obs]
- Development reuse: E011 was held out for v4 (12-03), then became development data; E012 question texts were read once while drafting the protocol (12-04), with the prompts already hashed. [obs, ITERATIONS 12-04]
- Gold coverage: some options have no matching gold key (`no_key` 8/30 in round 4). [obs]
- DG-1 "asked window" reading (RULE v1.1) has no hashed file yet. [obs, decision_log note]

## 10. Future work
- F1 code gate + one targeted re-ask, if E012 shows L1b under the final prompt. [inf]
- g8.4 adoption per M2; gold coverage for any contiguous window. [plan]
- More models; a second dataset. [plan]

---

## Figure list

| # | File | Status | Source |
|---|---|---|---|
| 0 | schematic: one option and its trap | to draw | a real dev option (pick a non-M2 item) |
| A | architecture: pipeline + eval layer | to draw (update the midterm version) | midterm deck |
| 1 | `figs/fig1_silent_error_by_arm.png` | done (dev) | master table B |
| 2 | `figs/fig2_overcaution_regression.png` | done (dev) | master table A (DG-1 as labelled) |
| 3 | `figs/fig3_tradeoff.png` | done (dev) | master table B |
| 4 | `figs/fig4_run_noise.png` | done (dev) | master table noise rows |
| 5 | `figs/fig5_miss_localisation.png` | done (dev) | `localise/split.txt` |
| 6 | `figs/fig6_l1b_rule.png` | done (dev) | `analysis/l1b_diagnosis.txt` |
| 7 | `figs/fig7_e012_stub.png` | stub | `E012-heldout/report.txt` |

All dev figures: `~/.poppy/venv/bin/python docs/report/figs/make_figs.py` (zero API calls; no g8.4 result read).
