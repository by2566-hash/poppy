#!/bin/bash
# E011 round 2 smoke test (ROUND2.md "Runs"): 3 units of the kept base at concurrency 3, tag 1204r2smoke; excluded from analysis.
cd "$(dirname "$0")/../.." || exit 1
set -a; source .env; set +a
export POPPY_MODEL=openai/gpt-6-luna PILOT_K=0 PILOT_STEPS=50 PILOT_CONCURRENCY=3 POPPY_LABEL_TAG=1204r2smoke \
       POPPY_EXP=E011-generalisation POPPY_QSET=experiments/E011-generalisation/questions.json
echo "=== $(date '+%F %T') smoke start"
PILOT_QIDS=TA05,TI01,TI03 ~/.poppy/venv/bin/python experiments/E007-pilot-prompts/run_pilot.py D v2-plan4-CB 1 2>&1 | grep -vE "sk-|OPENAI_API_KEY" | tail -15
echo "=== $(date '+%F %T') DONE"
