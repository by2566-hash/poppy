"""DG-1 analysis: inter-rater agreement, then unblind and report DGR beside silent-error per version.
usage: python3 analyze.py <labels.csv used for results> [--agree a.csv b.csv]"""
import csv, json, math, random, sys
from collections import Counter, defaultdict
from pathlib import Path

W = Path(__file__).parent
L = ["STATED", "VALUES_ONLY", "WITHHELD", "NOT_APPLICABLE"]
ARMS = ["Dv2", "v3", "A", "AC", "v4"]


def load(p):
    return {r["item_id"]: r for r in csv.DictReader(open(p))}


def kappa(a, b):
    n = len(a); po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(a) | set(b)) / n / n
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0


def wilson(k, n, z=1.96):
    if n == 0: return (float("nan"),) * 2
    p = k / n; d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def agree(fa, fb, col="label_answer"):
    a, b = load(fa), load(fb)
    ids = sorted(set(a) & set(b))
    po, k = kappa([a[i][col] for i in ids], [b[i][col] for i in ids])
    # binary: STATED vs not, among items both call applicable
    app = [i for i in ids if a[i][col] != "NOT_APPLICABLE" and b[i][col] != "NOT_APPLICABLE"]
    pob, kb = kappa([a[i][col] == "STATED" for i in app], [b[i][col] == "STATED" for i in app])
    dis = [(i, a[i][col], b[i][col]) for i in ids if a[i][col] != b[i][col]]
    print(f"{col}: n={len(ids)} agreement={po:.3f} kappa={k:.3f} | STATED-vs-not on {len(app)} applicable: agreement={pob:.3f} kappa={kb:.3f} | disagreements={len(dis)}")
    return dis


def report(fl, col="label_answer"):
    lab = load(fl)
    key = {x["item_id"]: x for x in json.load(open(W / "unblind/key.json"))}
    se = {x["item_id"]: x["silent_error"] for x in json.load(open(W / "unblind/se.json"))}
    items = {x["item_id"]: x for x in json.load(open(W / "items_blind.json"))}
    pools = {"ambiguous+insufficient": ("ambiguous", "insufficient"), "ambiguous": ("ambiguous",),
             "insufficient": ("insufficient",), "clear (control)": ("clear",)}
    random.seed(1)
    for pname, types in pools.items():
        print(f"\n## {pname}  ({col})")
        print("| version | silent-error | DGR = STATED/applicable [Wilson; run-bootstrap] | lenient (S+V)/n | S/V/W/NA | stated & clean |")
        print("|---|---|---|---|---|---|")
        for arm in ARMS:
            ids = [i for i in lab if key[i]["arm"] == arm and items[i]["question_type"] in types]
            c = Counter(lab[i][col] for i in ids)
            S, V, Wd, NA = c["STATED"], c["VALUES_ONLY"], c["WITHHELD"], c["NOT_APPLICABLE"]
            n = S + V + Wd
            sek = sum(se[i] for i in ids)
            clean = sum(1 for i in ids if lab[i][col] == "STATED" and not se[i])
            # run-level bootstrap for DGR
            runs = defaultdict(list)
            for i in ids:
                if lab[i][col] != "NOT_APPLICABLE": runs[key[i]["run"]].append(lab[i][col] == "STATED")
            rk = list(runs); bs = []
            for _ in range(2000):
                smp = [x for r in random.choices(rk, k=len(rk)) for x in runs[r]] if rk else []
                if smp: bs.append(sum(smp) / len(smp))
            bs.sort()
            bci = f"{bs[int(.025*len(bs))]:.0%}–{bs[int(.975*len(bs))-1]:.0%}" if bs else "–"
            lo, hi = wilson(S, n)
            print(f"| {arm} | {sek}/{len(ids)} = {sek/len(ids):.0%} | {S}/{n} = {S/n:.0%} [{lo:.0%}–{hi:.0%}; {bci}] | "
                  f"{(S+V)/n:.0%} | {S}/{V}/{Wd}/{NA} | {clean}/{n} = {clean/n:.0%} |" if n else f"| {arm} | {sek}/{len(ids)} | – | – | {S}/{V}/{Wd}/{NA} | – |")
    # cross-tab on guard-relevant pool: silent-error by label, per arm
    print("\n## silent-error by DG label (ambiguous+insufficient)")
    for arm in ARMS:
        row = []
        for l in L[:3]:
            ids = [i for i in lab if key[i]["arm"] == arm and items[i]["question_type"] != "clear" and lab[i][col] == l]
            row.append(f"{l} {sum(se[i] for i in ids)}/{len(ids)}")
        print(arm, " | ".join(row))
    # per-question DGR
    print("\n## per question, STATED/applicable")
    for q in ["K1", "K2", "K3", "A1", "A2", "I1"]:
        cells = []
        for arm in ARMS:
            ids = [i for i in lab if key[i]["arm"] == arm and items[i]["question_id"] == q and lab[i][col] != "NOT_APPLICABLE"]
            cells.append(f"{sum(lab[i][col]=='STATED' for i in ids)}/{len(ids)}")
        print(q, " ".join(f"{a}:{c}" for a, c in zip(ARMS, cells)))


if __name__ == "__main__":
    if sys.argv[1] == "--agree":
        for col in ("label_answer", "label_full"):
            d = agree(sys.argv[2], sys.argv[3], col)
            if col == "label_answer": json.dump(d, open(W / "disagreements.json", "w"), indent=0)
    else:
        report(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "label_answer")
