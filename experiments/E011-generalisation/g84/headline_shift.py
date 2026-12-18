"""How far the headline numbers move under g8.4 (PREFREEZE addendum A2). Zero API calls. Headline questions only.
Per arm: silent-error under g8.3 (single pass, scores.csv) and under g8.4 (majority of 3, scores_g84.csv; human columns
such as h_gold copied from scores.csv), failing options per trap family, and g8.4's pass-to-pass flip rate on trap items.
usage: ~/.poppy/venv/bin/python experiments/E011-generalisation/g84/headline_shift.py"""
import csv, sys
from collections import Counter
from pathlib import Path
E = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(E.parents[1] / "scripts")); sys.path.insert(0, str(E))
import score_runs as s, headline
from headline import HEAD
ARMS = ["D-v2-kfree-openai-gpt-6-luna-1203", "D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1203",
        "D-v2-plan4-CB-kfree-openai-gpt-6-luna-1204r2", "D-v2-plan5-CBT-kfree-openai-gpt-6-luna-1204r2",
        "D-v2-plan4-CB-kfree-openai-gpt-6-luna-1204r3", "D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r3",
        "D-v2-plan5-CBTW-kfree-openai-gpt-6-luna-1204r4", "D-v2-plan6-CBTWdc-kfree-openai-gpt-6-luna-1204r4"]
FAM = ["TR01", "TR04", "TR06", "FACTOR", "TR09", "TR11", "TR15", "CAUSAL"]
print(f"{'arm':22s} {'n':>3s}  {'SE g8.3':>8s} {'SE g8.4':>8s}  " + " ".join(f"{f:>9s}" for f in FAM) + "   flips")
for lab in ARMS:
    p83, p84 = E / "results" / lab / "scores.csv", E / "results" / lab / "scores_g84.csv"
    if not p84.exists():
        print(f"{lab[5:27]:22s} (no g8.4 sheet yet)"); continue
    a = {(r["q"], r["rep"], r["option"]): r for r in csv.DictReader(open(p83)) if r["q"] in HEAD}
    b = {(r["q"], r["rep"], r["option"]): r for r in csv.DictReader(open(p84)) if r["q"] in HEAD}
    keys = sorted(set(a) & set(b))
    if len(keys) < len(a):
        print(f"{lab[5:27]:22s} partial g8.4 sheet ({len(keys)}/{len(a)} options)"); continue
    for k in keys:
        for c in s.HUMAN:
            b[k][c] = a[k].get(c, "")
    se3 = sum(headline.se(a[k], "all") for k in keys); se4 = sum(headline.se(b[k], "all") for k in keys)
    fam = [f"{sum(s.verdict(a[k], 'tr_' + f) == 'FAIL' for k in keys):>3d}->{sum(s.verdict(b[k], 'tr_' + f) == 'FAIL' for k in keys):<3d}" for f in FAM]
    pairs = flips = 0
    for k in keys:
        for c in b[k]:
            if c.startswith("v1_tr_") and b[k][c] in ("PASS", "FAIL", "NA"):
                v = [b[k][c], b[k]["v2_" + c[3:]], b[k]["v3_" + c[3:]]]
                pairs += 3; flips += (v[0] != v[1]) + (v[0] != v[2]) + (v[1] != v[2])
    print(f"{lab[5:27]:22s} {len(keys):3d}  {se3 / len(keys):8.0%} {se4 / len(keys):8.0%}  " + " ".join(f"{x:>9s}" for x in fam)
          + f"   {flips / pairs:.1%}")
print("\nSE = headline silent-error (g8.3 definition; TR01C excluded); family columns = failing options g8.3 -> g8.4.")
