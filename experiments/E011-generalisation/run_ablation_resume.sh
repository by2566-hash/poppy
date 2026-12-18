#!/bin/bash
# E011 ablation, resume after the pause of 2026-12-03 15:20 (ABLATION.md; ITERATIONS 2026-12-03 "ablation paused").
# Bo: the remaining units are resumed and finished the same day (12-03), so the label stays -1203abl and only the
# units that have not run are run. Done before the pause: block 0 (TA02-TA06) all five arms; block 1 (TA07-TA10) v4 and
# v4-A. Remaining: block 1 for the other three arms (same rotation as the original driver), then blocks 2-4.
# Run from anywhere:  bash experiments/E011-generalisation/run_ablation_resume.sh > <log> 2>&1
cd "$(dirname "$0")/../.." || exit 1
set -a; source .env; set +a
export POPPY_MODEL=openai/gpt-6-luna PILOT_K=0 PILOT_STEPS=50 PILOT_CONCURRENCY=1 POPPY_LABEL_TAG=1203abl \
       POPPY_EXP=E011-generalisation POPPY_QSET=experiments/E011-generalisation/questions.json
PY=~/.poppy/venv/bin/python
SB=../poppy-sandbox/E011
arms=(v2-plan2 v2-plan4-ACB v2-plan4-CB v2-plan4-AB v2-plan4-AC)
blocks=("TA02,TA03,TA04,TA05,TA06" "TA07,TA08,TA09,TA10" "TA12,TA13,TA14,TA15" "TA16,TA17,TA20,TI01" "TI02,TI03,TI04,TI05")
echo "=== $(date '+%F %T') resume (label tag 1203abl)"
for i in 1 2 3 4; do
  for j in 0 1 2 3 4; do
    v=${arms[$(( (i + j) % 5 ))]}
    # skip a unit whose sandbox already has meta.json (finished before the pause); never rerun or overwrite it
    todo=$(for q in ${blocks[$i]//,/ }; do [ -f "$SB/D-$v-kfree-openai-gpt-6-luna-1203abl/$q-r1/meta.json" ] || printf "%s," "$q"; done)
    todo=${todo%,}
    if [ -z "$todo" ]; then echo "=== block $i $v: already done, skipped"; continue; fi
    echo "=== $(date '+%F %T') block $i $v $todo"
    PILOT_QIDS=$todo $PY experiments/E007-pilot-prompts/run_pilot.py D $v 1 2>&1 | grep -vE "sk-|OPENAI_API_KEY" | tail -8
  done
done
echo "=== $(date '+%F %T') DONE"
