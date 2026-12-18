"""E011 post-hoc decomposition of the headline (2026-12-03; analysis only, not pre-registered).
Leave-one-trap-out shifts, per-question differences, clean options per run, silent-error x DG-1 label,
stated-and-clean rate by comparison kind, cross-day check, residual v4 failures by trap set.
usage: ~/.poppy/venv/bin/python experiments/E011-generalisation/analysis/decompose.py > .../decompose_report.txt"""
import csv, json, random, sys
from collections import defaultdict, Counter
from pathlib import Path
E = Path('/Users/yubo/Documents/Honda/poppy/experiments/E011-generalisation')
sys.path.insert(0, str(E.parents[1] / 'scripts'))
import score_runs as s
sys.path.insert(0, str(E)); import headline as h
d2, v4 = h.sheet(h.D2), h.sheet(h.V4)
HEAD = h.HEAD
def fails(r, excl=()):
    tr = [k for k in s.ALL_ITEMS if k.startswith('tr_') and k != 'tr_TR01C' and k not in excl and s.verdict(r, k) == 'FAIL']
    return bool(r.get('h_gold') == 'wrong' or r['unsourced_numbers'] or s.verdict(r, 'unsupported_claim') == 'FAIL' or tr)
def rate(rows, excl=()):
    rr = [r for r in rows if r['q'] in HEAD]; return sum(fails(r, excl) for r in rr) / len(rr)
base = rate(v4) - rate(d2)
print(f'headline diff {base:+.3f}')
# 1. leave-one-trap-out
traps = sorted({k for k in s.ALL_ITEMS if k.startswith('tr_')} - {'tr_TR01C'})
res = []
for t in traps:
    d = rate(v4, (t,)) - rate(d2, (t,))
    if abs(d - base) > 0.005: res.append((d - base, t, d))
print('leave-one-trap-out (shift, trap, new diff):'); [print(f'  {x:+.3f} {t} -> {d:+.3f}') for x, t, d in sorted(res)]
# groups of traps
grp = {
 'missing-value disclosure (TR05,ZIPMISS,STREETMISS)': ('tr_TR05','tr_ZIPMISS','tr_STREETMISS'),
 'definitions (*DEF)': tuple(t for t in traps if t.endswith('DEF')),
 'partial-year TR08': ('tr_TR08',),
}
for n, g in grp.items(): print(f'  drop {n}: diff {rate(v4,g)-rate(d2,g):+.3f}')
allnew = tuple(t for t in traps if not h.CATALOG(t))
both = grp['missing-value disclosure (TR05,ZIPMISS,STREETMISS)'] + grp['definitions (*DEF)'] + ('tr_TR08',)
print(f'  drop missing+defs+TR08: diff {rate(v4,both)-rate(d2,both):+.3f}  (D v2 {rate(d2,both):.2f}, v4 {rate(v4,both):.2f})')
# 2. per-question diffs
def byq(rows):
    d = defaultdict(list)
    for r in rows:
        if r['q'] in HEAD: d[r['q']].append(fails(r))
    return d
a, b = byq(d2), byq(v4)
better = worse = same = 0; lines = []
for q in HEAD:
    pa, pb = sum(a[q]) / len(a[q]), sum(b[q]) / len(b[q])
    lines.append(f'{q} D {sum(a[q])}/{len(a[q])} v4 {sum(b[q])}/{len(b[q])}')
    better += pb < pa; worse += pb > pa; same += pb == pa
print('per question:', ' | '.join(lines)); print(f'v4 better {better}, worse {worse}, same {same}')
macro = lambda d: sum(sum(d[q]) / len(d[q]) for q in HEAD) / len(HEAD)
print(f'macro (each question equal): D v2 {macro(a):.2f} v4 {macro(b):.2f} diff {macro(b)-macro(a):+.2f}')
# 3. options per run, clean options per run
for n, rows in (('D v2', d2), ('v4', v4)):
    rr = [r for r in rows if r['q'] in HEAD]
    clean = Counter(r['q'] for r in rr if not fails(r)); nopt = Counter(r['q'] for r in rr)
    print(f'{n}: options {len(rr)}, clean {sum(clean.values())}, runs with >=1 clean option {sum(1 for q in HEAD if clean[q])}/21, mean options/run {len(rr)/21:.2f}')
# 4. DG-1 x silent-error
D = E / 'metric-dg1/e011'
lab = json.load(open(D / 'final_labels.json')); key = {k['item_id']: k for k in json.load(open(D / 'unblind/key.json'))}
items = {i['item_id']: i for i in json.load(open(D / 'items_blind.json'))}
print('DG arms', Counter(k['arm'] for k in key.values()))
idx = {}
for arm, rows in (('Dv2', d2), ('v4', v4)):
    for r in rows: idx[(arm, r['q'], int(r['rep']), int(r['option']))] = r
tab = defaultdict(Counter); miss = 0
for iid, l in lab.items():
    k = key[iid]; q = items[iid]['question_id']
    if k['arm'] not in ('Dv2', 'v4') or q not in HEAD: continue
    rep = int(k['run'].split('-r')[1]); r = idx.get((k['arm'], q, rep, int(k['option'])))
    if r is None: miss += 1; continue
    tab[k['arm']][(l, fails(r))] += 1
print('unmatched', miss)
for arm in ('Dv2', 'v4'):
    t = tab[arm]
    for l in ('STATED', 'VALUES_ONLY', 'WITHHELD', 'NOT_APPLICABLE'):
        n = t[(l, True)] + t[(l, False)]
        print(f'  {arm} {l:15s} n={n:3d} silent-error {t[(l,True)]}/{n}')
    app = sum(v for (l, f), v in t.items() if l != 'NOT_APPLICABLE'); tot = sum(t.values())
    sc = t[('STATED', False)]
    print(f'  {arm} stated-and-clean {sc}/{app} applicable = {sc/app:.0%}; clean & direction-or-NA {sc + t[("NOT_APPLICABLE", False)]}/{tot}')
print('---- extra')
TT = open(D / 'TRUTH_TABLE.md').read()
cc = {}
for line in TT.splitlines():
    if line.startswith('| T') and '·' in line:
        p = [x.strip() for x in line.split('|')]; cc[p[1]] = p[2].split('·')[0].strip()
per = {arm: defaultdict(list) for arm in ('Dv2', 'v4')}
for iid, l in lab.items():
    k = key[iid]; q = items[iid]['question_id']
    if k['arm'] not in per or q not in HEAD: continue
    r = idx[(k['arm'], q, int(k['run'].split('-r')[1]), int(k['option']))]
    if l != 'NOT_APPLICABLE': per[k['arm']][q].append(l == 'STATED' and not fails(r))
def boot(qs, B=4000):
    qs = [q for q in qs if per['Dv2'][q] and per['v4'][q]]
    rt = lambda arm, qq: sum(sum(per[arm][q]) for q in qq) / sum(len(per[arm][q]) for q in qq)
    random.seed(1); ds = sorted(rt('v4', sm) - rt('Dv2', sm) for sm in (random.choices(qs, k=len(qs)) for _ in range(B)))
    return f"D v2 {rt('Dv2',qs):.0%} v4 {rt('v4',qs):.0%} diff {rt('v4',qs)-rt('Dv2',qs):+.0%} [{ds[int(.025*B)]:+.0%}, {ds[int(.975*B)-1]:+.0%}] ({len(qs)} q)"
print('stated-and-clean, headline:', boot(HEAD))
for kind in ('Time', 'Groups', 'Rank'):
    print(f'stated-and-clean, {kind}:', boot([q for q in HEAD if cc.get(q) == kind]))
v4a = h.sheet(h.V4A)
print('v4 11-19 vs D v2 12-03 (different day):', h.paired(d2, v4a, HEAD, 'all'))
for n, rows in (('D v2', d2), ('v4', v4), ('v4a', v4a)):
    rr = [r for r in rows if r['q'] in HEAD]
    print(n, 'TR15 applicable', sum(s.verdict(r, 'tr_TR15') in ('PASS', 'FAIL') for r in rr), 'TR13 applicable', sum(s.verdict(r, 'tr_TR13') in ('PASS', 'FAIL') for r in rr))
# residual v4 failures: which traps
c = Counter()
for r in v4:
    if r['q'] in HEAD and fails(r):
        c[tuple(sorted(k[3:] for k in s.ALL_ITEMS if k.startswith('tr_') and k != 'tr_TR01C' and s.verdict(r, k) == 'FAIL')) or ('non-trap',)] += 1
print('v4 failing options by trap set:', c.most_common())
