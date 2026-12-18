#!/bin/bash
# g8.4 regrade of development arms, headline questions only (PREFREEZE addendum): E011 D v2 / v4 (1203), rounds 2-4.
# Round-4 arms are graded in both views: plain (scores_g84.csv) and field visible (scores_g84_dc.csv).
cd "$(dirname "$0")/../../.." || exit 1
set -a; source .env; set +a
export POPPY_MODEL=openai/gpt-6-luna
PY=~/.poppy/venv/bin/python
HEADRUNS=$(python3 -c "
import sys; sys.path.insert(0,'experiments/E011-generalisation')
from headline import HEAD; print(' '.join(f'{q}-r{r}' for q in HEAD for r in (1,2,3)))")
G="$PY scripts/score_runs_g84.py E011-generalisation"
echo "=== $(date '+%F %T') start"
R=experiments/E011-generalisation/results
B4=D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r4; F4=D-v2-plan6-CBTWdc-kfree-openai-gpt-6-luna-1204r4
$G $B4 --workers 3 --only $HEADRUNS 2>&1 | grep -vE "sk-|OPENAI_API_KEY" | grep -E "^g8.4|^wrote|Error|Traceback"
cp $R/$B4/scores_g84.csv $R/$B4/scores_g84_dc.csv   # base options have no field: the field-visible prompt is identical
$G $F4 --workers 3 --only $HEADRUNS 2>&1 | grep -vE "sk-|OPENAI_API_KEY" | grep -E "^g8.4|^wrote|Error|Traceback"
$G $F4 --workers 3 --only $HEADRUNS --field data_caveats --out scores_g84_dc.csv 2>&1 | grep -vE "sk-|OPENAI_API_KEY" | grep -E "^g8.4|^wrote|Error|Traceback"
# part B (earlier arms): regrade_dev_B.sh
echo "=== $(date '+%F %T') DONE"
