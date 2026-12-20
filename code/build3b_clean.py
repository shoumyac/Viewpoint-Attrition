import json, re, sys
import os as _os; sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import ROOT
items = json.load(open(ROOT / 'data/items_raw.json'))
bn_re = re.compile(r'[\u0980-\u09FF]'); lat_re = re.compile(r'[A-Za-z]')
def bn_frac(t):
    b = len(bn_re.findall(t)); l = len(lat_re.findall(t)); return b / max(1, b + l)
good, dropped = [], []
for it in items:
    problems = []
    if not it['question_bn']: problems.append('no question_bn')
    for v in it['viewpoints']:
        if not v['pass_en'] or len(v['pass_en'].split()) < 80: problems.append(f"{v['vid']} pass_en short/missing")
        if not v['pass_bn'] or bn_frac(v['pass_bn']) < 0.7: problems.append(f"{v['vid']} pass_bn missing/not Bangla")
        if not v['stmt_bn']: problems.append(f"{v['vid']} stmt_bn missing")
    bgs = [g for g in it['background'] if g['en'] and g['bn'] and bn_frac(g['bn']) > 0.6]
    if len(bgs) < 24: problems.append(f'only {len(bgs)} usable background passages')
    it['background'] = bgs[:30]
    (dropped if problems else good).append((it['qid'], problems) if problems else it)
good = [g for g in good if isinstance(g, dict)]
print('kept', len(good), 'dropped', len(dropped))
for d in dropped: print('  DROP', d)
json.dump(good, open(ROOT / 'data/items.json', 'w'), ensure_ascii=False, indent=1)
import statistics
print('K dist', {k: sum(1 for x in good if len(x['viewpoints']) == k) for k in (3, 4, 5)}, 'origin', {o: sum(1 for x in good if x['origin'] == o) for o in ('debateqa', 'bd_authored')})
for o in ('debateqa', 'bd_authored'):
    w = [len(v['pass_en'].split()) for x in good if x['origin'] == o for v in x['viewpoints']]
    print(o, 'EN passage words median', statistics.median(w))
