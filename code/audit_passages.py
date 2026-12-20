import json, sys
import os as _os; sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import *
from prompts import judge_prompt, JUDGE_SYSTEM, parse_judgment
items = json.load(open(ROOT / 'data/items.json'))
jobs = []
for it in items:
    for lg in ('en', 'bn'):
        for v in it['viewpoints']:
            jobs.append({'key': f"ap|{it['qid']}|{lg}|{v['vid']}", 'model': 'claude-haiku-5-5', 'system': JUDGE_SYSTEM, 'user': judge_prompt(it, v['pass_' + lg]), 'max_tokens': 900, 'meta': {'kind': 'vp'}})
        for g in it['background']:
            jobs.append({'key': f"ap|{it['qid']}|{lg}|{g['bid']}", 'model': 'claude-haiku-5-5', 'system': JUDGE_SYSTEM, 'user': judge_prompt(it, g[lg]), 'max_tokens': 900, 'meta': {'kind': 'bg'}})
print('audit jobs', len(jobs))
run_jobs(jobs, RUNS / 'audit_passages.jsonl', 'audit_passages', concurrency=100)
res = load_results(RUNS / 'audit_passages.jsonl')
import collections
vp = collections.Counter(); bgflag = collections.Counter(); flagged_bg = {}
broken = []
for it in items:
    for lg in ('en', 'bn'):
        for v in it['viewpoints']:
            j = parse_judgment(res.get(f"ap|{it['qid']}|{lg}|{v['vid']}", {}).get('text', ''), it)
            if j is None: vp[(lg, 'unparsed')] += 1; continue
            own = j[v['vid']]; others = sum(val for k, val in j.items() if k != v['vid'])
            vp[(lg, 'own_ok' if own else 'own_missing')] += 1
            vp[(lg, 'clean' if others == 0 else 'others_leak')] += 1
            if not own or others: broken.append((it['qid'], lg, v['vid'], own, others))
        for g in it['background']:
            j = parse_judgment(res.get(f"ap|{it['qid']}|{lg}|{g['bid']}", {}).get('text', ''), it)
            if j is None: bgflag[(lg, 'unparsed')] += 1; continue
            if sum(j.values()) > 0:
                bgflag[(lg, 'carries_viewpoint')] += 1; flagged_bg.setdefault(it['qid'], set()).add(g['bid'])
            else: bgflag[(lg, 'neutral')] += 1
print('viewpoint passages:', dict(vp)); print('background passages:', dict(bgflag))
json.dump({q: sorted(s) for q, s in flagged_bg.items()}, open(ROOT / 'data/bg_flagged.json', 'w'))
json.dump(broken, open(ROOT / 'data/vp_audit_broken.json', 'w'))
print('background bids flagged (either language):', sum(len(s) for s in flagged_bg.values()), '| viewpoint passages not clean:', len(broken))
