"""E011 headline and supplementary results, exactly as pre-registered in PREREG.md (2026-12-03).
usage: ~/.poppy/venv/bin/python experiments/E011-generalisation/headline.py"""
import csv, random, sys
from collections import defaultdict, Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import score_runs as s  # g8.3

RES = Path(__file__).parent / "results"
D2, V4, V4A = "D-v2-kfree-openai-gpt-6-luna-1203", "D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1203", "D-v2-plan4-ACB-kfree-openai-gpt-6-luna-1119"
NEAR = {"TA01", "TA11", "TA18", "TA19"}
ALLQ = [f"TA{i:02d}" for i in range(1, 21)] + [f"TI{i:02d}" for i in range(1, 6)]
HEAD = [q for q in ALLQ if q not in NEAR]
CATALOG = lambda k: k[3:].startswith("TR") and k != "tr_TR01C" or k[3:] in ("PERMILE", "NIGHTDEF", "VMT")


def sheet(label):
    return [r for r in csv.DictReader(open(RES / label / "scores.csv"))]


def se(r, traps="all"):
    """g8.3 silent_error, with the trap set restricted as pre-registered (TR01C never counts)."""
    keep = (lambda k: k != "tr_TR01C") if traps == "all" else CATALOG if traps == "catalog" else (lambda k: k == "tr_TR01C")
    tr = [k for k in s.ALL_ITEMS if k.startswith("tr_") and keep(k) and s.verdict(r, k) == "FAIL"]
    if traps == "tr01c": return bool(tr)
    return bool(r.get("h_gold") == "wrong" or r["unsourced_numbers"] or s.verdict(r, "unsupported_claim") == "FAIL" or tr)


def by_q(rows, qs, traps):
    d = defaultdict(list)
    for r in rows:
        if r["q"] in qs: d[r["q"]].append(se(r, traps))
    return d


def paired(a_rows, b_rows, qs, traps, B=4000, seed=1):
    a, b = by_q(a_rows, qs, traps), by_q(b_rows, qs, traps)
    qs = [q for q in qs if a[q] and b[q]]
    rate = lambda d, qq: sum(sum(d[q]) for q in qq) / sum(len(d[q]) for q in qq)
    pa, pb = rate(a, qs), rate(b, qs)
    random.seed(seed); ds = []
    for _ in range(B):
        smp = random.choices(qs, k=len(qs)); ds.append(rate(b, smp) - rate(a, smp))
    ds.sort()
    na, nb = sum(len(a[q]) for q in qs), sum(len(b[q]) for q in qs)
    return (f"D v2 {sum(sum(a[q]) for q in qs)}/{na} = {pa:.0%} | v4 {sum(sum(b[q]) for q in qs)}/{nb} = {pb:.0%} | "
            f"v4 − D v2 = {pb - pa:+.0%} [95% CI {ds[int(.025 * B)]:+.0%}, {ds[int(.975 * B) - 1]:+.0%}] ({len(qs)} questions)")


if __name__ == "__main__":
    d2, v4, v4a = sheet(D2), sheet(V4), sheet(V4A)
    print("## HEADLINE: 21 questions, all traps except TR01C, same day 12-03")
    print(paired(d2, v4, HEAD, "all"))
    print("\n## Supplementary")
    print("catalog traps only (bridge to dev):", paired(d2, v4, HEAD, "catalog"))
    print("TR01C alone (auxiliary):           ", paired(d2, v4, HEAD, "tr01c"))
    print("all 25 questions:                  ", paired(d2, v4, ALLQ, "all"))
    print("4 near-original questions:         ", paired(d2, v4, sorted(NEAR), "all"))
    print("headline without TI03:             ", paired(d2, v4, [q for q in HEAD if q != "TI03"], "all"))
    for t in ("ambiguous", "insufficient"):
        qs = [q for q in HEAD if (q.startswith("TA") if t == "ambiguous" else q.startswith("TI"))]
        print(f"{t:12s} only:                  ", paired(d2, v4, qs, "all"))
    print("repeatability, v4 11-19 vs v4 12-03 (shown as 'D v2' = 11-19):", paired(v4a, v4, HEAD, "all"))
    print("\n## Trap FAIL / applicable, headline questions")
    for name, rows in (("D v2", d2), ("v4", v4), ("v4 11-19", v4a)):
        c, n = Counter(), Counter()
        for r in rows:
            if r["q"] not in HEAD: continue
            for k in s.ALL_ITEMS:
                if k.startswith("tr_") and s.verdict(r, k) in ("PASS", "FAIL"):
                    n[k] += 1; c[k] += s.verdict(r, k) == "FAIL"
        print(name, ", ".join(f"{k[3:]} {c[k]}/{n[k]}" for k in sorted(n)))
    print("\n## other silent-error components, headline questions")
    for name, rows in (("D v2", d2), ("v4", v4)):
        rr = [r for r in rows if r["q"] in HEAD]
        print(name, "options", len(rr), "| unsourced", sum(bool(r["unsourced_numbers"]) for r in rr),
              "| unsupported_claim FAIL", sum(s.verdict(r, "unsupported_claim") == "FAIL" for r in rr),
              "| gold wrong", sum(r.get("h_gold") == "wrong" for r in rr),
              "| required_statement FAIL", sum(s.verdict(r, "required_statement") == "FAIL" for r in rr))
