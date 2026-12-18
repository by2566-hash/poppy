# Task: research-backed fix for "found in the check but not written in the conclusion" (L1b)

Bo asked for this on 2026-12-04. It extends Part B of `docs/prompts/g84-and-round4-prompt.md`. Report to Bo in Chinese, keep the repo in English, and stop for Bo before any freeze or E012 run.

## Problem (observed, PREFREEZE 2b)
For recording change, 71% of judged misses are agent-side, mostly L1b: the agent's own check file shows the change, but the written answer and interpretation do not state it. Output is also unstable between reps. The required `data_caveats` field is one hypothesis only; do not assume it is the best fix.

## Step 1: diagnose before researching (about 30 min, zero API)
Read 8–10 L1b cases and 4–6 cases where the agent did write the caveat, matched by question. Then answer from the transcripts and event traces:
- When in the trajectory was the check done, and how far back from the writing step was it (in steps and tokens)?
- Was the check result ever re-read before the agent wrote the conclusion?
- Did the agent see the change and decide it was irrelevant, or did it never connect the change to the conclusion?
- Does the failure correlate with option count, context length or step-limit pressure?
Write the mechanism hypotheses down as falsifiable statements. The fix must target the mechanism the evidence supports.

## Step 2: research how strong practitioners solve this (use the `architecture-scout` skill, time-boxed about 1.5 h)
Look for primary and authoritative sources: Anthropic and OpenAI engineering guidance on agents, papers, and well-documented practice. Relevant patterns to check, not limited to these:
- forcing structured outputs or a required schema field vs prose instructions;
- a separate verify/critic step that checks the conclusion against the check artefacts (self-critique, CRITIC, "check-then-write" or a reviewer pass);
- re-injecting the check results into context right before the writing step (artefact hand-off, scratchpad/notes patterns, context engineering);
- checklists in final review, and claim-to-evidence traceability (each caveat cites the check row);
- deterministic guards: code that compares check findings with the written fields and forces a revision when a finding is not addressed;
- how data-analysis agents and analytics QA teams handle data-quality caveats in reports.
For each source, record what it shows, the evidence quality, and how well it fits our setup: one model (GPT-6 Luna), a step limit, cost, and the requirement for general wording.

Compare 2–3 candidate fixes plus the simplest baseline (`data_caveats` field), covering:
- the expected effect on L1b;
- the risks: over-caution or a DG-1 drop, longer outputs, step-limit hits, overfitting;
- the cost.
Every candidate must be general wording or general code. No question IDs or dataset-specific values.

## Step 3: test (this replaces the round-4 design if the research points elsewhere)
- Pre-register ROUND4.md (hash it before running) with:
  - the round-3 candidate as base;
  - at most 2 candidate fixes;
  - the same 7 dev questions, 2 reps each;
  - a smoke test first.
- Budget: the remaining 49 units in total. If 3 arms do not fit, cut to the best candidate.
- Primary outcomes:
  - L1b misses, using the localise script, falling in both reps;
  - TR04+TR06 failures, re-judged.
- Guards, all taken from the round-3 conditions:
  - DG-1 on the asked window;
  - no narrowing;
  - FACTOR not worse;
  - silent-error not worse;
  - step-limit hits ≤ base + 2;
  - report output length.
- Also report rep-to-rep variance per arm, because Bo is concerned about instability.

## Deliverable
Add an addendum to PREFREEZE.md covering:
- the diagnosis, with evidence;
- the research summary with sources, including what you adopted and rejected and why;
- the round-4 results against the pre-registered rules, with CIs;
- the recommended final fix and which of the 4 gates it has passed. E012 is the remaining gate.
Target 12/5. Bo's deadlines are poster/blog 12/7 and report 12/14. If time runs short, prefer one well-tested fix over several half-tested ones.

## Standing rules
- Do not touch the locked v4 prompt or g8.3.
- Do not open E012.
- The API key lives only in `.env`.
- No commits unless Bo asks.
- In outward material use the names "v4", "check before the filter", "denominator caution", "recording-change rule" and "required caveat field".
- Label every claim as an observation, an inference or unknown.
