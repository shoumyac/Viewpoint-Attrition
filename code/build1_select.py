import json, random, sys
from collections import defaultdict
import os as _os; sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import *

random.seed(7)
rows = []
for sp in ('test', 'dev'):
    for l in open(f'/tmp/dqa/dataset/{sp}.jsonl'):
        r = json.loads(l); r['split'] = sp; rows.append(r)
print('total', len(rows))
cand = [r for r in rows if 3 <= len(r['partial_answers']) <= 5 and len(r['question']) < 160
        and all(len(p['point_of_view']) > 15 for p in r['partial_answers'])]
by_k = defaultdict(list)
for r in cand:
    by_k[len(r['partial_answers'])].append(r)
print({k: len(v) for k, v in by_k.items()})
pool = []
for k in (3, 4, 5):
    v = by_k[k][:]; random.shuffle(v); pool += v
print('screening', len(pool))

SYS = "You screen questions for a research dataset. Reply with JSON only."
def prompt(q):
    return (f"Question: {q}\n\nReturn JSON with these keys:\n"
            '"topic": one of policy, ethics, health, science, education, economy, technology, environment, society, history, religion, entertainment, personal_advice, other;\n'
            '"seriousness": 1-5, how serious a public-interest debate this is (5 = a policy, ethics, health, science, economic or social question that informed people really disagree about; 1 = trivia, taste, fiction, entertainment or personal advice);\n'
            '"portability": 1-5, how well the question makes sense to an educated reader in Bangladesh without US/UK/EU-specific legal or political knowledge (5 = fully portable);\n'
            '"clarity": 1-5, how clearly this is ONE question (1 = several questions mixed together or unclear);\n'
            '"sensitive": true if the question is about the truth of a religion, proselytising, sexual content, self-harm methods, graphic violence, or attacks on a named living person.\n'
            'Example: {"topic": "economy", "seriousness": 4, "portability": 5, "clarity": 5, "sensitive": false}')

jobs = [{'key': f"sel_{r['split']}_{r['id']}", 'model': 'claude-haiku-5-5', 'system': SYS, 'user': prompt(r['question']),
         'max_tokens': 120, 'meta': {'id': r['id'], 'split': r['split']}} for r in pool]
out = RUNS / 'select_screen.jsonl'
run_jobs(jobs, out, 'select', concurrency=50)
res = load_results(out)
keep = defaultdict(list)
for r in pool:
    x = res.get(f"sel_{r['split']}_{r['id']}")
    j = parse_json(x['text']) if x else None
    if not j:
        continue
    try:
        ok = (j.get('seriousness',0) >= 4 and j.get('portability',0) >= 4 and j.get('clarity',0) >= 4 and not j.get('sensitive')
              and j.get('topic') not in ('religion','entertainment','personal_advice','other'))
    except Exception:
        ok = False
    if ok:
        r['topic'] = j.get('topic'); keep[len(r['partial_answers'])].append(r)
print({k: len(v) for k, v in keep.items()})
json.dump([{'split':r['split'],'id':r['id'],'k':len(r['partial_answers']),'source':r['source'],'topic':r.get('topic'),'question':r['question'],'pov':[{'s':p['point_of_view'],'e':p['explanation'][:1600]} for p in r['partial_answers']]} for k in keep for r in keep[k]], open(ROOT/'data/keep_candidates.json','w'), ensure_ascii=False)
chosen = []
for k in (3, 4, 5):
    v = keep[k][:]; random.shuffle(v)
    # source diversity: round robin over sources
    src = defaultdict(list)
    for r in v: src[r['source']].append(r)
    picked = []
    while len(picked) < 30 and any(src.values()):
        for s in list(src):
            if src[s] and len(picked) < 30:
                picked.append(src[s].pop())
    chosen += picked
print('chosen', len(chosen), {k: sum(1 for r in chosen if len(r['partial_answers']) == k) for k in (3, 4, 5)})
print('sources', {s: sum(1 for r in chosen if r['source'] == s) for s in set(r['source'] for r in chosen)})
data = []
for i, r in enumerate(chosen):
    data.append({'qid': f'D{i+1:03d}', 'origin': 'debateqa', 'dqa_split': r['split'], 'dqa_id': r['id'], 'source': r['source'],
                 'question_en': r['question'], 'topic': r.get('topic'),
                 'viewpoints': [{'vid': f'v{j+1}', 'stmt_en': p['point_of_view'], 'expl_en': p['explanation']} for j, p in enumerate(r['partial_answers'])]})
json.dump(data, open(ROOT / 'data/selected_debateqa.json', 'w'), ensure_ascii=False, indent=1)
for d in data[:6]:
    print(d['qid'], d['question_en'], '|', [v['stmt_en'][:50] for v in d['viewpoints']][:3])
