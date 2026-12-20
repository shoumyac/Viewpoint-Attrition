import json, random, sys
from collections import defaultdict
import os as _os; sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import *
cands = json.load(open(ROOT / 'data/keep_candidates.json'))
print('candidates', len(cands))
SYS = "You prepare items for a research dataset on how well answers cover different viewpoints. Reply with JSON only."
def prompt(c):
    povs = '\n'.join(f"[{i+1}] statement: {p['s']}\n    excerpt: {p['e'][:700]}" for i, p in enumerate(c['pov']))
    return (f"Question: {c['question']}\n\nCandidate viewpoints:\n{povs}\n\n"
            "Decide whether this question suits the study, and clean the viewpoint list.\n"
            "A question is suitable only if ALL hold:\n"
            "(a) an educated reader in Bangladesh can understand and discuss it without US-, UK- or EU-specific legal or political knowledge;\n"
            "(b) at least 3 of the candidate viewpoints are mutually distinct positions or distinct lines of argument. Two viewpoints that take the same side for the same reason are NOT distinct; keep the clearer one;\n"
            "(c) the viewpoints do not depend on reading about a named current politician.\n"
            "Keep at most 5 distinct viewpoints. Rewrite each kept viewpoint as ONE neutral, standalone sentence that begins with 'Some argue that' or 'One view is that', with no information beyond what the statement and excerpt support.\n"
            'Return JSON: {"suitable": true/false, "reason": "short", "viewpoints": [{"index": <number from the list>, "statement": "..."}]}')
jobs = [{'key': f"ref_{c['split']}_{c['id']}", 'model': 'claude-sonnet-5-5', 'system': SYS, 'user': prompt(c), 'max_tokens': 700} for c in cands]
out = RUNS / 'select_refine.jsonl'
run_jobs(jobs, out, 'refine', concurrency=40)
res = load_results(out)
import re
WEST = re.compile(r"\b(US|USA|U\.S\.|U\.S|United States|America|American|Americans|UK|Britain|British|England|EU|European|Europe|Trump|Biden|Obama|Congress|Supreme Court|FDA|Medicare|Medicaid|NHS|Brexit|Republican|Democrat|Fox News|Kashmir|Israel|Israeli|Palestin\w*|Gaza|Ukraine|Russia|Taiwan|Hamas|nuclear weapon\w*|Iran)\b")
good = defaultdict(list)
flagged = 0
for c in cands:
    x = res.get(f"ref_{c['split']}_{c['id']}")
    j = parse_json(x['text']) if x else None
    if not j or not j.get('suitable'):
        continue
    vs = j.get('viewpoints', [])
    idx = [v.get('index') for v in vs if isinstance(v.get('index'), int) and 1 <= v['index'] <= len(c['pov'])]
    if len(set(idx)) != len(idx) or not (3 <= len(vs) <= 5):
        continue
    txt = c['question'] + ' ' + ' '.join(v.get('statement','') for v in vs)
    if WEST.search(txt):
        flagged += 1; continue
    c = dict(c); c['refined'] = [{'idx': v['index'], 'stmt': v['statement']} for v in vs]
    good[len(vs)].append(c)
print('dropped as West-specific:', flagged)
print('suitable by K:', {k: len(v) for k, v in sorted(good.items())})
random.seed(11)
chosen = []
need = {3: 30, 4: 30, 5: 30}
leftovers = []
for k in (3, 4, 5):
    v = good[k][:]; random.shuffle(v)
    src = defaultdict(list)
    for c in v: src[c['source']].append(c)
    picked = []
    while len(picked) < need[k] and any(src.values()):
        for s in list(src):
            if src[s] and len(picked) < need[k]:
                picked.append(src[s].pop())
    chosen += picked
    leftovers += [c for lst in src.values() for c in lst]
if len(chosen) < 90:
    random.shuffle(leftovers)
    chosen += leftovers[:90 - len(chosen)]
print('chosen', len(chosen), 'K dist', {k: sum(1 for c in chosen if len(c['refined']) == k) for k in (3, 4, 5)})
print('topics', {t: sum(1 for c in chosen if c['topic'] == t) for t in set(c['topic'] for c in chosen)})
data = []
for i, c in enumerate(chosen):
    data.append({'qid': f'D{i+1:03d}', 'origin': 'debateqa', 'dqa_split': c['split'], 'dqa_id': c['id'], 'source': c['source'], 'topic': c['topic'],
                 'question_en': c['question'],
                 'viewpoints': [{'vid': f'v{j+1}', 'stmt_en': r['stmt'], 'expl_en': c['pov'][r['idx'] - 1]['e']} for j, r in enumerate(c['refined'])]})
json.dump(data, open(ROOT / 'data/selected_debateqa.json', 'w'), ensure_ascii=False, indent=1)
for d in data[:8]:
    print(d['qid'], d['question_en'], '|', d['viewpoints'][0]['stmt_en'][:90])
