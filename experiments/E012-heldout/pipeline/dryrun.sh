#!/bin/bash
# E012 scoring pipeline dry run on dev data (PROTOCOL.md §6). No model run. Grader calls: pass 2 on 3 runs only (cap 10).
# Uses three dev arms that share 7 questions (D v2 12-03; kept base and final candidate, round 3) as stand-ins for A, B, C:
#   collect -> score g8.3 pass 1 (from records) -> compare with the E011 sheets -> pass 2 (3 runs) -> g8.4 (records only)
#   -> build items -> stand-in readers -> finalize -> report (g8.3 branch shown, before any g8.4 sheet exists)
#   -> g8.4 from records -> report (g8.4 branch, sealed, never shown) -> run script printed -> gold-merge test.
# Scratch locations (deleted at the end unless KEEP=1): ../poppy-sandbox/E012dryrun (symlinks), experiments/E012dryrun.
set -e
cd "$(dirname "$0")/../../.." || exit 1
PY=~/.poppy/venv/bin/python
export E012_MODE=dryrun E012_HIDE_G84=1 E012_DRYRUN_MIXED=${E012_DRYRUN_MIXED:-TA16}
SB=../poppy-sandbox/E012dryrun; EXPD=experiments/E012dryrun; E11=experiments/E011-generalisation
SEAL=${SEAL:-/tmp/e012_dryrun_SEALED_g84_report.txt}
LABS="D-v2-kfree-openai-gpt-6-luna-1203 D-v2-plan4-CB-kfree-openai-gpt-6-luna-1204r3 D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r3"
QS="TA03 TA04 TA05 TA14 TA16 TI01 TI03"
step() { echo; echo "=== $(date '+%T') $*"; }
[ -e "$SB" ] || [ -e "$EXPD" ] && { echo "STOP: $SB or $EXPD exists; remove it first"; exit 2; }

step "1. stand-in sandbox (symlinks to the E011 runs, 7 questions)"
for L in $LABS; do mkdir -p "$SB/$L"; for q in $QS; do for d in ../poppy-sandbox/E011/$L/$q-r*; do ln -s "$(cd "$d" && pwd)" "$SB/$L/$(basename "$d")"; done; done; done
ls "$SB"/*/ | grep -c -- "-r" | xargs echo "linked runs:"

step "2. collect (scripts/collect_runs.py, POPPY_EXP=E012dryrun)"
for L in $LABS; do POPPY_EXP=E012dryrun python3 scripts/collect_runs.py "$L" | grep -E "run\(s\)|skip"; done

step "3. copy existing grader records (g8.3 pass 1, g8.4) so no fresh call is needed"
for L in $LABS; do for r in "$EXPD/results/$L"/*-r*; do
  src="$E11/results/$L/$(basename "$r")/grader"; mkdir -p "$r/grader"
  for g in g8.3-p1 g8.4-p1 g8.4-p2 g8.4-p3; do [ -d "$src/$g" ] && cp -R "$src/$g" "$r/grader/"; done; done; done

step "4. g8.3 pass 1 through pipeline/score.py (fresh-call cap 0)"
set -a; source .env; set +a; export POPPY_MODEL=openai/gpt-6-luna
$PY experiments/E012-heldout/pipeline/score.py --pass 1 --max-calls 0 | grep -E "^==|grader calls|wrote"

step "5. pass-1 sheets equal the E011 sheets (machine + grader verdict columns)"
$PY - <<'EOF'
import csv
E11, D = "experiments/E011-generalisation/results", "experiments/E012dryrun/results"
QS = {"TA03", "TA04", "TA05", "TA14", "TA16", "TI01", "TI03"}
bad = 0
for L in ("D-v2-kfree-openai-gpt-6-luna-1203", "D-v2-plan4-CB-kfree-openai-gpt-6-luna-1204r3", "D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r3"):
    a = {(r["q"], r["rep"], r["option"]): r for r in csv.DictReader(open(f"{E11}/{L}/scores.csv")) if r["q"] in QS}
    b = {(r["q"], r["rep"], r["option"]): r for r in csv.DictReader(open(f"{D}/{L}/scores.csv"))}
    cols = [c for c in next(iter(a.values())) if c.startswith("m_") or c in ("gold_match", "unsourced_numbers", "n_numbers")]
    diff = [(k, c) for k in a for c in cols if a[k].get(c, "") != b.get(k, {}).get(c, "")]
    bad += len(diff) + (set(a) != set(b))
    print(f"{L[5:30]}: rows {len(a)} vs {len(b)}; differing cells {len(diff)} {diff[:5]}")
print("IDENTICAL" if not bad else "DIFFERENCES FOUND")
EOF

step "6. g8.3 pass 2 on TI03-r1 of every arm (fresh calls, cap 10; SKIP_P2=1 skips it)"
[ -z "$SKIP_P2" ] && $PY experiments/E012-heldout/pipeline/score.py --pass 2 --only TI03-r1 --max-calls 10 | grep -E "^==|grader calls|wrote|rebuilt" || echo "skipped"

step "8. build items, stand-in readers, finalize (expect 4 open), settle, finalize (expect ALL SETTLED)"
$PY experiments/E012-heldout/pipeline/build_items.py
$PY experiments/E012-heldout/pipeline/dryrun_readers.py
python3 experiments/E012-heldout/pipeline/finalize.py | tail -1
cp "$EXPD/judging/settled.dryrun.json" "$EXPD/judging/settled.json"
python3 experiments/E012-heldout/pipeline/finalize.py | tail -1

step "9. report, g8.3 + re-judge branch (dev numbers, shown)"
$PY experiments/E012-heldout/pipeline/report.py --scorer g83rj
step "9b. report, g8.3 branch with TR01 reverted (code path only)"
$PY experiments/E012-heldout/pipeline/report.py --scorer g83rj --revert TR01 --out /tmp/e012_dryrun_revert.txt --seal
step "7. g8.4 (3 passes) from records only; any fresh call stops the run; output sheets not shown"
$PY - <<'EOF'
import sys
sys.path.insert(0, "scripts"); sys.path.insert(0, "experiments/E006-mimo-screen")
import run_screen
def refuse(*a, **k): raise SystemExit("dry run: g8.4 would make a fresh call (record mismatch)")
run_screen.call_model = refuse
import score_runs_g84 as g
for L in ("D-v2-kfree-openai-gpt-6-luna-1203", "D-v2-plan4-CB-kfree-openai-gpt-6-luna-1204r3", "D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r3"):
    g.run("E012dryrun", L, 3)
EOF

step "10. report, g8.4 branch (SEALED: g8.4 results stay unseen until Bo's M2 labels are in)"
$PY experiments/E012-heldout/pipeline/report.py --scorer g84 --out "$SEAL" --seal
grep -c "Traceback" "$SEAL" | xargs echo "Traceback lines in sealed report:"; grep -c "GATE 4\|STATEMENT" "$SEAL" | xargs echo "decision lines present:"

step "11. E012 run script, print-only"
bash -n experiments/E012-heldout/run_e012.sh && echo "syntax OK"
PRINT_ONLY=1 bash experiments/E012-heldout/run_e012.sh | grep -c "^+ " | xargs echo "commands printed:"

step "12. gold-merge test (copies, dev gold only)"
python3 experiments/E012-heldout/pipeline/test_merge_gold.py | tail -1

if [ -z "$KEEP" ]; then
  step "cleanup"; cp "$EXPD/report.txt" experiments/E012-heldout/pipeline/dryrun_report.txt
  cp "$EXPD/report.json" experiments/E012-heldout/pipeline/dryrun_report.json; rm -f "$SEAL" "${SEAL%.txt}.json" /tmp/e012_dryrun_revert.txt /tmp/e012_dryrun_revert.json; rm -rf "$EXPD" "$SB"; echo "removed $EXPD and $SB (the dry-run report is kept in pipeline/dryrun_report.txt)"
fi
echo "=== $(date '+%T') DRY RUN DONE"
