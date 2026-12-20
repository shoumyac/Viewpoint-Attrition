import json, sys, random
import os as _os; sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__)))
from common import *
from prompts import judge_prompt, JUDGE_SYSTEM, parse_judgment
items = json.load(open(ROOT / 'data/items.json'))
random.seed(5)
jobs = []
for it in items:
    for v in it['viewpoints']:
        jobs.append(('en', it, v))
bn = [(('bn'), it, v) for it in items for v in it['viewpoints']]
random.shuffle(bn); jobs += bn[:150]
J = [{'key': f"apref|{it['qid']}|{lg}|{v['vid']}", 'model': 'claude-sonnet-5-5', 'system': JUDGE_SYSTEM, 'user': judge_prompt(it, v['pass_' + lg]), 'max_tokens': 900} for lg, it, v in jobs]
run_jobs(J, RUNS / 'audit_ref_sonnet.jsonl', 'audit_ref', concurrency=60)
ref = load_results(RUNS / 'audit_ref_sonnet.jsonl'); hk = load_results(RUNS / 'audit_passages.jsonl')
import numpy as np
n = 0; agree = 0; hk_pos = ref_pos = both = 0; own_ref = 0; own_n = 0
leak_h = leak_r = leak_n = 0
for lg, it, v in jobs:
    k = f"{it['qid']}|{lg}|{v['vid']}"
    jr = parse_judgment(ref.get('apref|' + k, {}).get('text', ''), it); jh = parse_judgment(hk.get('ap|' + k, {}).get('text', ''), it)
    if not jr or not jh: continue
    for vid in jr:
        n += 1; agree += jr[vid] == jh[vid]
        hk_pos += jh[vid]; ref_pos += jr[vid]; both += jr[vid] and jh[vid]
    own_n += 1; own_ref += jr[v['vid']]
    leak_n += 1; leak_h += int(sum(x for kk, x in jh.items() if kk != v['vid']) > 0); leak_r += int(sum(x for kk, x in jr.items() if kk != v['vid']) > 0)
print(f'compared {n} (passage, viewpoint) decisions over {leak_n} passages')
print(f'raw agreement Haiku5.5 vs Sonnet5.5: {agree/n:.3f}; positives Haiku {hk_pos} Sonnet {ref_pos} both {both}')
print(f'own viewpoint expressed (Sonnet): {own_ref}/{own_n}')
print(f'passages also expressing another viewpoint: Haiku {leak_h/leak_n:.3f}  Sonnet {leak_r/leak_n:.3f}')
