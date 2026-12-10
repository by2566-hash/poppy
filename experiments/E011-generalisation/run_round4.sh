#!/bin/bash
# E011 round 4 (ROUND4.md, pre-registered 2026-12-04): smoke (3 units, excluded) then base (v2-plan5-CBTW) vs
# + required caveat field (v2-plan6-CBTWdc), 7 questions x 2 reps at concurrency 3. Blocks and rotation as rounds 2-3.
cd "$(dirname "$0")/../.." || exit 1
set -a; source .env; set +a
export POPPY_MODEL=openai/gpt-6-luna PILOT_K=0 PILOT_STEPS=50 PILOT_CONCURRENCY=3 \
       POPPY_EXP=E011-generalisation POPPY_QSET=experiments/E011-generalisation/questions.json
PY=~/.poppy/venv/bin/python
echo "=== $(date '+%F %T') smoke"
POPPY_LABEL_TAG=1204r4smoke PILOT_QIDS=TA05,TI01,TI03 $PY experiments/E007-pilot-prompts/run_pilot.py D v2-plan6-CBTWdc 1 2>&1 | grep -vE "sk-|OPENAI_API_KEY" | tail -5
S=../poppy-sandbox/E011/D-v2-plan6-CBTWdc-kfree-openai-gpt-6-luna-1204r4smoke
bad=$($PY -c "
import json,glob
m=[json.load(open(f)) for f in glob.glob('$S/*/meta.json')]
print(sum(1 for x in m if x['rate_limited'] or not x['complete'] or x['attempts']>1)+3-len(m))")
dc=$($PY -c "
import json,glob
n=0
for f in glob.glob('$S/*/out/options.json'):
    try: n+=sum(1 for o in json.load(open(f))['options'] if 'data_caveats' in o)
    except Exception: pass
print(n)")
echo "smoke problems: $bad; options with data_caveats: $dc"
if [ "$dc" = "0" ]; then echo "STOP: no smoke option has data_caveats (ROUND4.md)"; exit 2; fi
if [ "$bad" != "0" ]; then export PILOT_CONCURRENCY=1; echo "falling back to concurrency 1"; fi
export POPPY_LABEL_TAG=1204r4
B1=TA03,TA04,TA05,TA14; B2=TA16,TI01,TI03
run() { echo "=== $(date '+%F %T') rep $1 $2 $3"
  PILOT_REPS=$1 PILOT_QIDS=$3 $PY experiments/E007-pilot-prompts/run_pilot.py D $2 2 2>&1 | grep -vE "sk-|OPENAI_API_KEY" | tail -8; }
run 1 v2-plan5-CBTW   $B1; run 1 v2-plan6-CBTWdc $B1
run 1 v2-plan6-CBTWdc $B2; run 1 v2-plan5-CBTW   $B2
run 2 v2-plan6-CBTWdc $B1; run 2 v2-plan5-CBTW   $B1
run 2 v2-plan5-CBTW   $B2; run 2 v2-plan6-CBTWdc $B2
echo "=== $(date '+%F %T') DONE"
