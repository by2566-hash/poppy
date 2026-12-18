#!/bin/bash
# One command after E012 is scored (PROTOCOL.md §7, S5 done -> experiments/E012-heldout/report.txt + report.json exist):
# regenerates the master table (dev + held-out section), every figure (fig 7 filled from report.json), the poster, and the
# poster/blog text with every E012 and M2 number filled in. Zero API calls. Nothing is committed.
#   bash docs/report/regenerate_all.sh                 # E012 for real
#   TEST=1 bash docs/report/regenerate_all.sh <dryrun report.json>   # test: outputs go to a temp folder, marked TEST
set -e
cd "$(dirname "$0")/../.." || exit 1
PY=~/.poppy/venv/bin/python
R=${1:-experiments/E012-heldout/report.json}
[ -f "$R" ] || { echo "STOP: $R missing (run experiments/E012-heldout/pipeline/report.py first)"; exit 2; }
if [ -n "$TEST" ]; then
  T=$(mktemp -d); export E012_ALLOW_DRYRUN=1 FIGS_OUT=$T/figs FIGS_DIR=$T/figs POSTER_OUT=$T/poster; FILL="--allow-dryrun --out $T"
  mkdir -p $T/figs $T/poster; echo "TEST mode: outputs in $T"
else
  FILL=""
fi
export E012_JSON="$R"
echo "== master table";  if [ -n "$TEST" ]; then $PY -c "
import sys; sys.path.insert(0,'experiments/E011-generalisation/analysis'); sys.path.insert(0,'experiments/E011-generalisation')
import master_table as M; open('$T/master_heldout.md','w').write('\n'.join(M.heldout()))"; else $PY experiments/E011-generalisation/analysis/master_table.py > /dev/null; fi
echo "== figures";       $PY docs/report/figs/make_figs.py | tail -7
echo "== poster";        $PY docs/report/poster/build_poster.py
echo "== poster + blog text"; $PY docs/report/fill_drafts.py "$R" $FILL
echo "== key scan of outputs: $(grep -rlE 'sk-(proj-)?[A-Za-z0-9_-]{20,}' ${T:-docs/report experiments/E011-generalisation/analysis} 2>/dev/null | wc -l | tr -d ' ') files"
echo "DONE"
