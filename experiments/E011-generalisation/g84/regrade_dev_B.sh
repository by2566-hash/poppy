#!/bin/bash
# g8.4 regrade, part B: the six earlier development arms (headline questions), 2 workers while round 4 runs.
cd "$(dirname "$0")/../../.." || exit 1
set -a; source .env; set +a
export POPPY_MODEL=openai/gpt-6-luna
PY=~/.poppy/venv/bin/python
HEADRUNS=$(python3 -c "
import sys; sys.path.insert(0,'experiments/E011-generalisation')
from headline import HEAD; print(' '.join(f'{q}-r{r}' for q in HEAD for r in (1,2,3)))")
echo "=== $(date '+%F %T') start"
for L in D-v2-plan4-CB-kfree-openai-gpt-6-luna-1204r3 D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r3 \
         D-v2-plan4-CB-kfree-openai-gpt-6-luna-1204r2 D-v2-plan5-CBT-kfree-openai-gpt-6-luna-1204r2 \
         D-v2-kfree-openai-gpt-6-luna-1203 D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1203; do
  $PY scripts/score_runs_g84.py E011-generalisation $L --workers ${W:-2} --only $HEADRUNS 2>&1 | grep -vE "sk-|OPENAI_API_KEY" | grep -E "^g8.4|^wrote|Error|Traceback"
done
echo "=== $(date '+%F %T') DONE"
