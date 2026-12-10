#!/bin/bash
# E012 run (PROTOCOL.md §2). Start ONLY after PROTOCOL.md freeze steps F1-F6 are done and Bo has said go.
#   smoke: 3 units on E011 question TA05 (one per arm, label tag e012smoke, excluded), so no E012 output exists before the run;
#   main:  3 arms x 10 questions x 2 reps = 60 units, label tag e012, concurrency 3, all arms in the same rotated blocks;
#   infra: each unit that failed for infrastructure (rate limit, call error, or no tool call at all) is re-run once, logged.
# PRINT_ONLY=1 prints every command and runs nothing (used by the dry run).
cd "$(dirname "$0")/../.." || exit 1
PY=~/.poppy/venv/bin/python
X() { if [ -n "$PRINT_ONLY" ]; then echo "+ $*"; else eval "$@" 2>&1 | grep -vE "sk-|OPENAI_API_KEY" | tail -8; fi; }
if [ -z "$PRINT_ONLY" ]; then
  grep -q "^STATUS: FROZEN$" experiments/E012-heldout/PREREG.md 2>/dev/null || { echo "STOP: PREREG.md is not FROZEN (run pipeline/prereg_hashes.py --write after Bo's go)"; exit 2; }
  grep -q "\[fill" experiments/E012-heldout/PREREG.md && { echo "STOP: PREREG.md has [fill placeholders"; exit 2; }
  [ -f experiments/E012-heldout/metric-dg1/TRUTH_TABLE.md ] || { echo "STOP: frozen DG-1 truth table missing"; exit 2; }
  set -a; source .env; set +a
fi
export POPPY_MODEL=openai/gpt-6-luna PILOT_K=0 PILOT_STEPS=50 PILOT_CONCURRENCY=3
RUN=experiments/E007-pilot-prompts/run_pilot.py
echo "=== $(date '+%F %T') smoke (E011 TA05, one unit per arm)"
for V in v2 v2-plan4-CB v2-plan5-CBTW; do
  X "POPPY_EXP=E011-generalisation POPPY_QSET=experiments/E011-generalisation/questions.json POPPY_LABEL_TAG=e012smoke PILOT_QIDS=TA05 $PY $RUN D $V 1"
done
if [ -z "$PRINT_ONLY" ]; then
  bad=$($PY -c "
import json,glob
m=[json.load(open(f)) for f in glob.glob('../poppy-sandbox/E011/*-e012smoke/TA05-r1/meta.json')]
print(sum(1 for x in m if x['rate_limited'] or not x['complete'] or x['attempts']>1)+3-len(m))")
  echo "smoke problems: $bad"
  if [ "$bad" != "0" ]; then export PILOT_CONCURRENCY=1; echo "falling back to concurrency 1 (logged)"; fi
fi
export POPPY_EXP=E012-heldout POPPY_QSET=experiments/E012-heldout/questions.json POPPY_LABEL_TAG=e012
B1=TB01,TB02,TB03,TB04,TB05; B2=TB06,TB07,TJ01,TJ02,TJ03
run() { echo "=== $(date '+%F %T') rep $1 $2 $3"; X "PILOT_REPS=$1 PILOT_QIDS=$3 $PY $RUN D $2 2"; }
A=v2; B=v2-plan4-CB; C=v2-plan5-CBTW
# rotation: every arm takes each position (first, middle, last) at least once
run 1 $A $B1; run 1 $B $B1; run 1 $C $B1
run 1 $B $B2; run 1 $C $B2; run 1 $A $B2
run 2 $C $B1; run 2 $A $B1; run 2 $B $B1
run 2 $A $B2; run 2 $C $B2; run 2 $B $B2
echo "=== $(date '+%F %T') main done; infrastructure check"
if [ -n "$PRINT_ONLY" ]; then echo "+ (infra re-runs: one per failed unit, PILOT_QIDS=<q> PILOT_REPS=<rep>)"; exit 0; fi
$PY - <<'EOF' > /tmp/e012_infra.txt
import json, glob, os
for V in ("v2", "v2-plan4-CB", "v2-plan5-CBTW"):
    for q in [f"TB0{i}" for i in range(1, 8)] + [f"TJ0{i}" for i in range(1, 4)]:
        for rep in (1, 2):
            p = f"../poppy-sandbox/E012/D-{V}-kfree-openai-gpt-6-luna-e012/{q}-r{rep}/meta.json"
            m = json.load(open(p)) if os.path.exists(p) else None
            if m is None or m.get("rate_limited") or m.get("errors") or not m.get("tool_calls"):
                print(V, q, rep)
EOF
while read V q rep; do
  echo "=== $(date '+%F %T') INFRA RE-RUN (once): $V $q r$rep" | tee -a experiments/E012-heldout/infra_reruns.log
  X "PILOT_REPS=$rep PILOT_QIDS=$q $PY $RUN D $V 2"
done < /tmp/e012_infra.txt
echo "=== $(date '+%F %T') DONE ($(wc -l < /tmp/e012_infra.txt | tr -d ' ') infra re-runs)"
