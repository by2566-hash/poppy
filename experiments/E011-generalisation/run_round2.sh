#!/bin/bash
# E011 round 2 main run (ROUND2.md, frozen 2026-12-04): kept base (v2-plan4-CB) vs + recording-change rule (v2-plan5-CBT),
# 7 questions x 2 reps, concurrency 3 (smoke test 1204r2smoke clean: 3/3 complete, no rate limits or retries).
# Blocks: 1 = TA03,TA04,TA05,TA14; 2 = TA16,TI01,TI03. Arm order alternates within blocks and between reps; rep 2 after rep 1.
cd "$(dirname "$0")/../.." || exit 1
set -a; source .env; set +a
export POPPY_MODEL=openai/gpt-6-luna PILOT_K=0 PILOT_STEPS=50 PILOT_CONCURRENCY=3 POPPY_LABEL_TAG=1204r2 \
       POPPY_EXP=E011-generalisation POPPY_QSET=experiments/E011-generalisation/questions.json
B1=TA03,TA04,TA05,TA14; B2=TA16,TI01,TI03
run() { echo "=== $(date '+%F %T') rep $1 $2 $3"
  PILOT_REPS=$1 PILOT_QIDS=$3 ~/.poppy/venv/bin/python experiments/E007-pilot-prompts/run_pilot.py D $2 2 2>&1 | grep -vE "sk-|OPENAI_API_KEY" | tail -8; }
run 1 v2-plan4-CB  $B1; run 1 v2-plan5-CBT $B1
run 1 v2-plan5-CBT $B2; run 1 v2-plan4-CB  $B2
run 2 v2-plan5-CBT $B1; run 2 v2-plan4-CB  $B1
run 2 v2-plan4-CB  $B2; run 2 v2-plan5-CBT $B2
echo "=== $(date '+%F %T') DONE"
