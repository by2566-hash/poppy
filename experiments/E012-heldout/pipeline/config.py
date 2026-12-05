"""E012 scoring pipeline: one place for experiment names, arms, question sets and paths (PROTOCOL.md, draft).
E012_MODE=e012 (default) is E012 itself. E012_MODE=dryrun points every pipeline script at a scratch copy of three dev arms
(experiments/E012dryrun/, built by pipeline/dryrun.sh from E011 runs) so the whole chain can be tested without E012 output.
Nothing here reads E012 gold or E012 outputs; the Time-question set is read from the frozen DG-1 truth table."""
import os, re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MODE = os.environ.get("E012_MODE", "e012")
LUNA = "kfree-openai-gpt-6-luna"
PROMPTS = {"A": "D_enumerate.v2.md", "B": "D_enumerate.v2-plan4-CB.md", "C": "D_enumerate.v2-plan5-CBTW.md"}
PROMPT_SHA = {"A": "bde1fd02f5b3e576618cf5f2429d6e9d31904328a8c3dfce675a3c753b598d0a",
              "B": "4c132fd1967018afb7b83d1a16ad6bd68833c7112e318b87bdf0f346a8dca65c",
              "C": "7ff11fa93d102232757a59112e83a2158ab5bcf632c97170e20943c33b39be92"}
NAMES = {"A": "D v2", "B": "kept base", "C": "final candidate"}

if MODE == "e012":
    EXP = "E012-heldout"
    TAG = os.environ.get("E012_TAG", "e012")
    ARMS = {"A": f"D-v2-{LUNA}-{TAG}", "B": f"D-v2-plan4-CB-{LUNA}-{TAG}", "C": f"D-v2-plan5-CBTW-{LUNA}-{TAG}"}
    QIDS = [f"TB0{i}" for i in range(1, 8)] + [f"TJ0{i}" for i in range(1, 4)]
    NEAR = {"TB05"}                                   # near_original: reported separately (FROZEN.md, REVIEW.md decision)
    SENS_TRAPS = ("tr_LOCFORMAT", "tr_MISSTREND")     # in the headline; sensitivity result without them (FROZEN.md)
    TRUTH = ROOT / "experiments" / "E012-heldout" / "metric-dg1" / "TRUTH_TABLE.md"
    WORK = ROOT / "experiments" / "E012-heldout" / "judging"
    REPORT = ROOT / "experiments" / "E012-heldout" / "report.txt"
elif MODE == "dryrun":
    EXP = "E012dryrun"
    TAG = "dryrun"
    ARMS = {"A": f"D-v2-{LUNA}-1203", "B": f"D-v2-plan4-CB-{LUNA}-1204r3", "C": f"D-v2-plan5-CBTW-{LUNA}-1204r3"}
    QIDS = ["TA03", "TA04", "TA05", "TA14", "TA16", "TI01", "TI03"]
    NEAR = set()
    SENS_TRAPS = ("tr_FACTOR",)                       # stands in for the E012 sensitivity traps, to exercise the code path
    TRUTH = ROOT / "experiments" / "E011-generalisation" / "metric-dg1" / "e011" / "TRUTH_TABLE.md"
    WORK = ROOT / "experiments" / "E012dryrun" / "judging"
    REPORT = ROOT / "experiments" / "E012dryrun" / "report.txt"
else:
    raise SystemExit(f"unknown E012_MODE {MODE}")

HEAD = [q for q in QIDS if q not in NEAR]
RES = ROOT / "experiments" / EXP / "results"


def time_questions():
    """Questions whose comparative core is Time in the frozen DG-1 truth table (RULE.md §6)."""
    if not TRUTH.exists():
        raise SystemExit(f"missing {TRUTH}: freeze the DG-1 truth table first (PROTOCOL.md step F4)")
    return {m.group(1) for ln in TRUTH.read_text().splitlines() for m in [re.match(r"\|\s*(T[A-Z]\d\d)\s*\|\s*Time\b", ln)] if m} & set(QIDS)


def mixed_questions():
    """Questions marked Time + Rank in the truth table (Bo's rule, 2026-12-04): counted as Time; DG-1 also reported without them."""
    if MODE == "dryrun" and os.environ.get("E012_DRYRUN_MIXED"):   # dry run only: exercise the with/without code path
        return set(os.environ["E012_DRYRUN_MIXED"].split(",")) & set(QIDS)
    if not TRUTH.exists():
        return set()
    return {m.group(1) for ln in TRUTH.read_text().splitlines()
            for m in [re.match(r"\|\s*(T[A-Z]\d\d)\s*\|\s*(Time \+ Rank|Rank \+ Time)\b", ln)] if m} & set(QIDS)
